// From the repository root, use Node.js with Playwright installed.
// npx playwright install chromium webkit
// node tests/test_frontend_switches.cjs
const assert = require("node:assert/strict");
const path = require("node:path");
const { chromium, webkit, devices } = require("playwright");

const cardPath = path.join(__dirname, "../custom_components/sungrow_grid_pid/frontend/sungrow-grid-pid-card.js");
const entities = ["grid_target", "model_control", "import_control", "morning_discharge", "night_tariff"].map(id => "switch.sem_" + id);
const labels = {
  en: ["Grid Target", "Model Control", "Import Control", "Battery Morning Discharge", "Night Tariff Mode"],
  ru: ["Контроль экспорта", "Управление по модели", "Контроль импорта", "Утренняя разрядка", "Ночной тариф"],
  he: ["יעד ייצוא לרשת", "בקרה לפי מודל", "בקרת יבוא", "פריקת סוללה בבוקר", "תעריף לילה"],
};

// Keep the HA fixture in its original order. The model is the first UI section.
const displayOrder=values=>[values[0],...values.slice(2)];
async function checkModes(page, states) {
  const modes = await page.getByRole("switch").evaluateAll(buttons => buttons.map(button => {
    const track = button.querySelector(".track");
    const thumb = track.getBoundingClientRect();
    const [r, g, b] = getComputedStyle(track).backgroundColor.match(/\d+/g).map(Number);
    const rect = button.getBoundingClientRect();
    return {
      entity: button.dataset.switch,
      text: button.textContent.trim(),
      checked: button.getAttribute("aria-checked"),
      color: g > r && g > b ? "green" : r === g && g === b ? "gray" : "other",
      right: thumb.left + thumb.width / 2 > rect.left + rect.width / 2,
      fits: rect.height >= 44 && rect.left >= 0 && rect.right <= innerWidth &&
        thumb.left >= rect.left && thumb.right <= rect.right && track.scrollWidth <= track.clientWidth,
    };
  }));
  assert.deepEqual(modes, displayOrder(states.map((state, i) => ({
    entity: entities[i], text: state.toUpperCase(), checked: String(state === "on"),
    color: state === "on" ? "green" : "gray", right: state === "on", fits: true,
  }))));
}

async function run(engine, executablePath, device) {
  const browser = await engine.launch({executablePath});
  try {
    const page = await browser.newPage({...device, reducedMotion: "reduce"});
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.setContent('<meta name="viewport" content="width=device-width,initial-scale=1"><sungrow-grid-pid-card></sungrow-grid-pid-card>');
    await page.addStyleTag({content:`
      html{--primary-text-color:#152942;--secondary-text-color:#526985;--primary-color:#1556a0;
        --divider-color:#dfe7f1;--secondary-background-color:#f2f6fb;background:#f5f7fa}
      body{margin:0 auto;max-width:1080px;background:white}`});
    await page.addScriptTag({path: cardPath});
    await page.evaluate(ids => {
      const card = document.querySelector("sungrow-grid-pid-card");
      window.calls = [];
      window.confirmations=[];
      window.allow=true;
      window.confirm=message=>{confirmations.push(message);return allow;};
      window.publish = (language, values, model, admin=true, renamed=false) => {
        document.documentElement.dir = language === "he" ? "rtl" : "ltr";
        const states = Object.fromEntries(values.map((state, i) => [ids[i], {state}]));
        states["number.sem_export_target"] = {state:"10000",attributes:{min:0,max:17000,step:100}};
        if(model?.display){
          for(const [id,state,unit] of [["sensor.level",64,"%"],["number.backup",12,"%"],
              ["sensor.export_power",1530,"W"],["number.battery_max_charge_power",5000,"W"]]){
            states[id]={state:String(state),attributes:{unit_of_measurement:unit}};
          }
        }
        if(states[ids[1]]){
          states[ids[1]].attributes={sem_model_control:true,model_status:values[1]==="on"?"waiting":"off",...model};
          if(renamed){
            states["switch.my_model"]=states[ids[1]];
            states[ids[1]]={state:"on",attributes:{model_status:"active"}};
          }
        }
        card.hass = {language, states, user:{is_admin:admin},callService(...args) {
          calls.push(args);
          return new Promise((resolve, reject) => { window.pending = {resolve, reject}; });
        }};
      };
    }, entities);
    const modes = page.locator("[data-switch]");
    for (const [lang, names] of Object.entries(labels)) {
      const send = states => page.evaluate(([lang, states]) => publish(lang, states), [lang, states]);
      const states = ["on", "off", "off", "on", "off"];
      await send(states);
      assert.equal(await page.locator(".header button").count(), 0);
      assert.equal(await page.locator("[data-day]").count(), 7);
      assert.deepEqual(await page.locator(".section .line strong").allTextContents(), [names[1],...displayOrder(names)]);
      assert.equal(await page.locator("ha-card > .stats + .model + .grid-target .setting").count(),4);
      assert.equal(await page.locator(".grid-target .model").count(),0);
      assert.deepEqual(await modes.evaluateAll(items => items.map(b => b.getAttribute("aria-label"))), displayOrder(names));
      await checkModes(page, states);
      // Ownership is selected only in Solar. No SEM service can be sent here.
      assert.equal(await page.locator(".model button").count(),0);
      assert.equal(await page.locator("[data-master]").textContent(),"OFF");
      for (let round = 0; round < 2; round++) {
        for (const [i, entity_id] of entities.entries()) {
          if(i===1)continue;
          const button = page.locator('[data-switch="'+entity_id+'"]');
          const next = states[i] === "on" ? "off" : "on";
          if (device) await button.tap();
          else await button.press(i % 2 ? "Space" : "Enter");
          await send(states); // A live refresh must not unlock the pending switch.
          assert.ok(await button.isDisabled());
          await button.evaluate(b => b.click());
          assert.deepEqual(await page.evaluate(() => calls.splice(0)), [["switch", "turn_" + next, {entity_id}]]);
          await page.evaluate(() => pending.resolve());
          assert.ok(await button.isEnabled());
          await checkModes(page, states); // Service completion alone cannot change the displayed state.
          states[i] = next;
          await send(states);
          await checkModes(page, states);
        }
      }

      const attrs = {model_status:"active",target_w:12500,reason:"active",expires_at:Date.now()/1000+60,gain:2.5};
      const update = (state, changes) => page.evaluate(([lang,state,model]) =>
        publish(lang, ["on",state,"off","on","off"], model), [lang,state,{...attrs,...changes}]);
      await update("on");
      const target = page.locator("[data-model-target]");
      const status = page.locator("[data-model-status]");
      assert.match(await target.textContent(), /12.500 W/);
      assert.equal(await page.locator('[data-entity="number.sem_export_target"]').inputValue(),"10000");
      assert.match(await status.textContent(),{en:/temporary/,ru:/временная/,he:/זמני/}[lang]);
      const size=page.viewportSize();
      await page.setViewportSize({width:320,height:640});
      assert.ok(await page.locator(".model").evaluate(el => el.scrollWidth<=el.clientWidth && el.getBoundingClientRect().right<=innerWidth && el.getBoundingClientRect().left>=0));
      await page.locator(".model summary").click();
      assert.match(await page.locator("[data-model-gain]").textContent(),/2.50/);
      await update("on",{target_w:10000,gain:0});
      assert.match(await status.textContent(),{en:/base target/,ru:/штатную цель/,he:/היעד הרגיל/}[lang]);
      assert.match(await target.textContent(),/10.000 W/);
      await update("off",{model_status:"restoring",reason:"restoring"});
      assert.match(await status.textContent(),{en:/Restoring/,ru:/Восстанавливаем/,he:/שחזור/}[lang]);
      assert.equal(await target.textContent(),"");
      await update("on",{model_status:"paused",reason:"weather"});
      assert.equal(await target.textContent(),"");
      assert.match(await status.textContent(),{en:/forecast/,ru:/прогноз/,he:/תחזית/}[lang]);
      assert.ok(await page.locator(".model details").evaluate(el=>el.open));
      const display={version:1,revision:"a".repeat(32),grid:true,running:true,base_w:10000,soc:"sensor.level",reserve:"number.backup",
        solar:{version:1,accepted:true,weather:"fresh",updated:Date.now()/1000-45}};
      await update("on",{display});
      assert.match(await target.textContent(),/12.500/);
      assert.match(await page.locator("[data-model-battery]").textContent(),/64%.*12%/);
      await update("on",{display:{...display,version:2}});
      assert.equal(await target.textContent(),"");
      await update("on",{display:{...display,solar:{...display.solar,accepted:false}}});
      assert.equal(await target.textContent(),"");
      await update("off",{model_status:"off",reason:"manual",display,target_w:null});
      assert.match(await status.textContent(),{en:/manual/,ru:/ручного/,he:/ידני/}[lang]);
      await update("on",{model_status:"paused",reason:"weather",target_w:null,
        display:{...display,solar:{version:1,accepted:false,weather:"age",updated:Date.now()/1000-3700}}});
      assert.match(await page.locator("[data-model-weather]").textContent(),/30/);
      await update("on",{expires_at:Date.now()/1000+20,
        display:{...display,solar:{version:1,weather_contract:2,accepted:true,weather:"checking",updated:Date.now()/1000-3603}}});
      assert.match(await target.textContent(),/12.500/);
      assert.match(await page.locator("[data-model-weather]").textContent(),
        {ru:/Проверяем погоду/,en:/Checking weather/,he:/בדיקת מזג אוויר/}[lang]);
      await update("on",{model_status:"paused",reason:"night",target_w:null,
        display:{...display,restore_blocked:true,running:false}});
      assert.match(await status.textContent(),{ru:/точное восстановление/,en:/exact restore/,he:/שחזור מדויק/}[lang]);
      await update("on",{model_status:"paused",reason:"cached",target_w:null,
        display:{...display,solar:{version:1,weather_contract:2,accepted:false,weather:"cached",updated:Date.now()/1000-3700}}});
      assert.match(await page.locator("[data-model-weather]").textContent(),
        {ru:/Сохранённый прогноз/,en:/Cached forecast/,he:/תחזית שמורה/}[lang]);
      assert.match(await page.locator("[data-model-values]").textContent(),/10.000 W.*10.000 W/);
      assert.equal(await page.locator("[data-model-gain]").textContent(),"");
      await page.setViewportSize(size);
      if(process.env.PREVIEW_DIR){
        await page.locator(".model summary").click();
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({scale:"css",path:path.join(process.env.PREVIEW_DIR,"sem-"+engine.name()+"-"+lang+".png")});
      }
      await update("on",{expires_at:Date.now()/1000+0.5});
      await target.waitFor({state:"hidden",timeout:3000});
      assert.equal(await target.textContent(),"");
      for(const state of ["off","unknown","unavailable"]){
        await update(state);
        assert.equal(await target.textContent(),"");
        assert.equal(await page.locator("[data-master]").textContent(),state==="off"?"OFF":"—");
      }
      await page.setViewportSize(size);
      const dispatch={schema:1,paired:true,owner:"solar",policy:"verified",expires:Date.now()/1000+150,
        grid:false,night:true,confirmed:false,manual_grid:true,manual_night:false,manual_morning:true};
      const night={...dispatch,night_verified:true,night_until:Date.now()/1000+120,night_window:"window"};
      const report=(reason,details={},extra={})=>update("on",{model_status:"paused",reason,target_w:null,
        display:{...display,grid:false,dispatch:{...night,...details},...extra}});
      const sunlight={ru:/Дневной экспорт ждёт солнца/,en:/Daytime export awaits sunlight/,he:/יצוא בשעות היום ממתין לשמש/}[lang];
      const policy=page.locator("[data-policy]");
      await report("night",{expires:null});
      assert.match(await status.textContent(),sunlight);
      assert.doesNotMatch(await status.textContent(),/Пауза|Paused|השהיה/);
      assert.match(await policy.textContent(),/OFF \/ ON \/ OFF/);
      await report("night",{night_window:null,night:false});
      assert.match(await status.textContent(),{ru:/Вне часов скидки/,en:/Outside discount hours/,he:/מחוץ לשעות ההנחה/}[lang]);
      for(const problem of [{night_verified:false},{night_until:1},{night_window:null},{grid:true},{confirmed:true}]){
        await report("night",problem);
        assert.doesNotMatch(await status.textContent(),sunlight);
        assert.doesNotMatch(await policy.textContent(),/OFF \/ ON \/ OFF/);
      }
      await report("night",{},{solar:{...display.solar,updated:1}});
      assert.doesNotMatch(await status.textContent(),sunlight);
      for(const telemetry_issue of ["bms_charge","bms_discharge"]){
        await report("telemetry",{telemetry_issue,telemetry_problem:"stale",telemetry_age:541,telemetry_limit:90});
        assert.match(await status.textContent(),/541.*90/);
        assert.doesNotMatch(await page.locator("[data-model-help]").textContent(),/BMS|90/);
        assert.match(await status.textContent(),{ru:/Ждём опрос BMS/,en:/Waiting for a BMS reading/,he:/ממתינים לקריאת BMS/}[lang]);
        assert.doesNotMatch(await policy.textContent(),/OFF \/ ON \/ OFF/);
        assert.ok(await page.locator(".model").evaluate(el=>el.scrollWidth<=el.clientWidth));
      }
      await report("telemetry",{telemetry_issue:"reserve",telemetry_problem:"mismatch",telemetry_age:null,telemetry_limit:null});
      assert.match(await status.textContent(),{ru:/показания расходятся/,en:/readings disagree/,he:/הקריאות אינן תואמות/}[lang]);
      assert.doesNotMatch(await status.textContent(),/BMS|541|NaN|undefined|null/);
      // Native switches are manual intent. The paired controller may be doing
      // the opposite for each of the three outputs.
      const managed=page.locator('.mode-line [data-switch]:not([data-switch="switch.sem_import_control"])');
      const goal=page.locator('[data-entity="number.sem_export_target"]');
      const pause={en:"Paused",ru:"Пауза",he:"בהשהיה"}[lang];
      const manual={en:"Manual",ru:"Вручную",he:"ידני"}[lang];
      const release={en:/Optimization/,ru:/Оптимизация/,he:/מיטוב/}[lang];
      const checkOutputs=async values=>{
        assert.deepEqual(await managed.allTextContents(),["AUTO","AUTO","AUTO"]);
        const notes=values.map(v=>"Solar Forecast · "+(v==="—"?pause:v));
        assert.deepEqual(await managed.evaluateAll(nodes=>nodes.map(n=>n.parentNode.querySelector("[data-mode-note]").textContent)),notes);
        // AUTO stays centered across output changes, even when a decision expires.
        assert.ok(await managed.evaluateAll((nodes,notes)=>nodes.every((n,i)=>{
          const thumb=n.querySelector(".track"),box=thumb.getBoundingClientRect(),rail=n.getBoundingClientRect();
          const [r,g,b]=getComputedStyle(thumb).backgroundColor.match(/\d+/g).map(Number);
          return Math.abs(box.left+box.right-rail.left-rail.right)<1 && thumb.scrollWidth<=thumb.clientWidth &&
            rail.height>=44 && !n.hasAttribute("aria-checked") && !n.hasAttribute("role") &&
            n.getAttribute("aria-label").includes("AUTO · "+notes[i]) &&
            (n.parentNode.dataset.mode==="paused"?r>g&&g>b:b>g&&g>r);
        }),notes));
        assert.equal(await page.getByRole("switch").count(),1);
        assert.equal(await page.locator(".mode-line details,.mode-line summary,.mode-line button:not(.mode-switch),[data-owner]").count(),0);
        assert.equal(await page.locator("[data-switch]:disabled").count(),3);
        assert.ok(await managed.evaluateAll(nodes=>nodes.every(n=>n.disabled&&
          n.getAttribute("aria-label").includes("Solar Forecast")&&n.title.includes("Solar Forecast"))));
        assert.ok(await goal.isDisabled());
        if(values[0]!=="ON")assert.equal(await goal.inputValue(),"");
        assert.equal(await page.locator("[data-switch='switch.sem_import_control']").isEnabled(),true);
      };
      const until=Date.now()/1000+110;
      const live={bms_limit:1200,outputs_until:until,outputs:{grid:false,night:true,morning:false}};
      await report("night",live);
      await checkOutputs(["OFF","OFF","ON"]);
      assert.doesNotMatch(await page.locator("[data-model-help]").textContent(),/BMS|1200/);
      assert.equal(await goal.getAttribute("placeholder"),"—");
      assert.match(await page.locator("[data-band-help]").textContent(),/SEM/);
      assert.equal(await page.locator(".mode-line[data-mode=auto]").count(),3);
      assert.equal(await page.locator(".mode-line[data-mode=manual] small").textContent(),"SEM · "+manual);
      assert.match(await page.locator("[data-model-notice]").textContent(),release);
      if(process.env.PREVIEW_DIR){
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({fullPage:true,scale:"css",path:path.join(process.env.PREVIEW_DIR,"sem-night-"+engine.name()+"-"+lang+".png")});
      }
      await page.setViewportSize({width:320,height:640});
      assert.ok(await page.locator("ha-card").evaluate(el=>[el,...el.querySelectorAll(".mode-line")].every(n=>
        n.scrollWidth<=n.clientWidth+1&&n.getBoundingClientRect().right<=innerWidth+1)));
      await page.setViewportSize(size);
      // Disabled, synthetically re-enabled and queued activation paths all refuse writes.
      await managed.evaluateAll(nodes=>nodes.forEach(n=>{n.click();n.disabled=false;n.click();n.disabled=true}));
      await page.locator('[data-entity="number.sem_export_target"]').evaluate(n=>{
        n.disabled=false;n.value="6000";n.dispatchEvent(new Event("change"));n.disabled=true;
      });
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[]);
      await report("night",{...live,night:false,outputs:{grid:false,night:false,morning:false}});
      await checkOutputs(["OFF","OFF","OFF"]);
      await page.evaluate(([lang,display,dispatch])=>publish(lang,["on","on","off","on","on"],
        {display:{...display,grid:false,dispatch},model_status:"paused",reason:"night"}),
        [lang,display,{...night,...live,night:false,manual_night:true,outputs:{grid:false,night:false,morning:false}}]);
      await checkOutputs(["OFF","OFF","OFF"]);
      assert.match(await page.locator("[data-tariff-status]").textContent(),/OFF/);
      assert.match(await page.locator("[data-saved]").textContent(),/ON \/ ON \/ ON/);
      await report("morning",{...live,policy:"morning",night_verified:false,night:false,morning:true,confirmed:true,
        outputs:{grid:false,night:false,morning:true}});
      await checkOutputs(["OFF","ON","OFF"]);
      const daytime={...display,dispatch:{...dispatch,...live,grid:true,night:false,
        outputs:{grid:true,night:false,morning:false}}};
      const autoTarget=(target_w,changes={})=>update("on",{display:daytime,target_w,gain:-1.75,...changes});
      for(const watts of [12500,0,17000,8200]){
        await autoTarget(watts);
        await checkOutputs(["ON","OFF","OFF"]);
        assert.equal(await goal.inputValue(),String(watts));
        assert.match(await page.locator("[data-target-help]").textContent(),/Solar Forecast/);
        assert.equal(await goal.evaluate(el=>getComputedStyle(el).opacity),"1");
        assert.equal(await page.evaluate(()=>document.querySelector("sungrow-grid-pid-card")._hass.states["number.sem_export_target"].state),"10000");
      }
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[]);
      if(process.env.PREVIEW_DIR){
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({fullPage:true,scale:"css",path:path.join(process.env.PREVIEW_DIR,"sem-owner-"+engine.name()+"-"+lang+".png")});
      }
      await autoTarget(8200,{expires_at:Date.now()/1000+0.45});
      await target.waitFor({state:"hidden",timeout:3000});
      assert.equal(await goal.inputValue(),"");
      await autoTarget(12000,{display:{...display,dispatch:{...daytime.dispatch,outputs:null}}});
      assert.equal(await goal.inputValue(),"");
      for(const bad of [{outputs:null},{outputs:{grid:null,night:null,morning:null}},
          {outputs:{grid:true,night:true,morning:false}},{outputs_until:1},{outputs_until:until+500},{expires:1}]){
        await report("night",{...live,...bad});
        await checkOutputs(["—","—","—"]);
        assert.equal(await page.locator(".mode-line[data-mode=paused]").count(),3);
        assert.doesNotMatch(await policy.textContent(),/ON|OFF/);
      }
      await report("night",{...live,outputs_until:Date.now()/1000+0.45});
      assert.equal(await managed.last().textContent(),"AUTO");
      assert.equal(await page.locator(".mode-line[data-mode=auto] small").last().textContent(),"Solar Forecast · ON");
      await page.locator(".mode-line[data-mode=paused]").first().waitFor({timeout:2500});
      await checkOutputs(["—","—","—"]);
      await report("telemetry",{...live,policy:"telemetry",telemetry_issue:"bms_charge",telemetry_problem:"stale",
        telemetry_age:1201,telemetry_limit:1200,outputs_until:null,outputs:{grid:null,night:null,morning:null}});
      await checkOutputs(["—","—","—"]);
      assert.match(await status.textContent(),/1201.*1200/);
      await report("night",live);
      await page.evaluate(()=>{const card=document.querySelector("sungrow-grid-pid-card");card.hass={...card._hass,connected:false}});
      assert.deepEqual(await modes.allTextContents(),["—","—","—","—"]);
      assert.equal(await page.locator(".mode-line[data-mode=unavailable]").count(),4);
      await update("unavailable");
      assert.equal(await page.locator("[data-switch]:disabled").count(),3);
      await update("off",{model_status:"off",reason:"off",display:{...display,dispatch:{...dispatch,owner:"manual"}}});
      assert.equal(await page.locator(".mode-line[data-mode=manual]").count(),4);
      assert.deepEqual(await modes.allTextContents(),["ON","OFF","ON","OFF"]);
      assert.equal(await page.locator("[data-switch]:disabled").count(),0);
      assert.equal(await page.getByRole("switch").count(),4);
      assert.equal(await page.locator('[data-position="AUTO"]').count(),0);
      if(process.env.PREVIEW_DIR){
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({fullPage:true,scale:"css",path:path.join(process.env.PREVIEW_DIR,"sem-manual-"+engine.name()+"-"+lang+".png")});
      }
      assert.ok(await goal.isEnabled());
      assert.equal(await goal.inputValue(),"10000");
      assert.doesNotMatch(await page.locator("[data-band-help]").textContent(),/SEM/);
      // A manual draft interrupted by takeover must not be written, retained
      // or replaced with the automatic target after switching back.
      await goal.fill("7500");
      await autoTarget(15300);
      assert.equal(await goal.inputValue(),"15300");
      await update("off",{model_status:"off",reason:"off",display:{...display,dispatch:{...dispatch,owner:"manual"}}});
      assert.ok(await goal.isEnabled());
      assert.equal(await goal.inputValue(),"10000");
      await goal.blur();
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[]);
      await goal.fill("7500");
      await goal.blur();
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[
        ["number","set_value",{entity_id:"number.sem_export_target",value:7500}]
      ]);
      await page.evaluate(()=>pending.resolve());
      // A late manual-service completion cannot unlock controls claimed by Solar.
      await managed.first().click();
      await report("night",live);
      await page.evaluate(()=>pending.resolve());
      await checkOutputs(["OFF","OFF","ON"]);
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[["switch","turn_off",{entity_id:entities[0]}]]);
      await page.evaluate(([lang,display,dispatch])=>publish(lang,["on","on","off","on","off"],
        {display:{...display,dispatch,grid:false},model_status:"paused",reason:"night"},true,true),[lang,display,dispatch]);
      assert.equal(await page.locator("[data-master]").textContent(),"ON");
      assert.match(await page.locator("[data-policy]").textContent(),/OFF \/ ON \/ OFF/);
      assert.match(await page.locator("[data-saved]").textContent(),/ON \/ OFF \/ ON/);
      assert.equal(await page.locator("[data-switch]:disabled").count(),3);
      assert.ok(await page.locator('[data-entity="number.sem_export_target"]').isDisabled());
      const imp=page.locator('[data-switch="switch.sem_import_control"]');
      assert.ok(await imp.isEnabled());
      await imp.click();
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[["switch","turn_on",{entity_id:"switch.sem_import_control"}]]);
      await page.evaluate(()=>pending.resolve());
      await send(["unknown", "unavailable"]);
      assert.equal(await page.locator("[data-switch]:disabled").count(), 4);
      assert.deepEqual(await modes.allTextContents(), Array(4).fill("—"));
      await send(["on", "off", "off", "on", "off"]);
      await modes.last().click();
      await page.evaluate(() => pending.reject(new Error("Missing no-battery-discharge scene")));
      assert.ok(await modes.last().isEnabled());
      assert.equal(await modes.last().textContent(), "OFF");
      assert.match(await page.locator("[data-tariff-status]").textContent(), /no battery discharge/i);
      assert.equal(await page.evaluate(() => calls.splice(0).length), 1);
    }
    // Replace the DOM during a pending request, then lose the entity.
    await modes.first().click();
    await page.evaluate(() => publish("ru", ["on", "off", "off", "off"]));
    assert.ok(await modes.first().isDisabled());
    await page.evaluate(() => publish("ru", ["unavailable", "off", "off", "off"]));
    await page.evaluate(() => pending.resolve());
    assert.ok(await modes.first().isDisabled());
    assert.equal(await modes.first().textContent(), "—");
    await page.evaluate(() => publish("ru", ["off", "off", "off", "off"]));
    assert.ok(await modes.first().isEnabled());
    assert.equal(await modes.first().textContent(), "OFF");
    assert.deepEqual(errors, []);
    console.log("PASS:", engine.name(), browser.version(), device ? "iPhone 14 emulation" : "desktop", "EN/RU/HE");
  } finally {
    await browser.close();
  }
}

(async () => {
  await run(chromium, process.env.CHROMIUM_PATH);
  await run(webkit, process.env.WEBKIT_PATH, devices["iPhone 14"]);
})().catch(error => { console.error(error); process.exitCode = 1; });
