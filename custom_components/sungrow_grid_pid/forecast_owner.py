"""Solar policy ownership. Manual switches and the import controller keep their own state."""
from __future__ import annotations

from datetime import datetime, timedelta
from math import isfinite

from .model_control import _finite, _reading
from .telemetry import EvidenceError

# Only the two explicitly bound, registry-verified Modbus current limits
# use this lifetime. This is not an extension for other power or SOC data.
BMS_CURRENT_MAX_AGE = 1200


class ForecastOwner:
    master_contract = 1
    telemetry_contract = 1

    def _init_owner(self, saved):
        self._lease = None
        self._had_master = bool(saved.get("solar_master"))
        self._telemetry_error = {}
        self._night_verified = False
        self._policy_reason = "manual"
        self._scene_until = self._scene_retry = 0.
        self._scene_fault = False
        self._manual_observation = None
        self._morning_owner = saved.get("solar_morning")
        self._morning_seen = saved.get("solar_morning_seen")
        self._night_owner = saved.get("solar_night")
        self._window_seen = saved.get("solar_window")
        self._owner_restarting = bool(self._morning_owner or self._night_owner)
        self._resume_deadline = self.hass.loop.time()+30 if self._owner_restarting else 0
        self._bms = None

    @property
    def paired_master(self):
        return self.model_enabled and getattr(self._model_source(),"master_contract",None)==1

    @property
    def effective_grid(self):
        return self._lease["export"] if self._lease else self.enabled

    @property
    def effective_night(self):
        return self._lease["night"] if self._lease else self.tariff_enabled

    def telemetry_value(self, entity, unit, now, seconds):
        """Return the measured value, checking the configured shadow separately."""
        return self._telemetry.value(entity,unit,now,seconds)

    def _read(self, entity, unit, now, seconds=90):
        return self.telemetry_value(entity,unit,now,seconds)

    def _evidence_error(self, error):
        detail = error.detail
        old = self._telemetry_error
        # Keep the actual sampled age, without recording a new entity state each second.
        if (any(detail[k]!=old.get(k) for k in detail if k!="telemetry_age")
                or abs((detail["telemetry_age"] or 0)-(old.get("telemetry_age") or 0))>=30):
            self._telemetry_error=detail
        return "telemetry",None

    def _limits(self, now):
        temperature = self._read("sensor.battery_temperature","°C",now,600)
        voltage = self._read("sensor.battery_voltage","V",now)
        charge = self._read("sensor.bms_max_charging_current","A",now,BMS_CURRENT_MAX_AGE)
        discharge = self._read("sensor.bms_max_discharging_current","A",now,BMS_CURRENT_MAX_AGE)
        if not (0<temperature<50 and 0<voltage<=1500 and 0<charge<=1000 and 0<discharge<=1000):
            key = ("battery_temperature" if not 0<temperature<50 else "battery_voltage"
                   if not 0<voltage<=1500 else "bms_max_charging_current"
                   if not 0<charge<=1000 else "bms_max_discharging_current")
            raise EvidenceError("sensor."+key,"invalid")
        return dict(temperature=temperature,charge_w=voltage*charge,discharge_w=voltage*discharge)

    def _window_id(self, now):
        if self._tariff_mode(now)!="discount":
            return None
        start = self.tariff_start.hour*60+self.tariff_start.minute
        end = self.tariff_end.hour*60+self.tariff_end.minute
        day = now.date()-timedelta(days=int(now.hour*60+now.minute < start))
        return f"{day.isoformat()}/{start:04d}/{end:04d}"

    def _policy(self, now):
        """Reject a stale independent policy before enabling any of its outputs."""
        self._bms = None
        if not self.paired_master:
            return "legacy" if self.model_enabled else "manual", None
        if (self._model_cancel or self.forced or not self._ready or self._resume_scene_pending
                or self.hass.loop.time() < self._model_pause_until):
            return "waiting", None
        try:
            peer = self._model_source()
            contract = getattr(peer,"telemetry_contract",None)
            separate = type(contract) is int and contract==self.telemetry_contract
            soc = self._read(self.setting("soc_entity"),"%",now,600)
            reserve = self._read(self.setting("reserve_soc_entity"),"%",now,600)
            if not 0<=reserve<=soc<=100:
                return "battery",None
            p = peer.sem_policy(self)
            passive = (separate and isinstance(p,dict) and p.get("night_only") is True
                       and p.get("export") is False and p.get("morning") is None)
            if not passive:
                self._read(self.setting("charge_entity"),"W",now,600)
                _, charge = self._check_model_power(now)
                if not self._restorable(self.setting("charge_entity"), charge):
                    return "restore_unverified", None
            if not isinstance(p,dict):
                reason=getattr(self._model_source(),"control_reason",None)
                if reason in ("binding","battery","weather","tariff","target","night","cached"):
                    return reason,None
                return "no_plan",None
            t = now.timestamp()
            source = next(iter(self.hass.data["solar_yield_forecast"]))
            checking = p.get("checking",False)
            if type(checking) is not bool:
                return "invalid_plan",None
            if checking:
                # Only an existing decision can cross the hourly request boundary.
                if (not self._lease or p.get("morning") or self._morning_owner
                        or self._policy_reason!="verified" or p["checked"]+3600>t
                        or getattr(self._model_source(),"weather_hold_seconds",None)!=self.weather_hold_seconds
                        or any(p[k]!=self._lease[k] for k in ("issued","checked","revision","expires","night",
                                                            "window","export","permitted_w","floor","reserve"))):
                    return "weather",None
            if (type(p["schema"]) is not int or p["schema"]!=1 or p["source"]!=source
                    or not isinstance(p["revision"],str) or len(p["revision"])!=32
                    or any(ch not in "0123456789abcdef" for ch in p["revision"])
                    or not all(_finite(p[k]) for k in ("checked","issued","expires","reserve","floor","soc","capacity"))
                    or not (p["checked"]<=t<p["checked"]+3600+(self.weather_hold_seconds if checking else 0)
                            and p["issued"]<=t<p["expires"]<=min(p["issued"]+1200,p["checked"]+3600+self.weather_hold_seconds))
                    or type(p["night"]) is not bool or type(p["export"]) is not bool
                    or p["window"]!=self._window_id(now) or (p["night"] and not p["window"])
                    or ("night_only" in p and (type(p["night_only"]) is not bool or p["night_only"]!=passive))
                    or type(p["permitted_w"]) is not int or not 0<=p["permitted_w"]<=1000000
                    or not passive and (not p["permitted_w"] or not 0<=self.params["export_target"]<=p["permitted_w"])
                    or not 0<=p["reserve"]<=p["floor"]<=p["soc"]<=100 or p["capacity"]<=0):
                return "invalid_plan",None
            if p["reserve"]!=reserve or p["soc"]!=soc:
                return "battery",None
            if not passive:
                enabled = self.hass.states.get("switch.export_power_limit")
                limit = self._read("number.export_power_limit","W",now,600)
                if (self.setting("export_entity")!="sensor.export_power" or not enabled
                        or enabled.state!="on" or enabled.attributes.get("restored")
                        or limit<p["permitted_w"]):
                    raise EvidenceError("sensor.export_power_limit","unverified")
            self._bms = self._limits(now)
            return "verified",p.copy()
        except EvidenceError as err:
            return self._evidence_error(err)
        except (KeyError,AttributeError,TypeError,ValueError,OverflowError,StopIteration):
            return "telemetry",None

    def _raw_mode(self, now):
        return (self._read("sensor.ems_mode_selection_raw",None,now,30),
                self._read("sensor.battery_forced_charge_discharge_cmd_raw",None,now,30))

    def _discharge_readback(self, now):
        return self._read("number.battery_max_discharge_power","W",now)

    def _scene_ok(self, entity):
        state = self.hass.states.get(entity) if entity and entity.startswith("scene.") else None
        return bool(state and state.state not in ("unknown","unavailable") and not state.attributes.get("restored"))

    def _night_scenes(self, scenes):
        """A separate night policy must not change charge or export settings."""
        normal, discount = scenes
        if (normal != "scene.self_consumption_mode_max_battery_discharge"
                or discount != "scene.self_consumption_mode_no_battery_discharge"):
            return False
        restore = self.hass.states.get(
            "automation.sungrow_self_consumption_mode_max_battery_discharge_scene_sets_rated_limit")
        if not restore or restore.state != "on" or restore.attributes.get("restored"):
            return False
        expected = {"select.ems_mode", "select.battery_forced_charge_discharge"}
        for entity in scenes:
            scene = self.hass.states.get(entity)
            members = scene.attributes.get("entity_id") if scene else None
            if entity == discount:
                expected.add("number.battery_max_discharge_power")
            if not isinstance(members, (list, tuple)) or set(members) != expected:
                return False
        return True

    async def _owned_scene(self, entity):
        # Settle after success and after ambiguous timeouts. Never change import intent.
        if self.hass.loop.time()<self._scene_retry or not self._scene_ok(entity):
            return False
        self._scene_retry = self.hass.loop.time()+30
        try:
            await self.hass.services.async_call("scene","turn_on",{"entity_id":entity},blocking=True)
            self._scene_fault = False
            return True
        except Exception:
            self._scene_fault = True
            return False
        finally:
            self._scene_until = self.hass.loop.time()+15
            self.import_settle_until = self.hass.loop.time()+2
            self.import_last_sample = None

    def _observed_discount(self, now, *, ending=False):
        """Identify an existing manual discount without assuming ownership."""
        scenes = [self.setting("scene_entity"), self.setting("discount_scene_entity")]
        if (not self.tariff_enabled or not self._night_scenes(scenes)
                or not all(self._scene_ok(s) for s in scenes)):
            return None
        try:
            normal, stamp = (datetime.fromisoformat(self.hass.states.get(s).state) for s in scenes)
            if normal.tzinfo is None or stamp.tzinfo is None:
                return None
            activated = stamp.timestamp()
            window = self._window_id(stamp.astimezone(now.tzinfo))
            current = self._window_id(now)
            if (not window or not normal.timestamp() < activated <= now.timestamp()
                    or window != current and not (ending and not current and now.timestamp()-activated < 86400)):
                return None
            # A reading from before scene activation cannot confirm its result.
            for key in ("sensor.battery_max_discharge_power","sensor.ems_mode_selection_raw",
                        "sensor.battery_forced_charge_discharge_cmd_raw"):
                if self.hass.states.get(key).last_reported.timestamp() < activated:
                    return None
            return [normal.timestamp(), activated, window]
        except (AttributeError, TypeError, ValueError, OverflowError):
            return None

    async def _night_step(self, now):
        """One transition per confirmed state. Retain undo proof across restart."""
        owned = self._night_owner
        want = bool(self._lease and self._lease["night"])
        if not owned and not self._lease:
            return True
        if self.import_baseline is not None:
            return False
        if (owned and self.model_enabled and self._owner_restarting and not self._lease
                and self.hass.loop.time()<self._resume_deadline
                and owned.get("window") and owned["window"]==self._window_id(now)
                and now.timestamp()<owned.get("expires",0)):
            return False
        self._owner_restarting=False
        try:
            if self._raw_mode(now)!=(0,204):
                self._policy_reason="scene_conflict"
                return False
            actual = self._discharge_readback(now)
            number = self.hass.states.get("number.battery_max_discharge_power")
            high = float(number.attributes["max"])
            low = float(number.attributes["min"])
            if not (low==10 and low<high and isfinite(high)):
                return False
            if self._lease and self._lease.get("checking"):
                return actual==(low if want else high) and self._scene_until<=self.hass.loop.time()
            if not owned:
                # Readback and an actual activation in this supplier window
                # establish the existing manual state, never model ownership.
                if self._manual_observation:
                    if (actual != low or self._tariff_applied_mode != "discount"
                            or self._manual_observation != self._observed_discount(now, ending=True)):
                        self._manual_observation = None
                        self._tariff_applied_mode = None
                        return False
                elif actual == low and self._tariff_applied_mode is None:
                    self._manual_observation = self._observed_discount(now)
                    if self._manual_observation:
                        self._tariff_applied_mode = "discount"
                if not want:
                    if self._tariff_applied_mode=="discount" and actual==low and self.tariff_enabled:
                        # A manual discount scene was already active at takeover.
                        owned = dict(before=low,command=high,window=self._lease["window"])
                        if self._manual_observation:
                            owned["observed"] = self._manual_observation
                    else:
                        return actual==high
                else:
                    if actual==low and self._tariff_applied_mode=="discount":
                        self.tariff_status="Solar · discount"
                        return True
                    if actual!=high:
                        return False
                    owned = dict(before=high,command=low,window=self._lease["window"])
                owned.update(expires=self._lease["expires"],confirmed=False,
                             separate=bool(self._lease.get("night_only")),
                             scenes=[self.setting("scene_entity"),self.setting("discount_scene_entity")])
                if (not all(self._scene_ok(s) for s in owned["scenes"])
                        or owned["separate"] and not self._night_scenes(owned["scenes"])
                        or self._model_journal or self._morning_owner):
                    self._policy_reason="scene_conflict"
                    return False
                self._night_owner=owned
                try:
                    await self.persist()
                except Exception:
                    self._night_owner=None
                    raise
                if self._raw_mode(self._tariff_now())!=(0,204) or self._discharge_readback(self._tariff_now())!=actual:
                    return False
            before, command = owned["before"],owned["command"]
            if (owned.get("scenes")!=[self.setting("scene_entity"),self.setting("discount_scene_entity")]
                    or (not owned.get("confirmed") and actual==command and not owned.get("attempted"))
                    or {before,command}!={low,high} or actual not in (before,command)
                    or owned.get("confirmed") and actual==before and not owned.get("returning")):
                # A manual limit belongs to its author. Never overwrite it.
                self._night_owner=None
                self._policy_reason="scene_conflict"
                self._lease=None
                self.model_enabled=False
                await self.persist()
                return False
            if (not self._lease and self.paired_master and self._policy_reason=="telemetry"
                    and actual==low and owned.get("confirmed")
                    and owned.get("window") and owned["window"]==self._window_id(now)):
                # A stale sample cannot authorize a transition, even if the
                # proposal expired. No lease is extended. The window still ends.
                return False
            if not self._lease:
                want = self.tariff_enabled and self._tariff_mode(now)=="discount"
            desired = low if want else high
            if actual==desired:
                if owned.get("pending")==actual and owned.get("attempted"):
                    report=self.hass.states.get("sensor.battery_max_discharge_power").last_reported
                    if report.timestamp()<owned["attempted"]:
                        return False
                if self._scene_until>self.hass.loop.time() and (self._scene_fault or owned.get("pending")!=actual):
                    return False
                self._tariff_applied_mode="discount" if want else "standard"
                self.tariff_status="Solar · "+self._tariff_applied_mode if self._lease else "Restored"
                self._scene_fault=False
                if actual==before or not self._lease:
                    self._night_owner=None
                    await self.persist()
                elif (not owned.get("confirmed") or owned.get("returning")
                      or owned.get("expires")!=self._lease["expires"]):
                    owned.update(confirmed=True,returning=False,expires=self._lease["expires"])
                    await self.persist()
                return True
            if self.hass.loop.time()<self._scene_until:
                return False
            if self.hass.loop.time()<self._scene_retry and not (owned.get("confirmed") and desired==before):
                return False
            if owned.get("pending")!=desired:
                owned.update(pending=desired,returning=desired==before,attempted=None)
                await self.persist()
                check=self._tariff_now()
                if self._raw_mode(check)!=(0,204) or self._discharge_readback(check)!=actual:
                    return False
            if self._lease:
                _, fresh=self._policy(self._tariff_now())
                if (not fresh or fresh.get("checking") or fresh["revision"]!=self._lease["revision"]
                        or fresh["night"]!=want or self._model_cancel):
                    return False
            scene=self.setting("discount_scene_entity" if want else "scene_entity")
            if (owned.get("separate") or self._lease and self._lease.get("night_only")) and not self._night_scenes(owned["scenes"]):
                self._policy_reason="scene_conflict"
                return False
            if (self.setting("scene_entity")==self.setting("discount_scene_entity")
                    or not all(self._scene_ok(s) for s in owned["scenes"])
                    or self._model_journal or self._morning_owner):
                return False
            if owned.get("confirmed") and desired==before and not self._scene_fault:
                self._scene_retry=0.
            if self.hass.loop.time()<self._scene_retry:
                return False
            if (owned.get("observed") and not owned.get("attempted") and
                    owned["observed"] != self._observed_discount(self._tariff_now(), ending=True)):
                self._manual_observation = self._tariff_applied_mode = self._night_owner = None
                self._policy_reason="scene_conflict"
                await self.persist()
                return False
            self._manual_observation = None
            # A prepared journal alone does not establish ownership. Check
            # that a physical report at or after the call observed the result.
            owned["attempted"]=self._tariff_now().timestamp()
            await self._owned_scene(scene)
            return False
        except EvidenceError as err:
            self._policy_reason,_=self._evidence_error(err)
            return False
        except (TypeError,ValueError,KeyError,AttributeError,OverflowError):
            return False

    def _eligible_sale(self, now, p, *, recheck=False):
        """Require a verified physical SOC stop and conservative PV-only energy proof."""
        try:
            m=p["morning"]
            t=now.timestamp()
            if (not m or p.get("night_only") or p["window"] or p["export"] or self.import_baseline is not None
                    or self._night_owner or self._model_journal or self._model_cancel
                    or self._scene_until>self.hass.loop.time() or self.last_run_date==now.date()
                    or (not recheck and self._morning_seen==m["id"]) or m["id"]!=now.date().isoformat() or now.fold
                    or not all(_finite(m[k]) for k in ("start","end","stop_pct","energy_dc","watts"))
                    or not m["start"]<=t<min(m["end"],m["start"]+60)
                    or not t+30<m["end"]<=min(p["expires"],m["start"]+900)
                    or not 0<m["watts"]==self.params["discharge_power"]<=p["permitted_w"]
                    or m["end"]>p["checked"]+3600 or p.get("checking")
                    or m["watts"]>self._bms["discharge_w"]*.9
                    or not 0<m["energy_dc"]<=p["capacity"]*(p["soc"]-p["floor"])/100+1e-8
                    or not p["floor"]<=m["stop_pct"]<p["soc"]<=100
                    or p["capacity"]*(p["soc"]-m["stop_pct"])/100>m["energy_dc"]+1e-8
                    or (now.hour,now.minute)!=(self.start_time.hour,self.start_time.minute)
                    or self._raw_mode(now)!=(0,204)):
                return False
            soc=self._read(self.setting("soc_entity"),"%",now,20)
            physical=self._read("sensor.battery_min_soc","%",now,90)
            level=self._read("sensor.export_power_limit","W",now,90)
            power=self._read("sensor.battery_forced_charge_discharge_power","W",now,30)
            available=self._read("sensor.total_battery_charge_from_pv","kWh",now,600)
            total=self._read("sensor.total_battery_charge","kWh",now,600)
            return (soc==p["soc"] and max(physical,self.params["empty_soc"])<soc
                    and physical>=m["stop_pct"] and level==p["permitted_w"]
                    and power==m["watts"]==_reading(self.hass.states.get(self.setting("forced_power_entity")),"W")
                    and self._discharge_readback(now)>=power
                    and available==total and total>=p["capacity"]
                    and 0<=self._read("sensor.import_power","W",now,15)<=self.params["import_target"]
                    and 0<=self._read(self.setting("export_entity"),"W",now,15)<=level-power
                    and self._scene_ok(self.setting("scene_entity"))
                    and self._scene_ok(self.setting("forced_scene_entity"))
                    and self.setting("scene_entity")!=self.setting("forced_scene_entity"))
        except (TypeError,ValueError,KeyError,AttributeError,OverflowError):
            return False

    async def _morning_step(self, now):
        m=self._morning_owner
        p=self._lease
        if not m:
            if not p or not p.get("morning") or not self._eligible_sale(now,p):
                return True
            m=dict(p["morning"],revision=p["revision"],reserve=p["reserve"],limit=p["permitted_w"],
                   stop_scene=self.setting("scene_entity"),start_scene=self.setting("forced_scene_entity"))
            self._morning_owner=m
            # Reserve this local date durably before the first service. A crash
            # can cancel a sale, never duplicate it.
            self._morning_seen=m["id"]
            try:
                await self.persist()
            except Exception:
                self._morning_owner=None
                raise
            _,fresh=self._policy(self._tariff_now())
            if (not fresh or fresh["revision"]!=p["revision"] or not fresh.get("morning")
                    or any(fresh["morning"].get(k)!=p["morning"][k] for k in
                           ("id","start","energy_dc","stop_pct","watts"))
                    or fresh["morning"].get("end",0)<m["end"]
                    or m["stop_scene"]!=self.setting("scene_entity")
                    or m["start_scene"]!=self.setting("forced_scene_entity")
                    or self._model_cancel or self.hass.loop.time()<self._scene_retry
                    or not self._eligible_sale(self._tariff_now(),fresh,recheck=True)):
                self._morning_owner=None
                await self.persist()
                return True
            await self._owned_scene(self.setting("forced_scene_entity"))
            self._scene_retry=0.
            self.morning_status="Solar · checking"
            return False
        try:
            mode=self._raw_mode(now)
            if mode==(0,204):
                if self._scene_until>self.hass.loop.time():
                    return False
                self._morning_owner=None
                self._owner_restarting=False
                self.morning_status="Solar · stopped"
                await self.persist()
                return True
            if (mode not in ((2,187),(2,204),(0,187))
                    or m.get("stop_scene")!=self.setting("scene_entity")):
                self._policy_reason="scene_conflict"
                return False
            safe=(mode==(2,187) and not self._owner_restarting and not self._scene_fault and p
                  and p["revision"]==m["revision"] and p["reserve"]==m["reserve"]
                  and p["permitted_w"]==m["limit"] and not p["export"] and not p["window"]
                  and p["soc"]>m["stop_pct"]+.5 and self.params["discharge_power"]==m["watts"]
                  and now.timestamp()<m["end"] and m["watts"]<=self._bms["discharge_w"]*.9
                  and self._read("sensor.battery_min_soc","%",now)>=m["stop_pct"]
                  and self._read(self.setting("soc_entity"),"%",now,20)==p["soc"]
                  and self._read("sensor.export_power_limit","W",now)==m["limit"]
                  and self._read("sensor.battery_forced_charge_discharge_power","W",now,30)==m["watts"]
                  and self._read("sensor.import_power","W",now,15)<=self.params["import_target"]
                  and self._read(self.setting("export_entity"),"W",now,15)<=m["limit"])
        except (TypeError,ValueError,AttributeError,KeyError,OverflowError):
            safe=False
        if safe:
            self.morning_status="Solar · active"
            return False
        self._owner_restarting=True
        self.morning_status="Solar · stopping"
        if m.get("stop_scene")==self.setting("scene_entity"):
            await self._owned_scene(m["stop_scene"])
        return False

    async def _owner_step(self, now):
        """Plan withdrawal hands control back to manual intent, never starts a manual sale."""
        self._night_verified=False
        if self.paired_master:
            self._had_master=True
        self._policy_reason,self._lease=self._policy(now)
        if self._lease and not self._lease.get("checking") and self._lease["window"] and self._lease["window"]!=self._window_seen:
            self._window_seen=self._lease["window"]
            await self.persist()
            self._policy_reason,self._lease=self._policy(self._tariff_now())
        if self._morning_owner or self._lease and self._lease.get("morning"):
            if not await self._morning_step(now):
                if self._policy_reason!="scene_conflict":
                    self._policy_reason="morning"
                return False
        if not await self._night_step(now):
            if self._policy_reason not in ("scene_conflict","telemetry"):
                self._policy_reason="scene_wait"
            return False
        self._night_verified=bool(self._lease and self._lease.get("night_only")
                                  and not self._lease.get("checking"))
        return True

    def _display_outputs(self, current):
        """Read only accepted decisions. Never use a saved switch as evidence."""
        unknown = dict(grid=None, night=None, morning=None)
        if (not self.paired_master or not current or self._model_cancel or self.forced
                or not self._ready or self._resume_scene_pending or current.get("checking")):
            return unknown, None
        end = current["expires"]
        active_morning = (self._policy_reason == "morning" and self._morning_owner
                          and self.morning_status == "Solar · active"
                          and self._morning_owner["revision"] == current["revision"])
        if active_morning:
            end = min(end, self._morning_owner["end"])
            outputs = dict(grid=False, night=False, morning=True)
        elif self._policy_reason != "verified" or self.model_status in ("restoring","error"):
            return unknown, None
        elif self._night_verified and not current["export"]:
            outputs = dict(grid=False, night=current["night"], morning=False)
        elif (current["export"] and self.model_status == "active" and self.model_revision
              and self.model_target_w is not None and self.model_expires_at):
            end = min(end, self.model_expires_at)
            outputs = dict(grid=True, night=False, morning=False)
        else:
            return unknown, None
        if end <= self._tariff_now().timestamp():
            return unknown, None
        return outputs, end

    def owner_display(self):
        current=self._lease
        outputs, output_expiry = self._display_outputs(current)
        return dict(schema=1,paired=getattr(self._model_source(),"master_contract",None)==1,
                    owner="solar" if self.paired_master else "legacy" if self.model_enabled else "manual",
                    manual_grid=self.enabled,manual_night=self.tariff_enabled,manual_morning=self.morning_enabled,
                    outputs=outputs, outputs_until=output_expiry, bms_limit=BMS_CURRENT_MAX_AGE,
                    grid=self.effective_grid,night=self.effective_night,morning=bool(self._morning_owner),
                    confirmed=self.morning_status=="Solar · active" and bool(self._morning_owner),
                    policy=self._policy_reason,window=current["window"] if current else None,
                    expires=current["expires"] if current else None,
                    revision=current["revision"] if current else None,
                    night_verified=bool(current and self._night_verified),
                    night_until=current["expires"] if current and self._night_verified else None,
                    night_window=current["window"] if current and self._night_verified else None,
                    temperature=self._bms["temperature"] if self._bms else None,
                    **(self._telemetry_error if self._policy_reason=="telemetry" else {}))
