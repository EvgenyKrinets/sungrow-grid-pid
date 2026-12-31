## Русский

В SEM видны датчик, причина паузы и, при устаревших данных, возраст показания и допустимый предел. Подтверждённое ночное решение отображается отдельно от ожидания дневного экспорта.

- При включённом управлении из Solar без принятого дневного плана SEM сбрасывает отсчёт регулятора экспорта. Команда изменения лимита и показание инвертора отображаются отдельно. Для ночного перехода SEM проверяет состав стандартных сцен Sungrow и доступность возврата.
- Для известных пар Sungrow SEM сверяет значение шаблона с физическим датчиком Modbus. Если они совпадают, свежесть определяет время отчёта датчика, даже когда значение не менялось. После запуска требуется повторное подтверждение.
- В темноте без дневного предложения SEM может отдельно принять ночное решение, если прогноз и показания подтверждены. До начала скидки панель показывает «Вне часов скидки». Само ожидание солнца не разрешает экспорт или утреннюю продажу.
- Если хотя бы одно из показаний предельного тока зарядки или разряда BMS старше 90 секунд, SEM приостанавливает управление по модели, в том числе ночью. При редком опросе пауза может повторяться между отчётами.

Обновите обе интеграции через HACS до Solar Yield Forecast 1.25.1 и Sungrow Energy Manager 4.8.1. Перезапустите Home Assistant один раз и обновите страницу. Настройки опроса, пределы мощности, резерв, тарифы и ручные режимы сохраняются. Защита импорта работает независимо.

## English

SEM identifies the sensor and the reason for a pause. For stale readings it shows the reported age and threshold. A verified night decision is shown separately while daytime export waits for sunlight.

- When Solar controls SEM, losing the daylight plan cancels the export controller countdown. Charge requests and device readings are distinct. A separate night transition requires the standard Sungrow scenes and an available return path.
- For recognized Sungrow pairs, SEM compares the template with the physical Modbus sensor. When they agree, the sensor report determines freshness even if the value stayed constant. After startup SEM waits for a second report.
- In darkness with no daytime offer, SEM can accept a separate night decision when forecast and readings are verified. Before the discount starts, the panel says “Outside discount hours”. Waiting for sunlight alone never authorizes export or a morning sale.
- If either BMS charge or discharge current limit is more than 90 seconds old, SEM pauses model control, including at night. With infrequent polling the pause can recur between reports.

Update both integrations in HACS to Solar Yield Forecast 1.25.1 and Sungrow Energy Manager 4.8.1. Restart Home Assistant once and reload the page. Polling intervals, power limits, reserve, tariffs and manual settings stay unchanged. Import Control remains independent.

## עברית

SEM מציג את החיישן ואת סיבת ההשהיה. כשקריאה מתיישנת, מוצגים הזמן שחלף מהדיווח והסף המותר. החלטת לילה מאומתת מוצגת בנפרד בזמן שהיצוא בשעות היום ממתין לשמש.

- כאשר Solar שולטת ב־SEM, בהיעדר תוכנית יום מאושרת מתאפסת הספירה לאחור של בקר הייצוא. בקשת שינוי מגבלת הטעינה וקריאת הממיר מוצגות בנפרד. מעבר לילה עצמאי דורש את סצנות Sungrow הרגילות ונתיב חזרה זמין.
- בזוגות מוכרים של Sungrow משווה SEM את ערך התבנית לקריאת חיישן Modbus הפיזי. אם הערכים תואמים, זמן הדיווח של החיישן קובע את עדכניות הנתון גם כשהערך קבוע. לאחר ההפעלה SEM ממתין לדיווח שני.
- בשעות החשכה, כשאין הצעת יצוא ליום, SEM יכול לאשר החלטת לילה נפרדת לאחר אימות התחזית והקריאות. לפני תחילת ההנחה מוצג ״מחוץ לשעות ההנחה״. המתנה לשמש כשלעצמה אינה מתירה יצוא או מכירת בוקר.
- אם חלפו יותר מ־90 שניות מהדיווח על אחת ממגבלות זרם הטעינה או הפריקה של ה־BMS, בקרת המודל ב־SEM מושהית גם בלילה. בדגימה בתדירות נמוכה ההשהיה עשויה לחזור בין דיווחים.

עדכנו דרך HACS את Solar Yield Forecast לגרסה 1.25.1 ואת Sungrow Energy Manager לגרסה 4.8.1. הפעילו מחדש את Home Assistant פעם אחת ורעננו את הדף. מרווחי הדגימה, מגבלות ההספק, העתודה, התעריפים וההגדרות הידניות נשמרים. בקרת היבוא נשארת עצמאית.
