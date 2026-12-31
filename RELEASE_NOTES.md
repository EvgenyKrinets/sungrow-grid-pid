## Sungrow Energy Manager 4.5.1

### Русский

- Управление по модели принимает точное максимальное показание лимита зарядки, даже если шаг от минимума не попадает в максимум. Округления нет.
- Команды и восстановление по-прежнему проверяются по шагу. Если исходный лимит нельзя восстановить, SEM пропускает изменение. Другие блокировки остаются в силе.
- Обновите обе интеграции через HACS, перезапустите Home Assistant один раз и обновите страницу. Сохранённые настройки не меняются.

### English

- Model Control accepts the exact reported charge limit maximum even when the step from the minimum misses it. No rounding is applied.
- Commands and restores must still follow the original grid. SEM skips an adjustment if it could not restore the initial limit. Other interlocks remain in effect.
- Update both integrations in HACS, restart Home Assistant once and reload the page. Existing settings are preserved.

### עברית

- בקרה לפי מודל מקבלת את הקריאה המרבית המדויקת של מגבלת הטעינה גם אם הצעדים מהמינימום אינם מגיעים אליה. הקריאה נשמרת ללא עיגול.
- פקודות ושחזור עדיין מחייבים התאמה לצעד. אם אי אפשר לשחזר את המגבלה המקורית, SEM מדלג על השינוי. יתר ההגנות נשמרות.
- עדכנו את שתי האינטגרציות ב־HACS, הפעילו מחדש את Home Assistant פעם אחת ורעננו את הדף. ההגדרות נשמרות.
