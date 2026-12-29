# Import Control / Контроль импорта / בקרת יבוא

## English

Green **ON** means Import Control is enabled. It can stay idle while import is within limits. Gray **OFF** means the controller is disabled. Check `sensor.sem_import_status` for the current activity.

Enable Import Control on the dashboard only after verifying the import and discharge-limit entities use W and the battery SOC and backup reserve are configured. Defaults: 15000 W, 500 W, 2 s. For a 0 W baseline, 18000 W import requests 3000 W, then 16000 W import requests another 1000 W (4000 W total), provided each reading is fresh and the deviation persists. A 13000 W import requests a 2000 W reduction. Never reduce below the original limit. Switch OFF restores the original limit if SEM still owns it. Morning discharge and tariff scene changes take priority. Verify actual battery discharge and grid import in a supervised test. This does not replace breaker or inverter protections.

## Русский

Зелёный **ON** означает, что контроль импорта включён. Пока импорт в допустимых пределах, контроллер может бездействовать. Серый **OFF** означает, что контроль выключен. Текущий статус показывает `sensor.sem_import_status`.

Включите контроль импорта на панели после проверки единиц Вт и настройки SOC/резерва. По умолчанию 15000 Вт, 500 Вт, 2 с. При исходном лимите 0 Вт импорт 18000 Вт задаёт 3000 Вт разрядки, затем импорт 16000 Вт добавляет 1000 Вт (итого 4000 Вт). При снижении импорта до 13000 Вт лимит уменьшается на 2000 Вт. Ниже исходного лимита контроллер не опускается. При выключении восстанавливает исходное значение, если оно не было изменено извне. Утренняя разрядка и смена тарифной сцены имеют приоритет. Проверьте реальные показания под наблюдением; функция не заменяет автомат защиты и ограничения инвертора.

## עברית

**ON** בירוק מציין שבקרת היבוא מופעלת. כל עוד היבוא בתחום המותר, ייתכן שהבקר לא יבצע התאמות. **OFF** באפור מציין שהבקרה כבויה. אפשר לבדוק את הפעילות הנוכחית ב־`sensor.sem_import_status`.

יש להפעיל את בקרת היבוא בלוח הבקרה לאחר בדיקת יחידות W והגדרת SOC ורזרבת גיבוי. ברירת מחדל: 15000 W, סטייה 500 W, השהיה 2 שניות. כאשר מגבלת הפריקה המקורית היא אפס, יבוא של 18000 W מגדיר 3000 W פריקה; יבוא של 16000 W לאחר מכן מוסיף 1000 W. יבוא של 13000 W מפחית 2000 W. הבקר אינו יורד מתחת למגבלה המקורית. בכיבוי משוחזרת המגבלה המקורית אם לא שונתה מבחוץ. לפריקת הבוקר ולמעבר בין סצנות תעריף יש עדיפות. יש לבדוק את ההספק בפועל תחת השגחה. הבקרה אינה תחליף להגנות החשמל.

### v4.1.1 diagnostics / Диагностика / אבחון
Zero import with no active compensation is normal. При нулевом импорте без активной компенсации ошибки быть не должно. יבוא אפס ללא פיצוי פעיל הוא מצב תקין. Actual discharge changes still require valid SOC, reserve, fresh data and W units.

### v4.1.2
At the minimum discharge limit (e.g. 10 W), no further reduction is attempted. The adjustment is zero and the timer stops. При минимальном лимите (например 10 Вт) шаг равен нулю и таймер остановлен. במגבלת הפריקה המזערית (למשל 10 W) צעד הוויסות אפס והטיימר נעצר.
