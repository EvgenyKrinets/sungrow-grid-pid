// From the repository root, use Node.js with Playwright installed.
// npx playwright install chromium webkit
// node tests/test_frontend_switches.cjs
const assert = require("node:assert/strict");
const path = require("node:path");
const { chromium, webkit, devices } = require("playwright");

const cardPath = path.join(__dirname, "../custom_components/sungrow_grid_pid/frontend/sungrow-grid-pid-card.js");
const entities = ["grid_target", "import_control", "morning_discharge", "night_tariff"].map(id => "switch.sem_" + id);
const labels = {
  en: ["Grid Target", "Import Control", "Battery Morning Discharge", "Night Tariff Mode"],
  ru: ["Контроль экспорта", "Контроль импорта", "Утренняя разрядка", "Ночной тариф"],
  he: ["יעד ייצוא לרשת", "בקרת יבוא", "פריקת סוללה בבוקר", "תעריף לילה"],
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
      window.publish = (language, values) => {
        document.documentElement.dir = language === "he" ? "rtl" : "ltr";
        const states = Object.fromEntries(values.map((state, i) => [ids[i], {state}]));
        card.hass = {language, states, callService(...args) {
          calls.push(args);
          return new Promise((resolve, reject) => { window.pending = {resolve, reject}; });
        }};
      };
    }, entities);
    const modes = page.getByRole("switch");
    for (const [lang, names] of Object.entries(labels)) {
      const send = states => page.evaluate(([lang, states]) => publish(lang, states), [lang, states]);
      const states = ["on", "off", "on", "off"];
      await send(states);
      assert.equal(await page.locator(".header button").count(), 0);
      assert.equal(await page.locator("[data-day]").count(), 7);
      assert.deepEqual(await page.locator(".section .line strong").allTextContents(), names);
      assert.deepEqual(await modes.evaluateAll(items => items.map(b => b.getAttribute("aria-label"))), names);
      await checkModes(page, states);

      // Exercise both directions on each of the four switches.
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

      await send(["unknown", "unavailable"]); // Other two entities absent.
      assert.equal(await page.locator("[data-switch]:disabled").count(), 4);
      assert.deepEqual(await modes.allTextContents(), Array(4).fill("—"));
      await send(["on", "off", "on", "off"]);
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
