/* Regression: HA state updates must not destroy an open native time picker. */
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");

const cardPath = path.join(__dirname, "..", "custom_components", "sungrow_grid_pid", "frontend", "sungrow-grid-pid-card.js");
const classes = new Map();
const timeInput = {dataset: {time:"time.sem_morning_start"},value:"07:30"};
const nodes = new Map([
  ['[data-model-status]',{textContent:""}],
  ['[data-model-target]',{textContent:""}],
  ['[data-model-notice]',{textContent:""}],
  ['[data-model-gain]',{textContent:""}],
  ['[data-grid-status]',{textContent:"Stopped"}],
  ['[data-morning-status]',{textContent:"Not run yet"}],
  ['[data-stat="export"] b',{textContent:"0 W"}],
  ['[data-stat="charge"] b',{textContent:"0 W"}],
  ['[data-time]',timeInput],
]);
const switches = ["grid_target", "model_control", "import_control", "morning_discharge", "night_tariff"].map(id => ({
  dataset: {switch:"switch.sem_" + id}, firstElementChild:{textContent:""}, disabled:true,
  setAttribute(key,value){this[key]=value;},
  toggleAttribute(key,value){this[key]=value;},
  removeAttribute(key){delete this[key];},
}));
const root = {
  activeElement:null,
  querySelector(selector) {
    if(selector === "ha-card")return this.card;
    return nodes.get(selector) ?? null;
  },
  querySelectorAll(selector){
    if(selector === "[data-switch]")return switches;
    return selector === "[data-time]" ? [timeInput] : [];
  },
  set innerHTML(_) {throw Error("Native time-picker element was rebuilt");}
};
root.card={};
class BaseElement {
  attachShadow(){this.shadowRoot=root;}
}
const sandbox={
  HTMLElement:BaseElement,
  window:{customCards:[]},
  customElements:{
    get(name){return classes.get(name);},
    define(name,clazz){classes.set(name,clazz);}
  },
  CustomEvent:class {}
};
vm.runInNewContext(fs.readFileSync(cardPath,"utf8"), sandbox, {filename:cardPath});
const Card=classes.get("sungrow-grid-pid-card");
assert(Card,"Card registered");
const card=new Card();
card._config={};
card._pendingSwitches=new Set();
const states = {
  "sensor.export_power":{state:"14000"},
  "number.battery_max_charge_power":{state:"2000"},
  "switch.sem_grid_target":{state:"on"},
  "switch.sem_import_control":{state:"off"},
  "switch.sem_morning_discharge":{state:"on"},
  "switch.sem_night_tariff":{state:"unavailable"},
  "sensor.sem_manager_status":{state:"Grid Target active"},
  "sensor.sem_morning_discharge_status":{state:"Waiting"},
  "time.sem_morning_start":{state:"07:30:00"}
};
card.hass={states};
assert.deepEqual(switches.map(btn=>btn.firstElementChild.textContent),["ON","—","OFF","ON","—"]);
assert.deepEqual(switches.map(btn=>btn.disabled),[false,true,false,false,true]);
assert.equal(switches[0]["aria-checked"],"true");
assert.equal(nodes.get('[data-stat="export"] b').textContent,"14,000 W");

// Only a valid, active lease while both switches are on has a working target.
const model = states["switch.sem_model_control"] = {
  state:"on", attributes:{sem_model_control:true,model_status:"active",target_w:0,gain:2.5,expires_at:Date.now()/1000+120}
};
const status = () => nodes.get("[data-model-status]").textContent;
const target = () => nodes.get("[data-model-target]").textContent;
card.hass={states,user:{is_admin:true}};
assert.equal(target(),"0 W");
assert.match(status(),/Active/);
assert.match(nodes.get("[data-model-gain]").textContent,/2.50/);
model.attributes.expires_at=Date.now()/1000-1;
card.hass={states};
assert.equal(target(),"");
assert.match(status(),/expired/);
model.attributes.expires_at=Date.now()/1000+120;
model.attributes.target_w=null;
card.hass={states};
assert.equal(target(),"");
model.attributes.target_w=13000;
for(const mode of ["paused","waiting","restoring","error"]){
  model.attributes.model_status=mode;
  model.attributes.reason="weather";
  card.hass={states};
  assert.equal(target(),"");
  assert.equal(nodes.get("[data-model-gain]").textContent,"");
  if(mode==="paused")assert.match(status(),/forecast/);
}
model.attributes.model_status="active";
model.state="off";
card.hass={states,user:{is_admin:false}};
assert.equal(target(),"");
assert.equal(switches[1].disabled,true);
model.state="on";
card.hass={states,user:{is_admin:false}};
assert.equal(switches[1].disabled,false,"An authorized HA user may turn control off");
assert.equal(target(),"13,000 W");
assert.equal(nodes.get("[data-model-gain]").textContent,"");
states["switch.renamed_model"]=model;
card.hass={states};
assert.equal(switches[1].disabled,true,"Ambiguous control entities cannot be selected");
states["switch.sem_model_control"]={state:"on",attributes:{model_status:"active"}};
card.hass={states};
assert.equal(card._modelId,"switch.renamed_model");
delete states["switch.renamed_model"];
card.hass={states};
assert.equal(switches[1].disabled,true,"An unrelated switch must never be selected by name");
states["switch.sem_model_control"]=model;

// Simulate browser native time picker temporarily removing input focus.
card._timePickerEngaged=true;
root.activeElement=null;
timeInput.value="08:10"; // User's selection in progress (not yet saved).
for(let i=0;i<1000;i++){
  states["sensor.export_power"]={state:String(14000+i)};
  if(i===500)states["switch.sem_grid_target"]={state:"off"};
  card.hass={states};
  assert.equal(root.querySelector("[data-time]"),timeInput);
  assert.equal(timeInput.value,"08:10","Must preserve the open picker's unsaved time");
}
assert.equal(switches[0].firstElementChild.textContent,"OFF");
assert.equal(target(),"");
assert.match(status(),/Enable Grid Target/);
assert.equal(switches[0]["aria-checked"],"false");
assert.equal(nodes.get('[data-stat="export"] b').textContent,"14,999 W",
  "Power must still update while the picker is open");

// After selection is complete, an external HA time change should be reflected.
card._timePickerEngaged=false;
states["time.sem_morning_start"]={state:"08:10:00"};
card.hass={states};
assert.equal(timeInput.value,"08:10");

// A later HA update must not rebuild the card even when no control is active.
states["time.sem_morning_start"]={state:"08:45:00"};
card.hass={states};
assert.equal(timeInput.value,"08:45");
console.log("PASS: HA updates preserve native picker and continue live stat updates");
