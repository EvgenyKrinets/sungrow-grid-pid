## Sungrow Energy Manager 4.3.0

### Русский

В разделах «Контроль экспорта», «Контроль импорта», «Утренняя разрядка» и «Ночной тариф» появились одинаковые тумблеры. Зелёный **ON** означает, что функция включена в Home Assistant, серый **OFF** — выключена. Вместо кнопки «СТАРТ/СТОП» в шапке карточки используйте тумблер рядом с заголовком «Контроль экспорта».

Если состояние неизвестно или недоступно, тумблер блокируется и показывает прочерк (**—**). Строка состояния поясняет, что происходит сейчас. Например, **ON** у утренней разрядки означает, что расписание включено. Сама разрядка начнётся в заданное время, если выполнены условия запуска.

Алгоритмы управления, расписания и лимиты не изменились. После обновления через HACS перезапустите Home Assistant и обновите страницу панели.

### English

Grid Target, Import Control, Battery Morning Discharge and Night Tariff Mode now each have an ON/OFF toggle. Green **ON** means Home Assistant reports the mode as enabled. Gray **OFF** means it is disabled. The toggle beside **Grid Target** replaces the **START/STOP** button in the card header.

If the state is unknown or unavailable, the toggle is disabled and shows a dash (**—**). Check each section’s status line for current activity. For example, Morning Discharge can show **ON** while waiting for its scheduled start.

Control logic, schedules and limits are unchanged. After updating through HACS, restart Home Assistant and refresh the dashboard.

### עברית

לכל אחד מארבעת המצבים יש כעת מתג באותו עיצוב — יעד ייצוא לרשת, בקרת יבוא, פריקת סוללה בבוקר ותעריף לילה. **ON** בירוק מציין שהמצב מופעל ב־Home Assistant ו־**OFF** באפור מציין שהוא כבוי. המתג לצד הכותרת ״יעד ייצוא לרשת״ מחליף את כפתור ״הפעל/עצור״ שבראש הכרטיס.

אם מצב המתג אינו ידוע או אינו זמין, המתג נעול ומציג קו (**—**). שורת המצב מציגה את הפעילות הנוכחית. למשל, המתג של פריקת הבוקר יכול להציג **ON** גם בזמן ההמתנה לשעת ההתחלה.

כללי הבקרה, לוחות הזמנים והמגבלות נשארו ללא שינוי. לאחר העדכון דרך HACS, הפעילו מחדש את Home Assistant ורעננו את לוח הבקרה.
