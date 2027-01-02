# Changelog — Sungrow Energy Manager

The latest stable release is documented in [GitHub Releases](https://github.com/EvgenyKrinets/sungrow-grid-pid/releases). This project retains the historical domain `sungrow_grid_pid` for upgrade compatibility.

## v4.10.1 — 2027-01-02 · OFF / AUTO / ON

**Русский** Тумблеры экспорта, утренней разрядки и ночного тарифа показывают, кто управляет каждой функцией. **OFF** слева и **ON** справа означают ручное управление в SEM. **AUTO** по центру означает, что управляет Solar Forecast. Под названием функции видно последнее подтверждённое решение. Например, **Solar Forecast · OFF** означает, что автоматика оставила функцию выключенной. Если подтверждения нет, рядом с **AUTO** появляется «Пауза». При потере связи вместо положения появляется прочерк.

**English** The export, morning discharge and night tariff switches show who controls each function. **OFF** on the left and **ON** on the right indicate manual control in SEM. **AUTO** in the middle means Solar Forecast is in control. The line below each heading shows the confirmed decision. For example, **Solar Forecast · OFF** means the model has left that function off. Without a confirmed decision, **AUTO** stays visible and the note says “Paused”. A dash replaces the switch position if the connection is lost.

**עברית** מתגי היצוא, פריקת הבוקר ותעריף הלילה מציגים מי שולט בכל פעולה. **OFF** משמאל ו־**ON** מימין מציינים שליטה ידנית ב־SEM. במצב **AUTO** שבמרכז, Solar Forecast מנהל את הפעולה. מתחת לכותרת מופיעה ההחלטה המאושרת. לדוגמה, **Solar Forecast · OFF** פירושו שהמודל השאיר את הפעולה כבויה. כשאין החלטה מאושרת, המתג נשאר במצב **AUTO** ומופיע הכיתוב ״בהשהיה״. בעת ניתוק מופיע מקף במקום מצב המתג.

## v4.10.0 — 2027-01-02 · Smooth surplus charging, sunset SOC and guided setup

**Русский** По умолчанию SEM меняет лимит плавно, до **200 Вт/мин**. Для инвертора с шагом 100 Вт это один шаг за 30 секунд. Solar пересчитывает цель экспорта примерно каждые пять минут и при изменении условий. В истории Home Assistant доступен датчик `sensor.sem_active_export_target`. Solar рассчитывает, сколько мощности можно отдавать в сеть, чтобы оставшейся солнечной энергии хватило для дома и достижения цели к концу выработки. При слабом прогнозе зарядка может начаться утром. Утренняя продажа из батареи возможна только при нехватке места для ожидаемого избытка и положительном экономическом эффекте. При совместном управлении Solar и SEM используют доступные значения без проверки возраста отчёта датчика и без ожидания повторного опроса.

**English** SEM normally changes the charge limit by up to **200 W/min** by default. On a 100 W device this means one step every 30 seconds. Solar recalculates the export target about every five minutes and when conditions change. Home Assistant records the accepted target in `sensor.sem_active_export_target`. Solar finds the highest export setpoint that still leaves enough forecast PV to serve the house and reach the requested SOC by the end of production. Low generation can require an early start. Morning battery sales require insufficient space for otherwise curtailed solar energy and a positive economic result. Paired control uses available values without checking sensor age or waiting for another poll.

**עברית** כברירת מחדל SEM משנה את מגבלת הטעינה בהדרגה בקצב של עד **200 ואט לדקה**. בממיר עם צעד של 100 ואט מתבצע צעד כל 30 שניות. Solar מחשב את יעד היצוא בערך כל חמש דקות ובשינוי התנאים. היעד שאושר נשמר בהיסטוריה של `sensor.sem_active_export_target`. Solar מחשב את יעד היצוא הגבוה ביותר שמשאיר מספיק אנרגיה לפי התחזית לצריכת הבית ולהגעה ליעד הטעינה בסוף הייצור. כשהתחזית נמוכה ייתכן שהטעינה תתחיל בבוקר. מכירה מהסוללה בבוקר אפשרית רק אם חסר מקום לעודפים הצפויים ויש תועלת כלכלית. בבקרה משותפת משתמשים בערכים הזמינים ללא בדיקת גיל הדיווח וללא המתנה לדגימה נוספת.

## v4.9.0 — Solar ownership and BMS report timing

**Русский** В SEM у переключателей экспорта, ночного тарифа и утренней разрядки появляется отметка **Управляет Solar Forecast**. ON и OFF показывают подтверждённое решение. Прочерк означает, что подтверждения сейчас нет. Для возврата к сохранённым ручным настройкам выключите управление по модели в **Solar → Оптимизация**. Защита импорта остаётся независимой. Только для двух проверенных датчиков Modbus предельного тока зарядки и разрядки BMS допустимый возраст отчёта составляет 1 200 секунд включительно. При опросе каждые 600 секунд SEM ждёт следующий отчёт без изменения расписания. Недоступность, неверные единицы или расхождение показаний блокируют решение сразу. Для напряжения батареи и обратного чтения предела разрядки сохраняется порог 90 секунд.

**English** In SEM the export, night tariff and morning discharge switches show **Controlled by Solar Forecast**. ON and OFF indicate a verified decision. A dash means confirmation is unavailable. Turn off Model Control under **Solar → Optimization** to return to saved manual settings. Import Control stays independent. Only the two verified Modbus BMS charge and discharge current limits can be up to 1,200 seconds old. SEM accommodates 600-second polling without changing the schedule. Unavailability, invalid units or conflicting readings block a decision immediately. Battery voltage and discharge power limit readback retain their 90-second checks.

**עברית** ב־SEM מתגי היצוא, תעריף הלילה ופריקת הבוקר מסומנים כשהם בשליטת Solar Forecast. ‏ON ו־OFF מציינים החלטה שאומתה. מקף מציין שאין אישור כעת. כדי לחזור להגדרות הידניות השמורות, כבו את בקרת המודל דרך **Solar ← אופטימיזציה**. בקרת היבוא נשארת עצמאית. רק לשני חיישני Modbus המאומתים של מגבלות זרם הטעינה והפריקה של ה־BMS מותר גיל דיווח של עד 1,200 שניות כולל. SEM תומך בדגימה כל 600 שניות בלי לשנות את התזמון. חוסר זמינות, יחידות שגויות או אי־התאמה חוסמים החלטה מיד. למתח הסוללה ולקריאה החוזרת של מגבלת הספק הפריקה נשמר הסף של 90 שניות.

## v4.8.1 — Physical sensor evidence and night decisions

**Русский** В SEM видны датчик, причина паузы и, при устаревших данных, возраст показания и допустимый предел. Подтверждённое ночное решение отображается отдельно от ожидания дневного экспорта. Если хотя бы одно из показаний предельного тока зарядки или разряда BMS старше 90 секунд, SEM приостанавливает управление по модели, в том числе ночью. При редком опросе пауза может повторяться между отчётами.

**English** SEM identifies the sensor and the reason for a pause. For stale readings it shows the reported age and threshold. A verified night decision is shown separately while daytime export waits for sunlight. If either BMS charge or discharge current limit is more than 90 seconds old, SEM pauses model control, including at night. With infrequent polling the pause can recur between reports.

**עברית** SEM מציג את החיישן ואת סיבת ההשהיה. כשקריאה מתיישנת, מוצגים הזמן שחלף מהדיווח והסף המותר. החלטת לילה מאומתת מוצגת בנפרד בזמן שהיצוא בשעות היום ממתין לשמש. אם חלפו יותר מ־90 שניות מהדיווח על אחת ממגבלות זרם הטעינה או הפריקה של ה־BMS, בקרת המודל ב־SEM מושהית גם בלילה. בדגימה בתדירות נמוכה ההשהיה עשויה לחזור בין דיווחים.

## v4.8.0 — One Forecast control

- Display saved manual modes separately from Solar decisions. Preserve independent Import Control.
- Verify short-lived policies, scene readback and restart ownership across midnight.
- Require an explicit bounded PV-only morning plan, thermal and BMS evidence and a physical SOC stop.

## v4.7.0 — Rolling export targets

- Accept a rolling target only from a compatible planner with an explicit limit and current inverter evidence.
- Recheck telemetry, reserve and the night switch. Keep baseline recovery available during the 15-minute holdoff.
- Keep model control, export, tariff settings and the existing charge-limit recovery guard intact.

## v4.6.0 — Hourly weather and charge recovery

- Accept hourly source checks from Solar 1.23.0. Keep the original expiry of an accepted plan through a short weather request. Pause forecast decisions after three hours without a successful check.
- Keep charge limits unchanged when a reported maximum cannot be restored exactly. Explain the guard before starting a PID delay.
- Cover mixed versions, telemetry loss, request timeouts and restore races in tests.

## v4.5.1 — Charge limit readback

- **RU** Управление по модели принимает точное максимальное показание лимита зарядки, даже если шаг от минимума не попадает в максимум. Правила записи и восстановления сохранены.
- **EN** Model Control accepts the exact maximum charge limit reported by HA even when the step from the minimum misses it. Command and restore values still follow the original grid.
- **HE** בקרה לפי מודל מקבלת את הערך המרבי המדויק של מגבלת הטעינה המדווחת ב־HA גם כשצעדים מהערך המזערי אינם מגיעים אליו. כללי הכתיבה והשחזור נשמרו.

## v4.5.0 — Model Control status

### Русский

- **Управление по модели** вынесено в начало карточки под текущие показания. В блоке экспорта собраны цель, допуск, задержка и шаг.
- Видны причина паузы, свежесть прогноза, заряд и резерв, базовая и действующая цель. Подтверждение версии плана и сверка лимита зарядки в HA показаны отдельно.
- Для сверки планов обновите Solar Yield Forecast до 1.22.0. После обновления обеих интеграций перезапустите Home Assistant и обновите страницу. Правила управления, блокировки и сохранённые настройки не изменились.

### English

- **Model Control** now appears below current readings. The export target, dead band, delay and step stay together.
- The panel shows the pause reason, forecast freshness, SOC, backup reserve and base and effective targets. Plan revision confirmation and the HA charge limit readback are separate.
- Pair with Solar Yield Forecast 1.22.0 for plan verification. After updating both integrations, restart Home Assistant and refresh the page. Control policy, interlocks and saved settings are unchanged.

### עברית

- **בקרה לפי מודל** מוצגת בראש הכרטיס מתחת למדידות. יעד היצוא, תחום הסטייה, ההשהיה והצעד מוצגים יחד.
- הכרטיס מציג את סיבת ההשהיה, עדכניות התחזית, מצב הטעינה, הרזרבה ויעדי הבקרה. אישור גרסת התוכנית וקריאת מגבלת הטעינה ב־HA מוצגים בנפרד.
- לאימות התוכנית עדכנו את Solar Yield Forecast לגרסה 1.22.0. לאחר עדכון שתי האינטגרציות הפעילו מחדש את Home Assistant ורעננו את הדף. כללי הבקרה, מנגנוני ההגנה וההגדרות נשמרו.

## v4.4.0 — Model Control

### Русский

Добавлено «Управление по модели» для Solar Yield Forecast 1.21.0. По умолчанию режим выключен. При ON SEM использует проверенную временную цель экспорта и блокирует новые утренние разрядки даже на паузе. Штатная цель и расписание сохранены. В карточке видны рабочая цель, причины паузы и расчётная выгода.

### English

Optional Model Control for Solar Yield Forecast 1.21.0 starts OFF. ON allows a validated temporary export target and blocks new scheduled morning discharges even during a pause. The base target and schedule are preserved. The card shows the working target, reasons for pauses and the estimated benefit.

### עברית

נוספה בקרה לפי מודל עבור Solar Yield Forecast 1.21.0. המצב כבוי כברירת מחדל. מצב ON מאפשר שימוש ביעד ייצוא זמני שנבדק וחוסם הפעלות חדשות של פריקת בוקר גם בהשהיה. היעד הרגיל ולוח הזמנים נשמרים. הכרטיס מציג את היעד הפעיל, סיבות להשהיה ותועלת משוערת.

## v4.3.0 — ON/OFF

### Русский

Во всех четырёх разделах карточки тумблеры показывают состояние функции в Home Assistant. Зелёный **ON** означает «включено», серый **OFF** — «выключено». Тумблер контроля экспорта заменил «СТАРТ/СТОП». Логика управления не изменилась.

### English

All four mode toggles show the Home Assistant switch state. Green **ON** means enabled and gray **OFF** means disabled. The Grid Target toggle replaces **START/STOP**. Control logic is unchanged.

### עברית

המתגים של ארבעת המצבים מציגים את המצב ב־Home Assistant. **ON** בירוק פירושו מופעל ו־**OFF** באפור פירושו כבוי. מתג יעד הייצוא מחליף את כפתור ״הפעל/עצור״. כללי הבקרה נשארו ללא שינוי.

## v4.2.1 — Lovelace

### Русский

В 4.2.1 исправлена загрузка на Home Assistant 2025.1 и регистрация панели в разных версиях Lovelace. Повторная настройка сохраняет существующие представления. Удалять панель и создавать интеграцию заново не нужно.

### English

Version 4.2.1 fixes startup on Home Assistant 2025.1 and dashboard registration across Lovelace versions. Reconfiguration preserves existing views. Keep your dashboard and integration entry.

### עברית

גרסה 4.2.1 מתקנת את הטעינה ב־Home Assistant 2025.1 ואת רישום לוח הבקרה בגרסאות שונות של Lovelace. הגדרה חוזרת שומרת על התצוגות הקיימות. אין צורך למחוק את לוח הבקרה או את הרשומה.

## v4.2.0 — Tariff diagnostics

### Русский

В атрибутах `sensor.sem_night_tariff_status` теперь видны начало и конец скидки, дни начала по ISO (1 — понедельник, 7 — воскресенье), часовой пояс Home Assistant и признак включения управления. Solar Yield Forecast 1.16.0 может сверить и однократно скопировать расписание. Переключатель управления не меняет условия поставщика. При выключенном управлении правка расписания оставляет статус «Выкл.».

Сохраните существующую запись. После обновления через HACS перезапустите Home Assistant, обновите страницу и проверьте восстановленные дни и время. Сцены, приоритет утренней разрядки и лимиты не меняются.

### English

The attributes of `sensor.sem_night_tariff_status` now expose start and end times, ISO start weekdays (Monday 1 to Sunday 7), the Home Assistant time zone and whether control is enabled. Solar Yield Forecast 1.16.0 can compare or copy this schedule once. Editing the schedule while control is disabled leaves the status off. The switch does not change utility billing.

Keep your existing entry. After updating via HACS, restart Home Assistant, refresh the page and check the restored times and weekdays. Scene selection, morning discharge priority and limits are unchanged.

### עברית

במאפייני `sensor.sem_night_tariff_status` מוצגים זמני ההתחלה והסיום, ימי ההתחלה לפי ISO (שני 1 עד ראשון 7), אזור הזמן של Home Assistant ומצב הבקרה. Solar Yield Forecast 1.16.0 יכול להשוות או להעתיק את לוח הזמנים פעם אחת. עריכה כשהבקרה כבויה משאירה את המצב כבוי. המתג אינו משנה את תעריף הספק.

שמרו על הרשומה הקיימת. לאחר עדכון דרך HACS הפעילו מחדש את Home Assistant, רעננו את הדף ובדקו את השעות והימים ששוחזרו. בחירת הסצנות, העדיפות לפריקת הבוקר והמגבלות נשארות ללא שינוי.

## v4.1.2 — Import limit saturation
- Stop the adjustment timer and display zero step at the effective minimum or maximum discharge limit.
- Calculate the achievable bounded step before the delay, rather than displaying the raw import error.
- Respect the configured device minimum (e.g. 10 W) and original discharge limit; resume when a useful adjustment is possible.

## v4.1.1 — Import diagnostics and tariff coordination
- Zero/low import with no active compensation is normal idle operation, even without battery telemetry.
- Detailed input, SOC, reserve and stale-reading diagnostics in RU/EN/HE; safety checks remain mandatory before discharge adjustment.
- Report pending tariff scene transitions and reset import sample tracking on successful transition.

## v4.1.0 — Bidirectional Import Control
- Independent import switch; default 15000 W target, 500 W tolerance, 2 s delay.
- Signed incremental discharge limit changes, bounded by original limit and entity range.
- Restore original limit on disable; respect external changes and coordinate with tariff and morning discharge.
- Fresh readings, valid units, SOC and reserve safeguards.
- Native number/switch/sensor entities, RU/EN/HE dashboard and setup guide.
- Regression tests for import arithmetic.

## v4.0.9 — Product documentation and image refresh

- Regenerated the high-resolution product banner with a Night Tariff feature panel, keeping the original marketing image archived.
- Updated README, product illustrations, and the three-mode architecture diagram.
- Added a detailed Night Tariff setup/verification guide.
- Reviewed HACS naming, integration entity listings, and user-facing documentation.
- No changes to inverter or battery control algorithms.

## v4.0.8 — Night Tariff Mode

**Automatically use the cheaper night tariff without discharging the battery.** Enable the independent **Night Tariff Mode** switch on the SEM dashboard.

- **Default discount:** 23:00–07:00, Sunday–Thursday *starting nights* (Home Assistant local time). A Thursday night continues through Friday 07:00; Friday and Saturday nights are excluded.
- During discount SEM activates the selected **Self-Consumption Mode (no battery discharge)** scene. Outside discount it activates the usual **Self-Consumption Mode (max battery discharge)** scene.
- The tariff has its **own ON/OFF switch** and works even if Grid Target is STOP. Its state survives Home Assistant restarts.
- Edit **Discount Start** and **Discount End** directly on the dashboard using native Home Assistant time entities. Defaults: 23:00 and 07:00.
- **One command per transition**, not once a second. If an entity/service is temporarily unavailable the controller reports a diagnostic and retries.
- **Morning Forced Discharge takes priority** when active. After its reserved SOC threshold is reached, SEM returns to the tariff-appropriate scene, not blindly to max-discharge mode.
- Disabling Night Tariff returns to normal Self-Consumption when SEM has previously applied a tariff scene, except when Forced Discharge is running.
- An additional integration option selects **Night tariff — no battery discharge scene** (automatically suggested when a unique scene with that friendly name exists).
- New entities: `switch.sem_night_tariff`, `time.sem_tariff_start`, `time.sem_tariff_end`, `sensor.sem_night_tariff_status`.

**Important hardware verification:** In the example screenshot, the scene called **Self-Consumption Mode (no battery discharge)** displays **Battery max discharge power = 25,000 W**. That value alone does **not** disable battery discharge. Check that activating the scene actually makes the home draw energy from the grid while PV is insufficient. Adjust the scene in Sungrow/Home Assistant if necessary. SEM switches scenes; it cannot guarantee the effect of a misconfigured scene.

**Tariff calendar assumption:** The selected nights begin Sunday, Monday, Tuesday, Wednesday and Thursday. The Thursday 23:00 → Friday 07:00 window **is included**; Friday 23:00 and Saturday 23:00 starts are excluded. Confirm this matches your utility's contract. No special public-holiday calendar is included.

## v4.0.7 — Reliable Start Time picker

- Fix the **Morning Discharge → Start Time** clock popup sometimes disappearing while Home Assistant updates live export power and battery status.
- The Lovelace card now updates values, status labels, and buttons **in place** instead of replacing the entire card after each HA state event.
- While the native browser time picker is open, its draft value and DOM element remain intact. The selected time is saved using the existing `time.set_value` service.
- Includes a JavaScript regression test simulating 1,000 consecutive Home Assistant state updates with an open picker.
- No changes to export control, charge limits, battery discharge or the morning schedule logic.

## v4.0.6 — HACS presentation update

- The HACS repository display name is now **Sungrow Energy Manager**, matching the Home Assistant integration.
- The release includes the full product-style README and uploaded high-resolution showcase banner so HACS can render the updated documentation when this version is selected.
- No change to grid or battery control logic since v4.0.5.

## v4.0.5 — Reliable restart recovery

- Both **Grid Target (START/STOP)** and **Battery Morning Discharge (ON/OFF)** remember their previous positions after a Home Assistant restart and normal integration reload.
- Active Morning Forced Discharge is **no longer cancelled unconditionally** during SEM startup. SEM resumes monitoring it when both switches were enabled and valid SOC is above the configured backup reserve.
- If reserve is reached, required SOC data are invalid/unavailable, or the controller was disabled, SEM attempts to exit Forced Discharge via its configured Self-Consumption scene rather than leaving forced discharge unmanaged.
- Existing installations are upgraded in place. For the first upgrade from older versions, SEM attempts to migrate the last saved native switch states; thereafter it stores the intended ON/OFF values independently.
- **After upgrading from v4.0.4 or earlier, verify the two switches once.** If their previous ON states were not saved by Home Assistant, turn them on once. Future restarts will remember them.
- Normal battery and inverter protections remain authoritative. Reissuing a scene or service command does not confirm the physical inverter mode; monitor it during the first reboot test.
