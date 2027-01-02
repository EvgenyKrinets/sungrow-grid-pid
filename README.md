<div align="center">

![Sungrow Energy Manager — Grid Target, Morning Discharge and Night Tariff showcase](assets/sungrow-energy-manager-night-tariff.png)

# Sungrow Energy Manager

[Сегодня и управление по модели · Today and Model Control · היום ובקרה לפי מודל](docs/live-status.md)

**Smarter grid export. Smoother battery control. More useful solar energy.**

A Home Assistant integration for **stable solar export**, **grid import control**, **scheduled morning battery discharge**, and **night tariff optimization** on supported Sungrow hybrid inverter systems.

[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-18bcf2?logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Custom%20Repository-47a7df)](https://hacs.xyz/)
[![Release](https://img.shields.io/github/v/release/EvgenyKrinets/sungrow-grid-pid)](https://github.com/EvgenyKrinets/sungrow-grid-pid/releases)
[![License](https://img.shields.io/github/license/EvgenyKrinets/sungrow-grid-pid)](LICENSE)

[**Install**](#installation) · [**Four modes**](#four-modes-one-energy-strategy) · [**Night Tariff**](#night-tariff-mode) · [**Configuration**](#connect-your-sungrow-entities) · [**Changelog**](CHANGELOG.md)

</div>

---

## Sungrow Energy Manager 4.10.1

[Что нового · Release notes · מה חדש](RELEASE_NOTES.md) · [История · Changelog · היסטוריה](CHANGELOG.md)

### Русский

**Solar Yield Forecast 1.27.0 и SEM 4.10.1** работают вместе. В Solar выберите **Оптимизация → Управление по модели**. В настройках оптимизатора проверьте **Целевой заряд к закату, %** и разрешённый экспорт. По умолчанию цель равна 90%. При обновлении сохраняется ваша настройка.

По умолчанию SEM меняет лимит плавно, до **200 Вт/мин**. Для инвертора с шагом 100 Вт это один шаг за 30 секунд. Solar пересчитывает цель экспорта примерно каждые пять минут и при изменении условий. В истории Home Assistant доступен датчик `sensor.sem_active_export_target`.

Для новой установки откройте **SEM → Настроить → Проверить датчики инвертора и BMS** и **Solar → Настроить → Быстрая настройка для SEM**. Проверьте счётчики, ёмкость и разрешённый экспорт. При обновлении сохраняются настройки пользователя. Обновите оба компонента через HACS, один раз перезапустите Home Assistant и обновите страницу.

Solar рассчитывает, сколько мощности можно отдавать в сеть, чтобы оставшейся солнечной энергии хватило для дома и достижения цели к концу выработки. При слабом прогнозе зарядка может начаться утром. Утренняя продажа из батареи возможна только при нехватке места для ожидаемого избытка и положительном экономическом эффекте.

Тумблеры экспорта, утренней разрядки и ночного тарифа показывают, кто управляет каждой функцией. **OFF** слева и **ON** справа означают ручное управление в SEM. **AUTO** по центру означает, что управляет Solar Forecast. Под названием функции видно последнее подтверждённое решение. Например, **Solar Forecast · OFF** означает, что автоматика оставила функцию выключенной. Если подтверждения нет, рядом с **AUTO** появляется «Пауза». При потере связи вместо положения появляется прочерк.

На графике жёлтым показана фактическая выработка. Поле **Цель экспорта** показывает принятое значение в ваттах, включая 0 Вт. При отсутствии активной дневной цели отображается прочерк. После выключения модели возвращается ручная настройка.

При совместном управлении Solar и SEM используют доступные значения без проверки возраста отчёта датчика и без ожидания повторного опроса. Если зависший датчик продолжает показывать правдоподобное число, один лишь возраст этого числа больше не остановит автоматику. Состояния `unknown`, `unavailable`, восстановленные или противоречивые показания, неверные единицы и выход за пределы устройства по-прежнему блокируют соответствующее действие. Проверьте SOC, резерв, связь с инвертором, пределы BMS, расписание и срок действия прогноза. Защита импорта остаётся независимой.

### English

Use **Solar Yield Forecast 1.27.0 with SEM 4.10.1**. Enable **Model Control** in Solar → Optimization. Check the sunset SOC target and permitted export in the optimizer settings. Existing values are preserved. The default sunset target is 90%.

SEM normally changes the charge limit by up to **200 W/min** by default. On a 100 W device this means one step every 30 seconds. Solar recalculates the export target about every five minutes and when conditions change. Home Assistant records the accepted target in `sensor.sem_active_export_target`.

For a new installation, open **SEM → Configure → Review inverter and BMS sensors** and **Solar → Configure → Quick setup for SEM**. Check meters, capacity and permitted export. Upgrades preserve saved settings. Update both components via HACS, restart Home Assistant once and refresh the page.

Solar finds the highest export setpoint that still leaves enough forecast PV to serve the house and reach the requested SOC by the end of production. Low generation can require an early start. Morning battery sales require insufficient space for otherwise curtailed solar energy and a positive economic result.

The export, morning discharge and night tariff switches show who controls each function. **OFF** on the left and **ON** on the right indicate manual control in SEM. **AUTO** in the middle means Solar Forecast is in control. The line below each heading shows the confirmed decision. For example, **Solar Forecast · OFF** means the model has left that function off. Without a confirmed decision, **AUTO** stays visible and the note says “Paused”. A dash replaces the switch position if the connection is lost.

Actual PV is yellow. SEM shows the accepted target in watts, including 0 W. A dash means there is no active daytime target. Switching off restores the manual setting.

Paired control uses available values without checking sensor age or waiting for another poll. A frozen sensor that still reports a plausible value will no longer stop automation on age alone. Missing, restored, inconsistent or invalid readings and incorrect units still block the affected action. Check SOC, backup reserve, inverter connection, device and BMS limits, schedule and forecast validity. Import control remains independent.

### עברית

השתמשו ב־**Solar Yield Forecast 1.27.0 וב־SEM 4.10.1** יחד. הפעילו את בקרת המודל במסך **מיטוב** ב־Solar. בהגדרות המיטוב בדקו את יעד הטעינה בשקיעה ואת מגבלת היצוא המותרת. ההגדרות הקיימות נשמרות. ברירת המחדל ליעד הטעינה היא 90%.

כברירת מחדל SEM משנה את מגבלת הטעינה בהדרגה בקצב של עד **200 ואט לדקה**. בממיר עם צעד של 100 ואט מתבצע צעד כל 30 שניות. Solar מחשב את יעד היצוא בערך כל חמש דקות ובשינוי התנאים. היעד שאושר נשמר בהיסטוריה של `sensor.sem_active_export_target`.

בהתקנה חדשה פתחו את **SEM ← הגדרה ← בדיקת חיישני הממיר וה־BMS** ואת **Solar ← הגדרה ← הגדרה מהירה עבור SEM**. בדקו את המונים, הקיבולת והיצוא המותר. הגדרות קיימות נשמרות בעדכון. עדכנו את שני הרכיבים דרך HACS, הפעילו מחדש את Home Assistant פעם אחת ורעננו את הדף.

Solar מחשב את יעד היצוא הגבוה ביותר שמשאיר מספיק אנרגיה לפי התחזית לצריכת הבית ולהגעה ליעד הטעינה בסוף הייצור. כשהתחזית נמוכה ייתכן שהטעינה תתחיל בבוקר. מכירה מהסוללה בבוקר אפשרית רק אם חסר מקום לעודפים הצפויים ויש תועלת כלכלית.

מתגי היצוא, פריקת הבוקר ותעריף הלילה מציגים מי שולט בכל פעולה. **OFF** משמאל ו־**ON** מימין מציינים שליטה ידנית ב־SEM. במצב **AUTO** שבמרכז, Solar Forecast מנהל את הפעולה. מתחת לכותרת מופיעה ההחלטה המאושרת. לדוגמה, **Solar Forecast · OFF** פירושו שהמודל השאיר את הפעולה כבויה. כשאין החלטה מאושרת, המתג נשאר במצב **AUTO** ומופיע הכיתוב ״בהשהיה״. בעת ניתוק מופיע מקף במקום מצב המתג.

הייצור בפועל מוצג בצהוב. בשדה יעד היצוא ב־SEM מופיע הערך שהתקבל בוואט, כולל 0. מקף מציין שאין יעד יום פעיל. בכיבוי המודל חוזרת ההגדרה הידנית.

בבקרה משותפת משתמשים בערכים הזמינים ללא בדיקת גיל הדיווח וללא המתנה לדגימה נוספת. אם חיישן נתקע על ערך סביר, גיל הקריאה לבדו כבר לא יעצור את הבקרה. קריאות חסרות, משוחזרות, סותרות או שגויות ויחידות לא מתאימות עדיין חוסמות את הפעולה. בדקו את מצב הטעינה, העתודה, החיבור לממיר, מגבלות ה־BMS, לוח הזמנים ותוקף התחזית. בקרת היבוא נשארת עצמאית.

**Night Tariff** · [Русский](docs/night-tariff.ru.md) · [English](docs/night-tariff.md) · [עברית](docs/night-tariff.he.md)

## Turn sunshine into smarter decisions

**Sungrow Energy Manager (SEM)** gives Home Assistant users control over *when* charging limits change rather than continuously reacting to every passing cloud. It monitors actual power exported to the grid and makes measured adjustments only when deviations persist. A second, optional mode can discharge the battery before sunrise or early in the morning to free up capacity for the next solar peak.

This is a **Home Assistant control integration**, not an official Sungrow product. It uses entities already supplied by your Sungrow/Modbus integration and does not replace the inverter's safety functions, BMS protections, or certified grid-export limit.

## Four modes. One energy strategy.

| Mode | Your goal | What SEM controls |
|:--|:--|:--|
| **Grid Target** | Hold export near a chosen target without chasing every cloud | Changes the **maximum battery charge power** in steps after a persistent error |
| **Morning Discharge** | Free battery capacity before the next solar production peak | Schedules **Battery Forced Discharge** with SOC and backup-reserve safeguards |
| **Import Control** | Reduce grid import peaks | Adjust maximum battery discharge power in both directions |
| **Night Tariff** | Prefer grid electricity during discounted night hours and preserve battery for daytime | Switches between two **Self-Consumption** scenes according to time and weekday |

**Night Tariff runs independently of Grid Target.** Morning Forced Discharge takes priority over the tariff scene while it is active. All four modes have native Home Assistant controls and diagnostic status.

![How Grid Target, Morning Discharge and Night Tariff work together](docs/how-it-works.svg)

## Model Control and the base export target

In a matched pair, the SEM switch entity provides state and emergency OFF. Only the administrator action in Solar can enable control. Older peers use the previous daytime protocol.

Solar searches in 100 W steps. Each remaining interval accounts for household load, PV above the threshold, charge limits, losses and any battery use during deficits. At 12 kW PV, 1 kW household load and 8 kW export target, up to 3 kW can charge the battery. At 6 kW PV with the same load, all 5 kW of surplus can go to the grid.

Solar recalculates about every five minutes, at quarter-hour boundaries, when forecasts change or SOC drifts two percentage points from its projected path. Shown times are estimates. A 0 W target gives available solar energy to the battery after household use. It never commands grid charging. Otherwise curtailed PV can charge above the goal. Weather, actual consumption, device limits, SEM ramp rate affect the outcome. Export is bounded by the approved, model and inverter limits and 17 kW. The daytime decision lasts at most 20 minutes. The estimated difference versus manual control can be negative.

For a morning sale Solar counts 80% of otherwise curtailed PV after losses and charge limits. It subtracts available space up to 100% and space freed by household use. If the remainder fits there is no sale, regardless of season. SEM also checks the reserve, hardware SOC floor, power, PV origin and return to self-consumption.

SEM uses the automatic ramp rate during surplus control. Near zero and the inverter limit it reduces the tolerance so the target remains reachable. At the hardware export limit, the meter cannot measure clipped power. SEM uses the forecast charge estimate and can try one additional step per revision within the battery limits.

**What to check before enabling**

- Install both integrations on the same Home Assistant instance. Check the permitted limit and confirm the configured scenes only perform the expected transitions.
- Use matching SOC and reserve entities in percent. The forecast optimizer may inherit those selections from SEM. Check the local tariff schedule and time zone in both. The base target must be a multiple of 100 W up to 17,000 W. The paired active target is separately limited by the approved cap.
- Check W, V, A and °C readbacks. Review manual settings before enabling automatic actions. Export, import, reserve and battery safeguards remain in effect.
- When testing, compare the saved target with the **active** target, then turn the model off. SEM checks whether it still controls the temporary charge limit before restoring it. If the limit was changed externally, SEM respects that change. Check the device if the status shows a restoration error. Disabling the model will not replay a missed morning run.

**Diagnostics** in **Developer Tools → States** for `switch.sem_model_control`

| Attribute | Meaning |
|---|---|
| `sem_model_control` | True identifies the model switch even if it was renamed. The card disables control if it cannot identify exactly one matching switch. |
| `model_status` | `off`, `waiting`, `active`, `paused`, `restoring` or `error`. The switch reports permission to use a plan. Only `active` confirms a daytime target. With `reason=night`, check the night decision independently. |
| `target_w` | Current model target in W. It may match the saved `number.sem_export_target`. |
| `reason` | Status or pause reason. The card translates it into English, Russian or Hebrew. |
| `expires_at` | Unix timestamp in seconds when this plan needs renewal. |
| `gain` | Estimated difference in ₪ from today's choice versus the saved target over a forecast horizon of up to three days. A signed estimate. Meeting the sunset SOC goal can reduce revenue. |
| `display.dispatch` | Owner, manual settings, temporary decisions, window, expiry and readback status. |
| `display.dispatch.night_verified` | SEM accepted a night decision. Check `night_until` against the current Unix time in seconds and verify weather freshness. A null `night_window` means the discount window is closed. |
| `display.dispatch.telemetry_issue` | Identifies the affected reading. `telemetry_problem` describes the fault. `telemetry_age` and `telemetry_limit` give the sampled age and threshold in seconds when available. |

## Features

| Feature | What you get |
|:--|:--|
| 🎯 **Grid Target** | Aim for a chosen export setpoint without PID oscillation |
| ↔️ **Dead Band** | Ignore fluctuations within a user-defined tolerance |
| ⏳ **Symmetric Delay** | Wait for a sustained deviation before increasing *or* decreasing the charge limit |
| 🔋 **Charge Gain** | Apply a defined charging-power step, respecting number-entity min/max/step |
| ⛅ **Cloud-tolerant operation** | Short changes in solar production do not immediately rewrite the charging limit |
| 🌅 **Morning Discharge** | Optionally schedule one forced-discharge window each day |
| 🌙 **Night Tariff Mode** | Schedule no-discharge and max-discharge scenes for discounted nights, independent of Grid Target |
| 🛡️ **Backup SOC protection** | Stop forced discharge at the selected Sungrow backup reserve |
| ⚡ **Live discharge power** | Change the forced discharge setpoint while discharge is active |
| 📱 **Native dashboard** | Control setpoints, switches and start time without editing YAML |
| 🧭 **Diagnostics** | See countdown, skipped SOC thresholds and mode failures |
| 🌍 **Localized setup** | Config flow explanations in English, Russian and Hebrew |
| 💾 **History sensor** | 10-second snapshot for a useful charging-limit history graph |

## How Grid Target works

Grid Target is **not a PID controller**. It checks live grid export once per second, but it updates the battery charging limit only after the measured export has remained outside the dead band for the configured time.

| Setting | Typical example | Meaning |
|---|---:|---|
| **Export Target SP** | 10,000 W | Desired grid export |
| **Export Dead Band** | 1,000 W | Tolerance on either side of target |
| **Export Delay Time** | 600 s | Continuous time outside the tolerance |
| **Charge Gain SP** | 3,000 W | Size of a single charge-limit change |

**Example: increased solar output.** Solar production is **14 kW**, home consumption is **1 kW** and the configured export target is **10 kW**. With no battery charging the measured export is about **13 kW**, exceeding the allowed upper band of **11 kW**. If this persists **600 seconds**, SEM increases the battery charging limit by **3 kW**. Under unchanged conditions, export should then move toward **10 kW**.

**Example: a cloud arrives.** Solar production falls to **11 kW** while the home uses **1 kW** and battery charging is limited to **3 kW**. Grid export is approximately **7 kW**. If the export remains below **9 kW** for **600 seconds**, SEM lowers the charging limit by **3 kW**.

### Exact control rules

1. **Export > target + dead band:** start the *increase charge limit* timer.
2. **Export < target − dead band:** start the *decrease charge limit* timer.
3. **Inside the band:** clear the timer and hold the current limit.
4. **Direction changes:** reset the timer and start again in the new direction.
5. **Delay completed:** change the charge limit by one gain step, then start a new observation period if necessary.
6. **Limit reached:** stop counting when the requested adjustment would exceed the charging number's minimum or maximum. Re-arm only when a useful adjustment becomes possible.

The delay is **identical in both directions**, by design. A changing export value can still move far from the target for the entire delay. **Keep the inverter's independent grid export limit configured.**

## Morning Battery Discharge

The following manual settings apply when Solar control is OFF. For automatic control see [the independent morning window](docs/live-status.md).

Enable **Battery Morning Discharge** when you want the battery to reach a lower state of charge before daytime solar production.

| Setting | Example | Description |
|---|---:|---|
| **Morning Discharge** | ON | Enable the schedule |
| **Start Time** | 05:00 | Daily local start time |
| **Empty SOC SP** | 30% | Only start when actual SOC is above this threshold |
| **Battery Forced Discharge Power** | 8,000 W | Requested forced-discharge power limit |
| **Battery Reserved SoC for Backup** | e.g. 20% | Stop threshold read from your selected Sungrow entity |

At the scheduled time SEM checks that Model Control is OFF, Grid Target is enabled, the schedule is ON and actual battery SOC is above both **Empty SOC SP** and the selected **Battery Reserved SoC for Backup**. It sets the chosen forced discharge power number, activates the configured **Battery Forced Discharge** scene, then monitors SOC. When SOC reaches the backup reserve, it activates **Self-Consumption Mode (max battery discharge)** to exit the forced mode.

While forced discharge is active, you can change **Battery Forced Discharge Power**; SEM sends the updated limit to Sungrow immediately instead of waiting for the next scheduled start. Home Assistant accepting a command does not guarantee that the inverter will deliver that exact power: load, inverter logic and BMS limits still apply.

**Important:** Discharge only starts while the main **Grid Target** switch is on, and after a Home Assistant restart SEM restores the previous ON/OFF positions of both switches. When a scheduled attempt fails or is skipped, the status sensor records the reason, and changing the scheduled time allows another attempt. The schedule is not a substitute for battery or site electrical protection.

## Night Tariff Mode

The calendar defines supplier eligibility in both modes. The manual switch below applies when model control is OFF or the system returns to its safe baseline.

Put the battery to work when electricity is expensive, not during your discounted period. **Night Tariff Mode** activates the selected **Self-Consumption Mode (no battery discharge)** scene during the discount and **Self-Consumption Mode (max battery discharge)** outside it.

| Default setting | Value |
|---|---|
| Discount Start | **23:00** |
| Discount End | **07:00** |
| Discount starting nights | **Sunday–Thursday by default; individually selectable** |
| Excluded starting nights | **Friday and Saturday by default** |
| Home Assistant switch | `switch.sem_night_tariff` |
| Start/end time controls | `time.sem_tariff_start`, `time.sem_tariff_end` |

For example, **Thursday 23:00 → Friday 07:00 is discounted**, but Friday 23:00 → Saturday 07:00 is not. Times use the Home Assistant local time zone. You can change the start/end times and toggle each discounted starting weekday on the Dashboard. The no-discharge scene is automatically resolved from an unambiguous exact friendly-name match if it was not explicitly configured. The seven choices are saved across Home Assistant restarts. The card follows Home Assistant's English, Russian or Hebrew interface language.

The mode has its own ON/OFF switch, remembers its state after a restart, and does not overwrite **Morning Forced Discharge**. When forced discharge finishes, SEM returns to the appropriate scene for the current tariff period.

**Check the scene before trusting it:** a scene named *no battery discharge* is not proof that it stops discharge. Its inverter settings must actually block discharging. In particular, a **Battery max discharge power = 25,000 W** value does not mean zero discharge.

[**Night Tariff setup guide →**](docs/night-tariff.md) · [**Инструкция на русском →**](docs/night-tariff.ru.md) · [**עברית**](docs/night-tariff.he.md)

## Import Control

An independent, opt-in grid-import controller uses `sensor.import_power` and `number.battery_max_discharge_power` (both in W). Default target 15,000 W, dead band 500 W, delay 2 s. After a sustained deviation it adds the signed error (actual import minus target) to the current discharge limit, bounded by the entity's range and step. When import falls below target minus dead band, it reduces its own added compensation, never below the original limit. Disabling restores the original limit if still owned by SEM. External changes are respected. Morning forced discharge has priority; tariff scene changes release compensation before activation. During a discount, temporary assistance can override the scene's discharge limit if the inverter allows it.

The controller requires fresh import readings (15-second freshness limit), valid W units, configured SOC and backup SOC above reserve, and a functioning discharge number. It starts OFF for existing installations. HA's polling, inverter response and BMS may delay or prevent compensation; this is not a certified grid or per-phase current limiter.

| Entity | Purpose |
|---|---|
| `switch.sem_import_control` | Enable import control |
| `number.sem_import_target` | Target W |
| `number.sem_import_dead_band` | Tolerance W |
| `number.sem_import_delay` | Delay seconds |
| `sensor.sem_import_discharge_step` | Signed calculated adjustment W |
| `sensor.sem_import_status` | Controller diagnostics |

[Import Control guide (EN/RU/HE)](docs/import-control.md)

## Installation

### HACS (recommended)

1. In Home Assistant, open **HACS → Custom repositories**.
2. Add `https://github.com/EvgenyKrinets/sungrow-grid-pid` as an **Integration** repository.
3. Install **Sungrow Energy Manager** and **restart Home Assistant**.
4. Open **Settings → Devices & Services → Add Integration**, search **Sungrow Energy Manager** and select the live Sungrow entities.
5. Open the **Sungrow Energy Manager** dashboard and review all settings. To enable export control, set the toggle beside **Grid Target** to **ON**.

The integration keeps the historical domain `sungrow_grid_pid`, the GitHub repository path and existing dashboard URL to support upgrades from previous **Sungrow Grid PID** installations. **Do not install a second copy** over an existing installation.

### Manual installation

Copy the `custom_components/sungrow_grid_pid/` directory into your Home Assistant `config/custom_components/` directory, restart Home Assistant and add the integration through Devices & Services.

## Connect your Sungrow entities

During installation SEM offers Home Assistant entity selectors. For the familiar Sungrow naming scheme below it **automatically suggests a match when exactly one live entity has the matching friendly name and domain**. It does *not* invent entity IDs or select ambiguous matches. You can change any entity in **Settings → Devices & Services → Sungrow Energy Manager → Configure**.

| Setting | Typical entity name shown in Home Assistant | Required for |
|---|---|---|
| Grid export sensor | **Export power** | Grid Target |
| Maximum charge power | **Battery max charge power** | Grid Target |
| Self-consumption scene | **Self-Consumption Mode (max battery discharge)** | Start and return |
| SOC sensor | **Battery level** | Morning Discharge and Model Control |
| Backup reserve | **Battery Reserved SoC for Backup** | Morning Discharge and Model Control |
| Forced discharge scene | **Battery Forced Discharge** | Morning Discharge |
| Forced power number | **Battery forced charge discharge power** | Morning Discharge |
| Discount scene | **Self-Consumption Mode (no battery discharge)** | Night Tariff Mode |

The three basic entities have default entity IDs used by prior versions: `sensor.export_power`, `number.battery_max_charge_power` and `scene.self_consumption_mode_max_battery_discharge`. The four morning-discharge selections are discovered by **friendly name** when the corresponding entities exist. If an entity is missing or there is more than one match, select it manually.

**Never select a power entity for backup SOC.** The backup reserve is a percentage between **0 and 100%**. For example, **25,000 W is not 25,000% SOC**.

## Native Home Assistant entities

| Entity ID | Purpose |
|---|---|
| `switch.sem_grid_target` | Enable or disable Grid Target |
| `switch.sem_model_control` | Authorize daily export targets and suspend new morning runs |
| `switch.sem_import_control` | Enable or disable Import Control |
| `sensor.sem_import_status` | Import Control status and diagnostics |
| `number.sem_export_target` | Export Target SP (W) |
| `number.sem_dead_band` | Export Dead Band (W) |
| `number.sem_delay` | Export Delay Time (seconds) |
| `number.sem_charge_gain` | Charge Gain SP (W) |
| `switch.sem_morning_discharge` | Enable scheduled discharge |
| `time.sem_morning_start` | Daily start time |
| `number.sem_empty_soc` | Morning start SOC threshold (%) |
| `number.sem_discharge_power` | Forced discharge power limit (W) |
| `sensor.sem_active_export_target` | Accepted automatic export target in W and decision diagnostics |
| `sensor.sem_manager_status` | Grid Target status / adjustment countdown |
| `sensor.sem_morning_discharge_status` | Discharge outcomes and diagnostic messages |
| `switch.sem_night_tariff` | Enable or disable night tariff schedule |
| `time.sem_tariff_start` | Discount starting time (default 23:00) |
| `time.sem_tariff_end` | Discount end time (default 07:00) |
| `sensor.sem_night_tariff_status` | Last tariff scene command and diagnostic |
| `sensor.sungrow_pid_charge_history` | Sampled charge command history |

Entity IDs may differ if Home Assistant has created duplicates; always confirm in **Developer Tools → States**.

## Dashboard experience

The four sections each have their own toggle. Solar → Optimization contains the Model Control switch. **ON** and **OFF** stay in English across all languages. Section names and status messages follow the Home Assistant language (English, Russian or Hebrew). The weekday buttons select discount start days independently of the Night Tariff toggle.

The dashboard shows grid export and import, battery charge and discharge limits, setpoints, schedules and diagnostics. Inputs display whole watts, seconds and percentage values, with explanatory text beside each control.

The installed dashboard is reachable at `/sungrow-grid-pid` for compatibility with earlier releases. The original PID automation is disabled during the transition so it cannot compete for control with the new manager. Existing user-owned YAML and helper entities are preserved.

## Safety and limitations

- SEM is an independent community project; it is **not affiliated with or endorsed by Sungrow**.
- A 600-second delay can allow export to deviate above or below the target for 10 minutes. **Maintain a separately configured and enforced export limit on your inverter.**
- A charging-power *limit* is not a guarantee of constant battery power. BMS, grid conditions and the inverter retain their own logic.
- Battery reserve, scene transitions and actual forced-power behavior depend on the connected Sungrow entities and their service implementations.
- Test forced discharge with the inverter observable and a known safe backup SOC. Home Assistant does not guarantee an emergency shutdown when offline.
- Missing/unavailable export, charge or SOC inputs may suspend commands and generate diagnostics.
- Backup-reserve selections must be percentage entities. Double-check unit, range and live value before enabling Morning Discharge.

## Troubleshooting

**Morning Discharge did not start:** Check that Model Control is OFF, Grid Target is ON, Morning Discharge is ON, Start Time is the intended local minute, the four discharge entities are selected, and actual SOC is greater than both the Empty SOC SP and backup reserve. Read `sensor.sem_morning_discharge_status` for the reason.

**It says “reserve 25000%”:** The reserved SOC selector points to a power-control entity rather than the backup SOC percentage entity. Correct that selection.

**Settings save but entities become unavailable:** Avoid deleting the integration. Check **Settings → System → Logs** for messages involving `sungrow_grid_pid` and try a normal Home Assistant restart. Include the traceback in a GitHub issue if it persists.

**Card appears outdated after HACS update:** Restart Home Assistant; if frontend assets remain cached, reload the dashboard or refresh the browser.

**The old PID automation is still present:** Existing user-owned YAML is intentionally not deleted. Ensure it remains **OFF** while using SEM.

## Upgrading from Sungrow Grid PID

The package continues to use the legacy internal integration domain for compatibility. HACS upgrades the same repository; you do not need a separate installation. Grid Target replaces the old rapid PID setpoint loop with step-and-delay logic, while the separate snapshot sensor retains the previous charging history functionality.

## Releases & feedback

See the [changelog](CHANGELOG.md) and [releases](https://github.com/EvgenyKrinets/sungrow-grid-pid/releases) for changes, or [open an issue](https://github.com/EvgenyKrinets/sungrow-grid-pid/issues) for bugs, device compatibility or feature ideas. When reporting an issue, include your Home Assistant version, SEM version, configured entity types (without credentials), and relevant logs.

---

<div align="center"><strong>Sungrow Energy Manager</strong><br/>Own your export strategy. Give your battery room to work.</div>

Import Control v4.1.1: idle import below the upper threshold does not require battery telemetry when no compensation is owned. Above threshold, individual input diagnostics identify missing SOC, reserve, stale reports or invalid units/range. Tariff scene transitions take priority; compensation is recalculated after the transition.

Import Control v4.1.2: the displayed adjustment is bounded by the real discharge entity range and original limit. At either effective boundary the adjustment is zero and the timer stops until a useful adjustment becomes possible.
