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

## Sungrow Energy Manager 4.7.0

[Что нового · Release notes · מה חדש](RELEASE_NOTES.md)

### Русский

SEM проверяет разрешённый предел и показания инвертора перед приёмом адаптивной цели Solar. Смена таких целей ограничена интервалом 15 минут. При проблемах с данными сохраняются штатные проверки, пауза и механизм восстановления. Ручные параметры, расписание и резерв остаются прежними.

Обновите через HACS обе интеграции до Solar Yield Forecast 1.24.0 и Sungrow Energy Manager 4.7.0 и перезапустите Home Assistant. По умолчанию разрешённый экспорт в оптимизаторе равен нулю. Новая стратегия доступна для просмотра, прежний режим управления сохраняется. Положительное значение разрешает адаптивную цель только при включённом управлении по модели и успешных проверках. Сравнение на экране не включает управление, продажу утром или заряд от сети.

Для совместной работы обновите Solar Yield Forecast до 1.24.0 и Sungrow Energy Manager до 4.7.0. Если источник недоступен, при полном покрытии и свежих показаниях доступна только базовая цель, без новых продаж и принудительных разрядов по прогнозу. Через три часа с успешной проверки прогнозное управление приостанавливается. Со старой версией сохраняется 30-минутное ограничение.

**Лимит зарядки.** SEM принимает точный максимум без округления. При включённом управлении по модели SEM пропустит изменение, если исходный лимит нельзя восстановить с заданным шагом.

**Управление по модели** по умолчанию выключено. При сером **OFF** SEM работает по вашим настройкам, как и раньше. Зелёный **ON** разрешает использовать дневной план из [Solar Yield Forecast 1.24.0](https://github.com/EvgenyKrinets/solar-yield-forecast). Строка под тумблером показывает действующую цель, ожидание или причину паузы.

Модель сравнивает варианты экспорта по прогнозу солнечной выработки, потреблению дома, тарифам, заряду и резерву батареи. SEM временно меняет цель для своего регулятора лимита зарядки. Штатная цель сохраняется. Модель не запускает заряд от сети, принудительную разрядку или продажу из батареи. Импорт и ночной тариф работают по прежним настройкам.

**При ON новые утренние разрядки заблокированы даже на паузе.** Уже начатая разрядка завершается по правилам SEM. Без действующего плана остаётся штатная цель. При OFF снова действует обычное расписание. Ручная смена цели выключает модель.

1. Для автоматического режима обновите через HACS обе интеграции до SEM 4.7.0 и Solar Yield Forecast 1.24.0 в одном Home Assistant. Перезапустите Home Assistant и обновите страницу панели. Оставьте по одной записи каждой интеграции.
2. Проверьте датчики заряда и резерва в обеих интеграциях, расписание тарифа и часовой пояс. Запомните штатную цель экспорта.
3. Днём при работающем «Контроле экспорта» включите модель от имени администратора и подтвердите блокировку новых утренних разрядок. Сверьте статус и рабочую цель. Откройте «Как работает план», чтобы увидеть расчётную разницу в ₪ за период до трёх дней. Фактическая экономия может отличаться.
4. Переключите модель в OFF. Дождитесь завершения восстановления, проверьте штатную цель и утреннее расписание.

### English

SEM checks the permitted limit and inverter readings before accepting a rolling target from Solar. Changes to these targets are spaced by 15 minutes. Existing validation, pause and recovery rules apply on invalid input. Manual settings, schedule and reserve are preserved.

Update both integrations through HACS to Solar Yield Forecast 1.24.0 and Sungrow Energy Manager 4.7.0 and restart Home Assistant. Permitted export in Optimizer defaults to zero, keeping the new strategy in preview and preserving existing control. A positive value allows rolling targets only with Model Control enabled and all checks passed. Comparing scenarios never enables control, morning sales or grid charging.

Pair Solar Yield Forecast 1.24.0 with Sungrow Energy Manager 4.7.0. During an outage only the base target is available with complete coverage and fresh readings. No new forecast sales or forced discharges are allowed. Forecast control pauses three hours after the last successful check. Older peers retain the 30-minute cutoff.

**Charge limit.** SEM reads the exact maximum without rounding. With Model Control on, it skips adjustments if the original limit cannot be restored using the configured step.

**Model Control** defaults to gray **OFF**, leaving SEM on your existing settings. Green **ON** allows a daily plan from [Solar Yield Forecast 1.24.0](https://github.com/EvgenyKrinets/solar-yield-forecast). The line below the switch shows the active target, waiting state or reason for a pause.

The model compares export choices using expected solar production, home use, tariffs, battery charge and reserve. SEM applies a temporary target through its existing charge limit controller. The saved target stays intact. The model requests no grid charging, forced discharge or battery sales. Import and Night Tariff keep their own settings.

**ON blocks new scheduled morning discharges even while paused.** A discharge already running follows the usual SEM stop rules. Without a valid plan the base target applies. OFF restores normal scheduling. Editing the base target turns Model Control off.

1. For automatic control, update both integrations through HACS to SEM 4.7.0 and Solar Yield Forecast 1.24.0 on the same Home Assistant instance. Restart Home Assistant and refresh the dashboard. Use one entry per integration.
2. Check that both integrations use the same charge and reserve sensors, tariff schedule and time zone. Note the base export target.
3. During daylight with Grid Target running, enable Model Control as an administrator and confirm the suspension of new morning discharges. Check the status and working target. Open **How the plan works** for the estimated difference in ₪ over up to three days. Actual savings may differ.
4. Turn Model Control OFF. Allow restoration to finish, then verify the base target and morning schedule.

### עברית

לפני אישור יעד דינמי מ־Solar, מערכת SEM בודקת את מגבלת היצוא המותרת ואת קריאות הממיר. מרווח שינוי היעד הוא 15 דקות. במקרה של נתונים שגויים נשמרים כללי הבדיקה, ההשהיה והשחזור הקיימים. ההגדרות הידניות, לוח הזמנים והרזרבה נשמרים.

עדכנו דרך HACS את שתי האינטגרציות לגרסאות Solar Yield Forecast 1.24.0 ו־Sungrow Energy Manager 4.7.0 והפעילו מחדש את Home Assistant. ברירת המחדל ליצוא המותר במיטוב היא אפס. המצב החדש זמין לצפייה והבקרה הקיימת נשמרת. ערך חיובי מאפשר יעדים דינמיים רק כאשר הבקרה לפי מודל מופעלת וכל הבדיקות עברו בהצלחה. השוואת תרחישים אינה מפעילה בקרה, מכירה בבוקר או טעינה מהרשת.

יש לעדכן יחד את Solar Yield Forecast לגרסה 1.24.0 ואת Sungrow Energy Manager לגרסה 4.7.0. בכשל של השירות ניתן להשתמש רק ביעד הבסיס עם כיסוי מלא וקריאות עדכניות, ללא מכירות חדשות או פריקות כפויות לפי התחזית. בקרת התחזית מושהית שלוש שעות אחרי הבדיקה המוצלחת האחרונה. בגרסאות ישנות נשמרת מגבלת 30 הדקות.

**מגבלת טעינה.** SEM מקבל את המקסימום המדויק ללא עיגול. כשהבקרה לפי מודל פועלת, שינוי יידחה אם לא ניתן לשחזר את המגבלה המקורית בצעד שנקבע.

**בקרה לפי מודל** כבויה כברירת מחדל. במצב **OFF** אפור, SEM ממשיך לעבוד לפי ההגדרות הקיימות. מצב **ON** ירוק מאפשר שימוש בתוכנית יומית של [Solar Yield Forecast 1.24.0](https://github.com/EvgenyKrinets/solar-yield-forecast). השורה מתחת למתג מציגה את היעד הפעיל, המתנה או סיבת ההשהיה.

המודל משווה יעדי ייצוא לפי תחזית הייצור הסולארי, צריכת הבית, התעריפים, מצב הטעינה והרזרבה. SEM מיישם יעד זמני באמצעות בקר מגבלת הטעינה הקיים. היעד הרגיל נשמר. המודל אינו מפעיל טעינה מהרשת, פריקה מאולצת או מכירה מהסוללה. הגדרות היבוא ותעריף הלילה נשמרות.

**מצב ON חוסם הפעלה חדשה של פריקת בוקר גם בהשהיה.** פריקה שכבר החלה תסתיים לפי הכללים הרגילים של SEM. ללא תוכנית תקפה חל היעד הרגיל. מצב OFF מחזיר את לוח הזמנים הרגיל. עריכת היעד הרגיל מכבה את הבקרה לפי המודל.

1. לבקרה אוטומטית עדכנו דרך HACS את SEM לגרסה 4.7.0 ואת Solar Yield Forecast לגרסה 1.24.0 באותה מערכת Home Assistant. הפעילו מחדש את Home Assistant ורעננו את לוח הבקרה. דרושה רשומה אחת לכל אינטגרציה.
2. ודאו שבשתי האינטגרציות נבחרו אותם חיישני טעינה ורזרבה, אותו לוח תעריפים ואותו אזור זמן. רשמו את יעד הייצוא הרגיל.
3. בשעות האור, כאשר בקרת הייצוא פעילה, הפעילו את הבקרה לפי המודל כמנהלי מערכת ואשרו את חסימתן של פריקות בוקר חדשות. בדקו את המצב ואת היעד הפעיל. פתחו את ״איך התוכנית פועלת״ להצגת ההפרש המשוער בשקלים לתקופה של עד שלושה ימים. החיסכון בפועל עשוי להשתנות.
4. העבירו את מתג המודל למצב OFF. המתינו לסיום השחזור ובדקו את היעד הרגיל ואת לוח הזמנים של פריקת הבוקר.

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

The optional switch `switch.sem_model_control` lets an administrator authorize a temporary target for Grid Target. Existing installations start with Model Control off. After enabling it, a restart remembers the switch position. SEM waits for a newly validated plan before applying a model target. The normal Grid Target, Import Control and Night Tariff switches keep their independent settings.

**What changes?** Imagine a saved target of 10,000 W and a model target of 7,500 W. SEM can raise the maximum charging power sooner when solar production exceeds the lower target. A target of 0 W prioritizes charging from available surplus. It does not request an empty battery or guarantee zero export. The normal dead band, delay, step, battery and inverter limits still apply. The planner compares the saved target with 0%, 50%, 75% and 100% of the forecast integration’s export cap, within the supported range. If the estimated improvement does not exceed the daily switching threshold, the plan keeps the saved target.

**What to check before enabling**

- For a new installation add [Solar Yield Forecast](https://github.com/EvgenyKrinets/solar-yield-forecast) and [SEM](https://github.com/EvgenyKrinets/sungrow-grid-pid) as HACS custom integration repositories and configure both integrations under **Settings → Devices & Services**. Direct SEM operation works without the forecasting integration.
- Use matching SOC and reserve entities in percent. The forecast optimizer may inherit those selections from SEM. Check the local tariff schedule and time zone in both. The base target must be a multiple of 100 W up to the lower of 17,000 W and the forecast export cap.
- Confirm the live export reading and charge limit are in watts. A stale or incomplete forecast, missing telemetry, insufficient SOC, a tariff mismatch or little expected sunlight can pause the plan. When inputs are unsafe the controller may also suspend charge adjustments.
- When testing, compare the saved target with the **active** target, then turn the model off. SEM checks whether it still controls the temporary charge limit before restoring it. If the limit was changed externally, SEM respects that change. Check the device if the status shows a restoration error. Disabling the model will not replay a missed morning run.

**Diagnostics** in **Developer Tools → States** for `switch.sem_model_control`

| Attribute | Meaning |
|---|---|
| `sem_model_control` | True identifies the model switch even if it was renamed. The card disables control if it cannot identify exactly one matching switch. |
| `model_status` | `off`, `waiting`, `active`, `paused`, `restoring` or `error`. The switch reports permission to use a plan. Only `active` indicates use of a current plan. |
| `target_w` | Current model target in W. It may match the saved `number.sem_export_target`. |
| `reason` | Status or pause reason. The card translates it into English, Russian or Hebrew. |
| `expires_at` | Unix timestamp in seconds when this plan needs renewal. |
| `gain` | Estimated difference in ₪ from today's choice versus the saved target over a forecast horizon of up to three days. Zero when the plan retains the base target. |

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
| `sensor.sem_manager_status` | Grid Target status / adjustment countdown |
| `sensor.sem_morning_discharge_status` | Discharge outcomes and diagnostic messages |
| `switch.sem_night_tariff` | Enable or disable night tariff schedule |
| `time.sem_tariff_start` | Discount starting time (default 23:00) |
| `time.sem_tariff_end` | Discount end time (default 07:00) |
| `sensor.sem_night_tariff_status` | Last tariff scene command and diagnostic |
| `sensor.sungrow_pid_charge_history` | Sampled charge command history |

Entity IDs may differ if Home Assistant has created duplicates; always confirm in **Developer Tools → States**.

## Dashboard experience

The four sections each have their own toggle. Grid Target also contains the optional Model Control switch. **ON** and **OFF** stay in English across all languages. Section names and status messages follow the Home Assistant language (English, Russian or Hebrew). The weekday buttons select discount start days independently of the Night Tariff toggle.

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
