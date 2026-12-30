## Sungrow Energy Manager 4.4.0

### Русский

**Управление по модели** по умолчанию выключено. При сером **OFF** SEM работает по вашим настройкам, как и раньше. Зелёный **ON** разрешает использовать дневной план из [Solar Yield Forecast 1.21.0](https://github.com/EvgenyKrinets/solar-yield-forecast). Строка под тумблером показывает действующую цель, ожидание или причину паузы.

Модель сравнивает варианты экспорта по прогнозу солнечной выработки, потреблению дома, тарифам, заряду и резерву батареи. SEM временно меняет цель для своего регулятора лимита зарядки. Штатная цель сохраняется. Модель не запускает заряд от сети, принудительную разрядку или продажу из батареи. Импорт и ночной тариф работают по прежним настройкам.

**При ON новые утренние разрядки заблокированы даже на паузе.** Уже начатая разрядка завершается по правилам SEM. Без действующего плана остаётся штатная цель. При OFF снова действует обычное расписание. Ручная смена цели выключает модель.

1. Для автоматического режима обновите через HACS обе интеграции до SEM 4.4.0 и Solar Yield Forecast 1.21.0 в одном Home Assistant. Перезапустите Home Assistant и обновите страницу панели. Оставьте по одной записи каждой интеграции.
2. Проверьте датчики заряда и резерва в обеих интеграциях, расписание тарифа и часовой пояс. Запомните штатную цель экспорта.
3. Днём при работающем «Контроле экспорта» включите модель от имени администратора и подтвердите блокировку новых утренних разрядок. Сверьте статус и рабочую цель. Откройте «Как работает план», чтобы увидеть расчётную разницу в ₪ за период до трёх дней. Фактическая экономия может отличаться.
4. Переключите модель в OFF. Дождитесь завершения восстановления, проверьте штатную цель и утреннее расписание.

### English

**Model Control** defaults to gray **OFF**, leaving SEM on your existing settings. Green **ON** allows a daily plan from [Solar Yield Forecast 1.21.0](https://github.com/EvgenyKrinets/solar-yield-forecast). The line below the switch shows the active target, waiting state or reason for a pause.

The model compares export choices using expected solar production, home use, tariffs, battery charge and reserve. SEM applies a temporary target through its existing charge limit controller. The saved target stays intact. The model requests no grid charging, forced discharge or battery sales. Import and Night Tariff keep their own settings.

**ON blocks new scheduled morning discharges even while paused.** A discharge already running follows the usual SEM stop rules. Without a valid plan the base target applies. OFF restores normal scheduling. Editing the base target turns Model Control off.

1. For automatic control, update both integrations through HACS to SEM 4.4.0 and Solar Yield Forecast 1.21.0 on the same Home Assistant instance. Restart Home Assistant and refresh the dashboard. Use one entry per integration.
2. Check that both integrations use the same charge and reserve sensors, tariff schedule and time zone. Note the base export target.
3. During daylight with Grid Target running, enable Model Control as an administrator and confirm the suspension of new morning discharges. Check the status and working target. Open **How the plan works** for the estimated difference in ₪ over up to three days. Actual savings may differ.
4. Turn Model Control OFF. Allow restoration to finish, then verify the base target and morning schedule.

### עברית

**בקרה לפי מודל** כבויה כברירת מחדל. במצב **OFF** אפור, SEM ממשיך לעבוד לפי ההגדרות הקיימות. מצב **ON** ירוק מאפשר שימוש בתוכנית יומית של [Solar Yield Forecast 1.21.0](https://github.com/EvgenyKrinets/solar-yield-forecast). השורה מתחת למתג מציגה את היעד הפעיל, המתנה או סיבת ההשהיה.

המודל משווה יעדי ייצוא לפי תחזית הייצור הסולארי, צריכת הבית, התעריפים, מצב הטעינה והרזרבה. SEM מיישם יעד זמני באמצעות בקר מגבלת הטעינה הקיים. היעד הרגיל נשמר. המודל אינו מפעיל טעינה מהרשת, פריקה מאולצת או מכירה מהסוללה. הגדרות היבוא ותעריף הלילה נשמרות.

**מצב ON חוסם הפעלה חדשה של פריקת בוקר גם בהשהיה.** פריקה שכבר החלה תסתיים לפי הכללים הרגילים של SEM. ללא תוכנית תקפה חל היעד הרגיל. מצב OFF מחזיר את לוח הזמנים הרגיל. עריכת היעד הרגיל מכבה את הבקרה לפי המודל.

1. לבקרה אוטומטית עדכנו דרך HACS את SEM לגרסה 4.4.0 ואת Solar Yield Forecast לגרסה 1.21.0 באותה מערכת Home Assistant. הפעילו מחדש את Home Assistant ורעננו את לוח הבקרה. דרושה רשומה אחת לכל אינטגרציה.
2. ודאו שבשתי האינטגרציות נבחרו אותם חיישני טעינה ורזרבה, אותו לוח תעריפים ואותו אזור זמן. רשמו את יעד הייצוא הרגיל.
3. בשעות האור, כאשר בקרת הייצוא פעילה, הפעילו את הבקרה לפי המודל כמנהלי מערכת ואשרו את חסימתן של פריקות בוקר חדשות. בדקו את המצב ואת היעד הפעיל. פתחו את ״איך התוכנית פועלת״ להצגת ההפרש המשוער בשקלים לתקופה של עד שלושה ימים. החיסכון בפועל עשוי להשתנות.
4. העבירו את מתג המודל למצב OFF. המתינו לסיום השחזור ובדקו את היעד הרגיל ואת לוח הזמנים של פריקת הבוקר.
