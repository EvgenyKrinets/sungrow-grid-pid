## Sungrow Energy Manager 4.2.0

### Русский

В атрибутах `sensor.sem_night_tariff_status` теперь видны начало и конец скидки, дни начала по ISO (1 — понедельник, 7 — воскресенье), часовой пояс Home Assistant и признак включения управления. Solar Yield Forecast 1.16.0 может сверить и однократно скопировать расписание. Переключатель управления не меняет условия поставщика. При выключенном управлении правка расписания оставляет статус «Выкл.».

Сохраните существующую запись. После обновления через HACS перезапустите Home Assistant, обновите страницу и проверьте восстановленные дни и время. Сцены, приоритет утренней разрядки и лимиты не меняются.

### English

The attributes of `sensor.sem_night_tariff_status` now expose start and end times, ISO start weekdays (Monday 1 to Sunday 7), the Home Assistant time zone and whether control is enabled. Solar Yield Forecast 1.16.0 can compare or copy this schedule once. Editing the schedule while control is disabled leaves the status off. The switch does not change utility billing.

Keep your existing entry. After updating via HACS, restart Home Assistant, refresh the page and check the restored times and weekdays. Scene selection, morning discharge priority and limits are unchanged.

### עברית

במאפייני `sensor.sem_night_tariff_status` מוצגים זמני ההתחלה והסיום, ימי ההתחלה לפי ISO (שני 1 עד ראשון 7), אזור הזמן של Home Assistant ומצב הבקרה. Solar Yield Forecast 1.16.0 יכול להשוות או להעתיק את לוח הזמנים פעם אחת. עריכה כשהבקרה כבויה משאירה את המצב כבוי. המתג אינו משנה את תעריף הספק.

שמרו על הרשומה הקיימת. לאחר עדכון דרך HACS הפעילו מחדש את Home Assistant, רעננו את הדף ובדקו את השעות והימים ששוחזרו. בחירת הסצנות, העדיפות לפריקת הבוקר והמגבלות נשארות ללא שינוי.
