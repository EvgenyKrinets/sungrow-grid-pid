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

async function checkModes(page, states) {
  const modes = await page.getByRole("switch").evaluateAll(buttons => buttons.map(button => {
    const track = button.querySelector(".track");
    const thumb = getComputedStyle(track, "::after");
    const offset = thumb.transform === "none" ? 0 : new DOMMatrix(thumb.transform).m41;
    const center = parseFloat(thumb.left) + offset + parseFloat(thumb.width) / 2;
    const [r, g, b] = getComputedStyle(track).backgroundColor.match(/\d+/g).map(Number);
    const rect = button.getBoundingClientRect();
    return {
      entity: button.dataset.switch,
      text: button.textContent.trim(),
      checked: button.getAttribute("aria-checked"),
      color: g > r && g > b ? "green" : r === g && g === b ? "gray" : "other",
      right: center > track.clientWidth / 2,
      fits: rect.height >= 44 && rect.left >= 0 && rect.right <= innerWidth,
    };
  }));
  assert.deepEqual(modes, states.map((state, i) => ({
    entity: entities[i], text: state.toUpperCase(), checked: String(state === "on"),
    color: state === "on" ? "green" : "gray", right: state === "on", fits: true,
  })));
}

async function run(engine, executablePath, device) {
  const browser = await engine.launch({executablePath});
  try {
    const page = await browser.newPage({...device, reducedMotion: "reduce"});
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.setContent('<meta name="viewport" content="width=device-width,initial-scale=1"><sungrow-grid-pid-card></sungrow-grid-pid-card>');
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
    const modes = page.getByRole("switch");
    for (const [lang, names] of Object.entries(labels)) {
      const send = states => page.evaluate(([lang, states]) => publish(lang, states), [lang, states]);
      const states = ["on", "off", "off", "on", "off"];
      await send(states);
      assert.equal(await page.locator(".header button").count(), 0);
      assert.equal(await page.locator("[data-day]").count(), 7);
      assert.deepEqual(await page.locator(".section .line strong").allTextContents(), names);
      assert.deepEqual(await modes.evaluateAll(items => items.map(b => b.getAttribute("aria-label"))), names);
      await checkModes(page, states);
      // Cancelled model activation must send no command.
      await page.evaluate(()=>{allow=false;confirmations.length=0;});
      await modes.nth(1).click();
      assert.match(await page.evaluate(()=>confirmations[0]),{en:/until OFF/,ru:/до выключения/,he:/עד לכיבוי/}[lang]);
      assert.equal(await page.evaluate(()=>calls.length),0);
      await page.evaluate(()=>{allow=true;});

      // Exercise both directions on each of the five switches.
      for (let round = 0; round < 2; round++) {
        for (const [i, entity_id] of entities.entries()) {
          const button = modes.nth(i);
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
      await update("on",{expires_at:Date.now()/1000+0.5});
      await target.waitFor({state:"hidden",timeout:3000});
      assert.equal(await target.textContent(),"");
      for(const state of ["off","unknown","unavailable"]){
        await update(state);
        assert.equal(await target.textContent(),"");
        assert.equal(await modes.nth(1).getAttribute("aria-checked"),"false");
      }
      await page.setViewportSize(size);
      // With no administrator rights, OFF cannot be enabled. ON remains stoppable.
      await page.evaluate(lang=>publish(lang,["on","off"],null,false,true),lang);
      assert.ok(await modes.nth(1).isDisabled());
      assert.match(await page.locator("[data-model-notice]").textContent(),{en:/administrator/,ru:/администратор/,he:/מנהל/}[lang]);
      await page.evaluate(lang=>publish(lang,["on","on"],null,false,true),lang);
      assert.ok(await modes.nth(1).isEnabled());
      assert.equal(await modes.nth(1).textContent(),"ON");
      await page.evaluate(()=>{confirmations.length=0;});
      await modes.nth(1).click();
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[["switch","turn_off",{entity_id:"switch.my_model"}]]);
      assert.equal(await page.evaluate(()=>confirmations.length),0);
      await page.evaluate(()=>pending.resolve());
      await page.evaluate(lang=>publish(lang,["on","off"],null,true,true),lang);
      await modes.nth(1).click();
      assert.deepEqual(await page.evaluate(()=>calls.splice(0)),[["switch","turn_on",{entity_id:"switch.my_model"}]]);
      await page.evaluate(()=>pending.resolve());
      await send(["on"]);
      assert.ok(await modes.nth(1).isDisabled());
      assert.equal(await modes.nth(1).textContent(),"—");
      await send(["unknown", "unavailable"]); // Other three entities absent.
      assert.equal(await page.locator("[data-switch]:disabled").count(), 5);
      assert.deepEqual(await modes.allTextContents(), Array(5).fill("—"));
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
