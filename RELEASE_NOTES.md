## Русский

**Solar Yield Forecast 1.27.0 и SEM 4.10.0** работают вместе. В Solar выберите **Оптимизация → Управление по модели**. В настройках оптимизатора проверьте **Целевой заряд к закату, %** и разрешённый экспорт. По умолчанию цель равна 90%. При обновлении сохраняется ваша настройка.

По умолчанию SEM меняет лимит плавно, до **200 Вт/мин**. Для инвертора с шагом 100 Вт это один шаг за 30 секунд. Solar пересчитывает цель экспорта примерно каждые пять минут и при изменении условий. В истории Home Assistant доступен датчик `sensor.sem_active_export_target`.

Для новой установки откройте **SEM → Настроить → Проверить датчики инвертора и BMS** и **Solar → Настроить → Быстрая настройка для SEM**. Проверьте счётчики, ёмкость и разрешённый экспорт. При обновлении сохраняются настройки пользователя. Обновите оба компонента через HACS, один раз перезапустите Home Assistant и обновите страницу.

Solar рассчитывает, сколько мощности можно отдавать в сеть, чтобы оставшейся солнечной энергии хватило для дома и достижения цели к концу выработки. При слабом прогнозе зарядка может начаться утром. Утренняя продажа из батареи возможна только при нехватке места для ожидаемого избытка и положительном экономическом эффекте.

На графике жёлтым показана фактическая выработка. В SEM под тумблером видна надпись **Авто**. Поле **Цель экспорта** показывает принятое значение в ваттах, включая 0 Вт. При отсутствии активной дневной цели отображается прочерк. После выключения модели возвращается ручная настройка.

При совместном управлении Solar и SEM используют доступные значения без проверки возраста отчёта датчика и без ожидания повторного опроса. Если зависший датчик продолжает показывать правдоподобное число, один лишь возраст этого числа больше не остановит автоматику. Состояния `unknown`, `unavailable`, восстановленные или противоречивые показания, неверные единицы и выход за пределы устройства по-прежнему блокируют соответствующее действие. Проверьте SOC, резерв, связь с инвертором, пределы BMS, расписание и срок действия прогноза. Защита импорта остаётся независимой.

## English

Use **Solar Yield Forecast 1.27.0 with SEM 4.10.0**. Enable **Model Control** in Solar → Optimization. Check the sunset SOC target and permitted export in the optimizer settings. Existing values are preserved. The default sunset target is 90%.

SEM normally changes the charge limit by up to **200 W/min** by default. On a 100 W device this means one step every 30 seconds. Solar recalculates the export target about every five minutes and when conditions change. Home Assistant records the accepted target in `sensor.sem_active_export_target`.

For a new installation, open **SEM → Configure → Review inverter and BMS sensors** and **Solar → Configure → Quick setup for SEM**. Check meters, capacity and permitted export. Upgrades preserve saved settings. Update both components via HACS, restart Home Assistant once and refresh the page.

Solar finds the highest export setpoint that still leaves enough forecast PV to serve the house and reach the requested SOC by the end of production. Low generation can require an early start. Morning battery sales require insufficient space for otherwise curtailed solar energy and a positive economic result.

Actual PV is yellow. SEM displays **Auto** below the switch and the accepted watts in the export field, including 0 W. A dash means there is no active daytime target. Switching off restores the manual setting.

Paired control uses available values without checking sensor age or waiting for another poll. A frozen sensor that still reports a plausible value will no longer stop automation on age alone. Missing, restored, inconsistent or invalid readings and incorrect units still block the affected action. Check SOC, backup reserve, inverter connection, device and BMS limits, schedule and forecast validity. Import control remains independent.

## עברית

השתמשו ב־**Solar Yield Forecast 1.27.0 וב־SEM 4.10.0** יחד. הפעילו את בקרת המודל במסך **מיטוב** ב־Solar. בהגדרות המיטוב בדקו את יעד הטעינה בשקיעה ואת מגבלת היצוא המותרת. ההגדרות הקיימות נשמרות. ברירת המחדל ליעד הטעינה היא 90%.

כברירת מחדל SEM משנה את מגבלת הטעינה בהדרגה בקצב של עד **200 ואט לדקה**. בממיר עם צעד של 100 ואט מתבצע צעד כל 30 שניות. Solar מחשב את יעד היצוא בערך כל חמש דקות ובשינוי התנאים. היעד שאושר נשמר בהיסטוריה של `sensor.sem_active_export_target`.

בהתקנה חדשה פתחו את **SEM ← הגדרה ← בדיקת חיישני הממיר וה־BMS** ואת **Solar ← הגדרה ← הגדרה מהירה עבור SEM**. בדקו את המונים, הקיבולת והיצוא המותר. הגדרות קיימות נשמרות בעדכון. עדכנו את שני הרכיבים דרך HACS, הפעילו מחדש את Home Assistant פעם אחת ורעננו את הדף.

Solar מחשב את יעד היצוא הגבוה ביותר שמשאיר מספיק אנרגיה לפי התחזית לצריכת הבית ולהגעה ליעד הטעינה בסוף הייצור. כשהתחזית נמוכה ייתכן שהטעינה תתחיל בבוקר. מכירה מהסוללה בבוקר אפשרית רק אם חסר מקום לעודפים הצפויים ויש תועלת כלכלית.

הייצור בפועל מוצג בצהוב. ב־SEM מוצג מצב אוטומטי מתחת למתג, ובשדה יעד היצוא מופיע הערך שהתקבל בוואט, כולל 0. מקף מציין שאין יעד יום פעיל. בכיבוי המודל חוזרת ההגדרה הידנית.

בבקרה משותפת משתמשים בערכים הזמינים ללא בדיקת גיל הדיווח וללא המתנה לדגימה נוספת. אם חיישן נתקע על ערך סביר, גיל הקריאה לבדו כבר לא יעצור את הבקרה. קריאות חסרות, משוחזרות, סותרות או שגויות ויחידות לא מתאימות עדיין חוסמות את הפעולה. בדקו את מצב הטעינה, העתודה, החיבור לממיר, מגבלות ה־BMS, לוח הזמנים ותוקף התחזית. בקרת היבוא נשארת עצמאית.
