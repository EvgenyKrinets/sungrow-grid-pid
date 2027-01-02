# Solar Yield Forecast · Sungrow Energy Manager

## Русский

### Текущий план

**Solar Yield Forecast 1.27.0 и SEM 4.10.1** работают вместе. В Solar выберите **Оптимизация → Управление по модели**. В настройках оптимизатора проверьте **Целевой заряд к закату, %** и разрешённый экспорт. По умолчанию цель равна 90%. При обновлении сохраняется ваша настройка.

По умолчанию SEM меняет лимит плавно, до **200 Вт/мин**. Для инвертора с шагом 100 Вт это один шаг за 30 секунд. Solar пересчитывает цель экспорта примерно каждые пять минут и при изменении условий. В истории Home Assistant доступен датчик `sensor.sem_active_export_target`.

### Установка и плавная зарядка

1. Установите оба компонента как интеграции через HACS. Встроенные датчики, переключатели и настройки создаются при загрузке интеграций. Отдельные шаблоны и помощники для новой логики не нужны. Данные инвертора, счётчика и BMS должны поступать в Home Assistant от оборудования.
2. В SEM проверьте датчик экспорта, число для лимита зарядки, SOC, резерв и сцены. Включите **Проверить датчики инвертора и BMS**, чтобы увидеть 18 источников. Пустое поле оставляет автопоиск. Для стандартных источников с известным идентификатором работает поиск по реестру, в том числе после переименования. Для других установок выберите показания того же инвертора и независимые регистры обратного чтения. У мощности сети со знаком положительное значение означает экспорт. Для нестандартного датчика экспорта подтвердите также отдельный источник мощности со знаком. Не выбирайте общий двунаправленный датчик вместо положительной мощности зарядки.
3. В Solar откройте **Быстрая настройка для SEM**. Проверьте предложенные накопительные счётчики импорта, экспорта, заряда и разряда в кВт·ч, ёмкость, доступную энергию, пределы мощности и цель к закату. Разрешённый экспорт вводит владелец. Ноль блокирует автоматический дневной экспорт и утреннюю продажу. SOC и резерв Solar получает от единственного SEM при пустых полях оптимизатора. Проверьте совпадение тарифов и расписания. При нехватке истории дождитесь полного профиля потребления.
4. Включите управление в Solar. Датчик цели показывает принятые ватты, включая 0. Без действующей цели значение неизвестно. В атрибутах доступны причина, решение SEM, выбранный датчик мощности зарядки и наличие показания. Ручная цель остаётся в `number.sem_export_target`. Защита импорта настраивается отдельно.

Скорость меняется в настройках SEM от 100 до 1000 Вт/мин. В автомате ручные шаг и задержка сохраняются для ручного режима. Допуск сужается максимум до 75 Вт. Шаг округляется по сетке устройства, крупный шаг занимает больше времени. После смены направления наблюдение начинается заново. Краткий пересчёт может удержать ранее подтверждённую команду до 30 секунд без продления срока. При расхождении показаний экспорта SEM приостанавливает шаги на срок до 5 секунд. Ручное отключение, потеря действующего разрешения и снижение предела BMS имеют приоритет. При старте с высоким ночным лимитом SEM может после пяти секунд наблюдения сразу убрать неиспользуемый запас до фактической мощности с округлением вверх. Без датчика зарядки работает обычное плавное регулирование по экспорту. Реальная мощность может меняться быстрее из-за облаков, нагрузки и защиты батареи.

Solar рассчитывает, сколько мощности можно отдавать в сеть, чтобы оставшейся солнечной энергии хватило для дома и достижения цели к концу выработки. При слабом прогнозе зарядка может начаться утром. Утренняя продажа из батареи возможна только при нехватке места для ожидаемого избытка и положительном экономическом эффекте.

Тумблеры экспорта, утренней разрядки и ночного тарифа показывают, кто управляет каждой функцией. **OFF** слева и **ON** справа означают ручное управление в SEM. **AUTO** по центру означает, что управляет Solar Forecast. Под названием функции видно последнее подтверждённое решение. Например, **Solar Forecast · OFF** означает, что автоматика оставила функцию выключенной. Если подтверждения нет, рядом с **AUTO** появляется «Пауза». При потере связи вместо положения появляется прочерк.

На графике жёлтым показана фактическая выработка. Поле **Цель экспорта** показывает принятое значение в ваттах, включая 0 Вт. При отсутствии активной дневной цели отображается прочерк. После выключения модели возвращается ручная настройка.

### Как проверить причину паузы

При совместном управлении Solar и SEM используют доступные значения без проверки возраста отчёта датчика и без ожидания повторного опроса. Если зависший датчик продолжает показывать правдоподобное число, один лишь возраст этого числа больше не остановит автоматику. Состояния `unknown`, `unavailable`, восстановленные или противоречивые показания, неверные единицы и выход за пределы устройства по-прежнему блокируют соответствующее действие. Проверьте SOC, резерв, связь с инвертором, пределы BMS, расписание и срок действия прогноза. Защита импорта остаётся независимой.

- `sensor.bms_max_charging_current`
- `sensor.bms_max_discharging_current`

В темноте без дневного предложения SEM может отдельно принять ночное решение, если прогноз и показания подтверждены. До начала скидки панель показывает «Вне часов скидки». Само ожидание солнца не разрешает экспорт или утреннюю продажу.

**ON** разрешает действия по проверенному плану. **OFF** возвращает ручные режимы. Нулевой разрешённый экспорт или отсутствие подтверждения точного восстановления лимита зарядки блокируют управление экспортом и утреннюю продажу по модели. Отдельное ночное решение не меняет лимит зарядки.

**Режимы и защита** При ON модель выбирает включение контроля экспорта и его временную цель. Штатная цель остаётся сохранённой. Для работы укажите проверенный предел в настройках оптимизатора и сверьте датчики, режимы сцен и расписание в SEM. Результат месячного сравнения сам по себе команд не даёт.

Ночное и утреннее решения действуют до 20 минут с момента расчёта независимо от дневной цели. Часы скидки определяются календарём поставщика. После полуночи применяется цена новых суток, дата начала окна сохраняется. Экономика сравнивает покупку с упущенной продажей, потерями и износом. Только ожидаемая обрезка снижает упущенную продажу. Фиксированные платежи из неё не вычитаются.

### Адаптивный расчёт

Откройте **Сегодня** для просмотра ближайшего солнечного дня. Нагрузка оценивается по полным часам за последние 28 дней. Требуются не менее семи пригодных дней и не менее трёх наблюдений на час. P75 показывает верхний квартиль по каждому часу. В дополнительный запас идёт только превышение над средним. При слабом прогнозе на завтра добавляется до 10% ёмкости. Расчёт учитывает точную границу скидки, дорогие утренние часы и дни без скидки.

На каждом пересчёте Solar проверяет пороги с шагом 100 Вт. Для каждого оставшегося интервала он вычитает нагрузку дома, моделирует заряд от мощности выше порога, потери, ограничения мощности и расход батареи при нехватке солнца. Например, при выработке 12 кВт, нагрузке 1 кВт и цели экспорта 8 кВт для заряда остаётся до 3 кВт. При выработке 6 кВт с той же нагрузкой можно отправить в сеть 5 кВт, на заряд ничего не останется.

Расчёт обновляется примерно каждые пять минут, на границах четверти часа и при изменении прогноза или отклонении SOC от траектории на 2 процентных пункта. Указанные на экране часы являются оценкой. При дефиците Solar устанавливает цель 0 Вт и отдаёт батарее доступную солнечную энергию после питания дома. Заряд от сети по этой команде не запускается. Если достигнут предел экспорта, оставшаяся энергия может поднять SOC выше цели. На результат влияют фактический расход, облачность, скорость регулирования SEM и ограничения BMS. Цель экспорта ограничена разрешённым значением, моделью, инвертором и 17 кВт. Дневное решение действует до 20 минут. Разница в доходе с ручной целью может быть отрицательной.

Для утренней продажи Solar учитывает 80% ожидаемого избытка сверх доступного экспорта после потерь и ограничения зарядки. Из этого объёма вычитается свободная ёмкость до 100% и место, которое освободит расход дома. Если всё поместится, продажи нет в любое время года. Перед запуском SEM дополнительно проверяет резерв, минимальный SOC инвертора, мощность, происхождение энергии и возможность возврата в самопотребление.

В **Оптимизации** раскройте месячные сценарии и нажмите **Сравнить** в адаптивном расчёте. Лимит в этой форме действует только для сравнения. Все варианты начинают с одинакового SOC. Стоимость изменения запаса равна изменению энергии DC, умноженному на КПД разряда и более низкую цену покупки за вычетом износа с нижней границей ноль. Это приводит к общей оценке остатка до резерва и оставляет видимым фактический расчётный SOC. Итог включает стоимость энергии дома, покупку, продажу с Urban, плату за недобор, износ и расходы. Компонент Urban уже входит в продажу. Для сравнения по месяцам план пересматривается каждый день до конца выбранного месяца. Цена на ночь и утренняя продажа в отдельных строках являются вариантами расчёта.

Установите обе версии вместе. Перезапустите Home Assistant один раз и обновите страницу. Настройки опроса, пределы мощности, резерв, тарифы и ручные режимы сохраняются. Защита импорта работает независимо.

**Сегодня** в Solar показывает состояние станции для администратора. В SEM блок **Управление по модели** расположен под текущими показаниями. Цель экспорта, допуск, задержка и шаг находятся вместе ниже.

- При ON статус дневной цели и подтверждение ночного режима видны отдельно.
- При активном плане SEM подтверждает конкретную версию расчёта. Срок действия и оценка выгоды относятся к этому плану. При ручном изменении, отключении, несовместимых версиях или истечении срока сверенный план исчезает. Старый SEM может сообщать только свою цель без сверки расчёта.
- Базовая цель, действующая цель и измеренный экспорт могут различаться. Совпадение значения лимита зарядки в HA с командой не гарантирует запись в инвертор. Заряд и резерв берутся из разных сущностей. Аппаратный минимум SOC не заменяет резерв.
- Для лимита зарядки от 10 до 25 000 Вт с шагом 100 Вт SEM принимает показание 25 000 Вт без округления. Промежуточные значения должны соответствовать шагу от минимума. Если исходный лимит нельзя восстановить по этой сетке, при включённом управлении по модели SEM удерживает его и пропускает запись.
- Эквивалент IEC в 15 кВт указан только при совпадении всех 12 значений стандартной таблицы. Он не подтверждает договорный предел. Модельный лимит задаёт расчёт. Отдельно показывается согласованное показание включённого ограничения инвертора при стандартной привязке. Прочерк означает отсутствие подтверждённых данных.
- В **Оптимизации** месячный сценарий действует только на модель. Выгода учитывает экономию на покупке, продажу с Urban, системный платёж за недобор, расходы, износ и изменение запаса. Расчётная выплата за экспорт равна продаже за вычетом системного платежа. Сверяйте итог со счётом. В сводке объединены совпадающие результаты, все 14 вариантов сохранены в рейтинге.

## English

### Current plan

Use **Solar Yield Forecast 1.27.0 with SEM 4.10.1**. Enable **Model Control** in Solar → Optimization. Check the sunset SOC target and permitted export in the optimizer settings. Existing values are preserved. The default sunset target is 90%.

SEM normally changes the charge limit by up to **200 W/min** by default. On a 100 W device this means one step every 30 seconds. Solar recalculates the export target about every five minutes and when conditions change. Home Assistant records the accepted target in `sensor.sem_active_export_target`.

### Installation and smooth charging

1. Install both integrations through HACS. The integrations create their own sensors, switches and settings when loaded. The new logic requires no extra templates or helpers. Hardware readings must already be available from the inverter, meter and BMS in Home Assistant.
2. In SEM review export power, the charge limit number, SOC, reserve and scenes. Select **Review inverter and BMS sensors** for 18 input selectors. Blank means automatic detection. Known Sungrow registry IDs survive renaming. For other setups choose readings from the same inverter and independent register readbacks. Signed meter watts must be positive for export. Confirm the separate signed source when selecting a custom export sensor. Use a positive charging-only measurement for actual charge power.
3. Use **Quick setup for SEM** in Solar. Review suggested cumulative kWh import, export, battery charge and discharge counters, capacity, usable energy, power limits and sunset SOC. The owner enters permitted export. Zero prevents daytime model export control and morning sales. With the optimizer source fields blank, Solar uses SOC and reserve from a single SEM. Check tariff and schedule agreement. A complete consumption profile requires enough meter history.
4. Enable Model Control in Solar. The new target sensor shows accepted watts including zero. Its value is unknown without an active target. Attributes include the reason, policy, charging power source and feedback availability. The saved target stays in `number.sem_export_target`. Import protection remains independent.

Adjust the rate in SEM from 100 to 1000 W/min. Manual step and delay settings stay saved for manual mode. Automatic tolerance is at most 75 W. A coarser device step takes longer. Direction changes restart observation. A pending calculation can freeze an acknowledged command for up to 30 seconds within its original lifetime. An export readback mismatch pauses steps for up to five seconds. Manual OFF, loss of authorization and tighter BMS limits take priority. On takeover SEM can trim unused overnight allowance to measured charging rounded up after five seconds of observation. Without this optional meter, the gradual export feedback loop still works. Actual power can change faster with clouds, household demand or battery protection.

Solar finds the highest export setpoint that still leaves enough forecast PV to serve the house and reach the requested SOC by the end of production. Low generation can require an early start. Morning battery sales require insufficient space for otherwise curtailed solar energy and a positive economic result.

The export, morning discharge and night tariff switches show who controls each function. **OFF** on the left and **ON** on the right indicate manual control in SEM. **AUTO** in the middle means Solar Forecast is in control. The line below each heading shows the confirmed decision. For example, **Solar Forecast · OFF** means the model has left that function off. Without a confirmed decision, **AUTO** stays visible and the note says “Paused”. A dash replaces the switch position if the connection is lost.

Actual PV is yellow. SEM shows the accepted target in watts, including 0 W. A dash means there is no active daytime target. Switching off restores the manual setting.

### How to check a pause

Paired control uses available values without checking sensor age or waiting for another poll. A frozen sensor that still reports a plausible value will no longer stop automation on age alone. Missing, restored, inconsistent or invalid readings and incorrect units still block the affected action. Check SOC, backup reserve, inverter connection, device and BMS limits, schedule and forecast validity. Import control remains independent.

- `sensor.bms_max_charging_current`
- `sensor.bms_max_discharging_current`

In darkness with no daytime offer, SEM can accept a separate night decision when forecast and readings are verified. Before the discount starts, the panel says “Outside discount hours”. Waiting for sunlight alone never authorizes export or a morning sale.

**ON** permits verified automatic decisions. **OFF** restores manual preferences. Zero permitted export or an unverified exact charge-limit restore blocks model export control and morning sales. A separate night decision leaves the charge limit unchanged.

**Operation and safeguards** With ON, Solar selects whether export control runs and its temporary target. The saved target remains intact. Check the permitted limit in optimizer settings, meter bindings, scene actions and supplier schedule in SEM. The monthly comparison never issues commands.

Night and morning decisions last up to 20 minutes from calculation, independently of the daytime offer. The supplier calendar determines eligibility. Midnight changes the civil price and retains the start date of the discount window. Grid cost is compared with foregone export, losses and wear. Only expected clipping reduces foregone export. Fixed fees are excluded from this marginal calculation.

### Rolling forecast

Open **Today** for the next solar day. Demand uses complete meter hours from the previous 28 days, with at least seven qualifying days and three observations per hour. The buffer adds the positive difference between each hour's 75th percentile and its mean. A weak outlook for tomorrow can add up to 10% of battery capacity. The model accounts for the exact discount boundary, full-price mornings and days without discounts.

Solar searches in 100 W steps. Each remaining interval accounts for household load, PV above the threshold, charge limits, losses and any battery use during deficits. At 12 kW PV, 1 kW household load and 8 kW export target, up to 3 kW can charge the battery. At 6 kW PV with the same load, all 5 kW of surplus can go to the grid.

Solar recalculates about every five minutes, at quarter-hour boundaries, when forecasts change or SOC drifts two percentage points from its projected path. Shown times are estimates. A 0 W target gives available solar energy to the battery after household use. It never commands grid charging. Otherwise curtailed PV can charge above the goal. Weather, actual consumption, device limits, SEM ramp rate affect the outcome. Export is bounded by the approved, model and inverter limits and 17 kW. The daytime decision lasts at most 20 minutes. The estimated difference versus manual control can be negative.

For a morning sale Solar counts 80% of otherwise curtailed PV after losses and charge limits. It subtracts available space up to 100% and space freed by household use. If the remainder fits there is no sale, regardless of season. SEM also checks the reserve, hardware SOC floor, power, PV origin and return to self-consumption.

In **Optimization** open monthly scenarios and choose **Compare** under adaptive comparison. The limit here applies only to this simulation. Strategies share an opening SOC. Multiply the change in DC energy by discharge efficiency and the lower purchase tariff net of wear, floored at zero. This yields a common valuation down to reserve while showing the modeled closing SOC. Net includes avoided home purchases, imports, sales including Urban, shortfall fees, wear and expenses. Count Urban only once. Monthly replay replans daily up to the end of the selected month. Economic night selection and morning sales are scenarios only.
Install both versions together. Restart Home Assistant once and reload the page. Polling intervals, power limits, reserve, tariffs and manual settings stay unchanged. Import Control remains independent.
Daytime export requires a confirmed limit in **Settings → Optimizer**, valid telemetry, a full meter-derived load profile, matching schedules and a compatible SEM. Zero blocks model export and morning sales. IEC schedule values cannot establish permission. A power target gives no physical guarantee. The daytime threshold follows the sunset SOC goal. Night decisions and monthly economic comparisons are separate. Actual savings may differ. SEM leaves a prior charge limit untouched if exact restoration is unverified.

Solar's **Today** view is available to administrators. SEM places **Model Control** below the meter readings and keeps the export target, dead band, delay and step together.
- With ON, daytime status and the confirmed night decision are separate.
- **ON** authorizes control. **Paused** includes a reason. With compatible peers the last weather check must be less than one hour old. A paired surplus offer lasts at most 20 minutes. Legacy peers retain the 30-minute weather cutoff. Its timestamp alone cannot explain the source failure. New morning sales require a verified morning plan and remain blocked during pauses.
- The accepted plan, expiry and modeled benefit refer to the same calculation revision. A manual override, shutdown, incompatible peer or expired offer clears the verified plan. Legacy SEM can still report its own target without verifying the calculation.
- The base target, effective target and measured export are distinct. Matching the HA charge limit to a command cannot establish hardware acknowledgement. SOC and backup reserve use separate entities. Hardware minimum SOC is separate.
- For a 10–25,000 W charge limit with a 100 W step, SEM reads exactly 25,000 W without rounding. Intermediate readings must follow the grid starting at the minimum. With Model Control enabled, SEM skips the adjustment if it cannot restore the original limit on that grid.
- A 15 kW IEC equivalent requires all twelve standard schedule entries to match. The connection rating requires independent evidence. The simulation cap and matching readback for an enabled, conventionally mapped inverter limit are separate. A dash means unavailable.
- **Optimization** simulates one month. Modeled benefit includes avoided imports, sales with Urban, shortfall charge, expenses, wear and stored energy changes. Estimated export payout is sales less the shortfall charge. Check the bill for settlement. Matching results are grouped with all 14 rows retained in the full ranking.

## עברית

### התוכנית הנוכחית

השתמשו ב־**Solar Yield Forecast 1.27.0 וב־SEM 4.10.1** יחד. הפעילו את בקרת המודל במסך **מיטוב** ב־Solar. בהגדרות המיטוב בדקו את יעד הטעינה בשקיעה ואת מגבלת היצוא המותרת. ההגדרות הקיימות נשמרות. ברירת המחדל ליעד הטעינה היא 90%.

כברירת מחדל SEM משנה את מגבלת הטעינה בהדרגה בקצב של עד **200 ואט לדקה**. בממיר עם צעד של 100 ואט מתבצע צעד כל 30 שניות. Solar מחשב את יעד היצוא בערך כל חמש דקות ובשינוי התנאים. היעד שאושר נשמר בהיסטוריה של `sensor.sem_active_export_target`.

### התקנה וטעינה הדרגתית

1. התקינו את שני הרכיבים כאינטגרציות דרך HACS. החיישנים, המתגים וההגדרות הפנימיים נוצרים בעת הטעינה. אין צורך בתבניות או בעזרים נוספים לבקרה החדשה. קריאות הממיר, המונה ומערכת ניהול הסוללה צריכות להגיע מהציוד אל Home Assistant.
2. בדקו ב־SEM את הספק היצוא, מגבלת הטעינה, אחוז הטעינה, העתודה והתרחישים. הפעילו את **בדיקת חיישני הממיר וה־BMS** כדי לראות 18 מקורות. שדה ריק מפעיל זיהוי אוטומטי. מקורות מוכרים מזוהים לפי המזהה ברישום גם לאחר שינוי שם. במערכת אחרת בחרו קריאות מאותו ממיר וקריאות חוזרות מרגיסטרים עצמאיים. במונה עם סימן ערך חיובי מייצג יצוא. לחיישן יצוא מותאם אישית אשרו גם מקור נפרד עם סימן. להספק טעינה בפועל בחרו מדידה חיובית של טעינה בלבד.
3. פתחו ב־Solar את **הגדרה מהירה עבור SEM**. בדקו את מוני היבוא, היצוא, הטעינה והפריקה המצטברים בקוט״ש, הקיבולת, האנרגיה הזמינה, מגבלות ההספק ויעד הטעינה בשקיעה. הבעלים מזינים את מגבלת היצוא המותרת. ערך אפס חוסם בקרת יצוא יומית ומכירת בוקר לפי המודל. כשהשדות במיטוב ריקים, Solar מקבל את מצב הטעינה והעתודה מ־SEM יחיד. בדקו התאמה בין התעריפים ולוחות הזמנים. פרופיל צריכה מלא דורש היסטוריית מונים מספקת.
4. הפעילו את בקרת המודל ב־Solar. חיישן היעד מציג את היעד שאושר בוואט, כולל אפס. בהיעדר יעד פעיל הערך אינו ידוע. במאפיינים מופיעים הסיבה, החלטת הבקר, מקור הספק הטעינה וזמינות המדידה. היעד הידני נשמר ב־`number.sem_export_target`. הגנת היבוא עצמאית.

ניתן לבחור קצב בין 100 ל־1000 ואט לדקה בהגדרות SEM. הצעד וההשהיה הידניים נשמרים למצב ידני. הסטייה האוטומטית מוגבלת ל־75 ואט. צעד גדול יותר של הממיר מחייב זמן ארוך יותר. שינוי כיוון מתחיל את ההמתנה מחדש. בעת חישוב מחדש ניתן לשמור פקודה מאושרת עד 30 שניות ללא הארכת התוקף. אי־התאמה בקריאות היצוא משהה צעדים עד חמש שניות. כיבוי ידני, אובדן הרשאה והפחתת מגבלת BMS קודמים לקצב. בתחילת הבקרה ניתן לצמצם מגבלת לילה לא מנוצלת להספק הטעינה שנמדד במשך חמש שניות בעיגול כלפי מעלה. ללא מדידת טעינה אופציונלית הבקרה ההדרגתית לפי היצוא ממשיכה. ההספק בפועל עשוי להשתנות מהר יותר בגלל עננות, צריכה והגנות הסוללה.

Solar מחשב את יעד היצוא הגבוה ביותר שמשאיר מספיק אנרגיה לפי התחזית לצריכת הבית ולהגעה ליעד הטעינה בסוף הייצור. כשהתחזית נמוכה ייתכן שהטעינה תתחיל בבוקר. מכירה מהסוללה בבוקר אפשרית רק אם חסר מקום לעודפים הצפויים ויש תועלת כלכלית.

מתגי היצוא, פריקת הבוקר ותעריף הלילה מציגים מי שולט בכל פעולה. **OFF** משמאל ו־**ON** מימין מציינים שליטה ידנית ב־SEM. במצב **AUTO** שבמרכז, Solar Forecast מנהל את הפעולה. מתחת לכותרת מופיעה ההחלטה המאושרת. לדוגמה, **Solar Forecast · OFF** פירושו שהמודל השאיר את הפעולה כבויה. כשאין החלטה מאושרת, המתג נשאר במצב **AUTO** ומופיע הכיתוב ״בהשהיה״. בעת ניתוק מופיע מקף במקום מצב המתג.

הייצור בפועל מוצג בצהוב. בשדה יעד היצוא ב־SEM מופיע הערך שהתקבל בוואט, כולל 0. מקף מציין שאין יעד יום פעיל. בכיבוי המודל חוזרת ההגדרה הידנית.

### בדיקת סיבת ההשהיה

בבקרה משותפת משתמשים בערכים הזמינים ללא בדיקת גיל הדיווח וללא המתנה לדגימה נוספת. אם חיישן נתקע על ערך סביר, גיל הקריאה לבדו כבר לא יעצור את הבקרה. קריאות חסרות, משוחזרות, סותרות או שגויות ויחידות לא מתאימות עדיין חוסמות את הפעולה. בדקו את מצב הטעינה, העתודה, החיבור לממיר, מגבלות ה־BMS, לוח הזמנים ותוקף התחזית. בקרת היבוא נשארת עצמאית.

- `sensor.bms_max_charging_current`
- `sensor.bms_max_discharging_current`

בשעות החשכה, כשאין הצעת יצוא ליום, SEM יכול לאשר החלטת לילה נפרדת לאחר אימות התחזית והקריאות. לפני תחילת ההנחה מוצג ״מחוץ לשעות ההנחה״. המתנה לשמש כשלעצמה אינה מתירה יצוא או מכירת בוקר.

מצב **ON** מאפשר פעולות לפי תוכנית מאומתת. **OFF** מחזיר את המצבים הידניים. מגבלת יצוא מאושרת של אפס או היעדר אימות לשחזור מדויק של מגבלת הטעינה חוסמים בקרת יצוא ומכירות בוקר לפי המודל. החלטת לילה נפרדת משאירה את מגבלת הטעינה ללא שינוי.

**פעולה והגנות** במצב ON המודל בוחר אם להפעיל בקרת יצוא ומה היעד הזמני. היעד הידני נשמר. יש לבדוק את המגבלה המאושרת בהגדרות המיטוב, שיוך המונים, פעולות הסצנות ולוח ההנחה של הספק ב־SEM. השוואה חודשית אינה מפעילה פקודות.

החלטות הלילה והבוקר תקפות עד 20 דקות ממועד החישוב בנפרד מהצעת היום. בחצות המחיר מתעדכן לפי התאריך, ותאריך הפתיחה של חלון ההנחה נשמר. עלות הקנייה מושווית להכנסה מיצוא שעליה מוותרים, להפסדים ולבלאי. רק קיטום צפוי מפחית עלות זו. תשלומים קבועים אינם מופחתים ממנה.

### תחזית דינמית

במסך **היום** מוצג יום השמש הבא. החישוב מבוסס על שעות מדידה מלאות מתוך 28 הימים הקודמים. נדרשים שבעה ימים תקינים לפחות ושלוש מדידות לכל שעה. מרווח הצריכה בכל שעה הוא ההפרש החיובי בין האחוזון ה־75 לממוצע. תחזית חלשה למחר יכולה להוסיף עד 10% מהקיבולת. החישוב כולל את הדקה המדויקת של תחילת ההנחה, שעות בוקר יקרות וימים ללא הנחה.

Solar בודק יעדים בצעדים של 100 ואט. בכל פרק זמן שנותר הוא מחשב את צריכת הבית, העודף מעל הסף, מגבלות הטעינה, ההפסדים והפריקה כשהייצור נמוך. לדוגמה, בייצור של 12 קילוואט, צריכת בית של 1 קילוואט ויעד יצוא של 8 קילוואט, נשארים עד 3 קילוואט לטעינה. בייצור של 6 קילוואט אפשר לייצא את כל 5 הקילוואט שנותרו.

החישוב מתעדכן בערך כל חמש דקות, בגבולות רבע השעה, בשינוי התחזית או בסטייה של שתי נקודות אחוז מרמת הטעינה הצפויה. השעות המוצגות הן הערכה. כשחסרה אנרגיה, יעד של 0 ואט נותן עדיפות לטעינה מהשמש אחרי צריכת הבית. הפקודה אינה מפעילה טעינה מהרשת. עודפים שמעבר למגבלת היצוא יכולים להעלות את הטעינה מעל היעד. התוצאה תלויה במזג האוויר, בצריכה, בגבולות הציוד ובקצב השינוי של SEM. יעד היצוא כפוף למגבלות האישור, המודל והממיר ועד 17 קילוואט. החלטת יום תקפה עד 20 דקות. ההפרש הכלכלי ביחס לבקרה ידנית עשוי להיות שלילי.

לחישוב פריקת הבוקר Solar מביא בחשבון 80% מהעודפים שלא ניתן לייצא אחרי הפסדים ומגבלות טעינה. הוא מפחית את המקום הפנוי עד 100% ואת המקום שיתפנה מצריכת הבית. אם יש מספיק מקום אין מכירה, בכל עונה. SEM בודק גם את העתודה, סף הטעינה בממיר, ההספק, מקור האנרגיה והיכולת לחזור לצריכה עצמית.

התקינו את שתי הגרסאות יחד. הפעילו מחדש את Home Assistant פעם אחת ורעננו את הדף. מרווחי הדגימה, מגבלות ההספק, העתודה, התעריפים וההגדרות הידניות נשמרים. בקרת היבוא נשארת עצמאית.

ליצוא לפי המודל נדרשים גבול מאושר בהגדרות המיטוב, מדידות תקינות, פרופיל צריכה שעתי מלא מהמונים, לוח זמנים תואם וגרסת SEM מתאימה. ערך אפס חוסם יצוא ומכירת בוקר לפי המודל. מכסת היצוא אינה אישור להספק החיבור. יעד הספק אינו מבטיח מגבלה פיזית. יעד היום נקבע לפי יעד הטעינה בשקיעה. החלטת הלילה וההשוואה הכלכלית החודשית נפרדות. החיסכון בפועל עשוי להשתנות. אם אין ודאות שניתן לשחזר במדויק את מגבלת הטעינה, SEM משאיר אותה ללא שינוי.

- במצב ON מצב יעד היום והחלטת הלילה מוצגים בנפרד.

- **ON** מאפשר בקרה. במצב **השהיה** מוצגת הסיבה. בשתי גרסאות תואמות נדרשת בדיקת מזג אוויר לפני פחות משעה. הצעה לבקרה לפי עודפים תקפה עד 20 דקות. בגרסה ישנה נשמר סף של 30 דקות גם למזג האוויר. חותמת הזמן לבדה אינה מסבירה את תקלת המקור. מכירת בוקר חדשה מחייבת תוכנית מאומתת וחסומה בזמן השהיה.
- אישור התוכנית ב־SEM, זמן התפוגה והתועלת המשוערת מתייחסים לאותה גרסת חישוב. שינוי ידני, כיבוי, גרסאות לא תואמות או פקיעת התוקף מסתירים את התוכנית המאומתת. גרסה קודמת של SEM עשויה להציג יעד ללא אימות התוכנית.
- יעד הבסיס, היעד הפעיל והיצוא הנמדד עשויים להיות שונים. התאמה בין מגבלת הטעינה ב־HA לפקודה אינה אישור כתיבה לממיר. מצב הטעינה ורזרבת הגיבוי נקראים מישויות שונות. סף הטעינה המזערי של הממיר נפרד מהרזרבה.
- במגבלת טעינה של 10 עד 25,000 ואט בצעדים של 100 ואט, SEM מקבל קריאה של 25,000 ואט ללא עיגול. ערכי ביניים חייבים להתאים לצעדים החל מערך המינימום. כשהבקרה לפי מודל מופעלת, SEM מדלג על השינוי אם אי אפשר לשחזר את המגבלה המקורית בצעדים אלה.
- הספק מקביל של 15 קילוואט מוצג בהתאמה לכל 12 הערכים בטבלת IEC הרגילה. הספק החיבור המותר דורש אימות נפרד. מגבלת המודל מוצגת בנפרד מקריאת מגבלת הממיר הפעילה כאשר השיוך רגיל והערכים תואמים. מקף מציין נתון חסר.
- **מיטוב** מדמה חודש שלם. התועלת כוללת חיסכון ברכישה, מכירה עם תוספת Urban, חיוב מערכתי על חוסר, הוצאות, בלאי ושינוי במלאי האנרגיה. התשלום המשוער ליצוא הוא המכירות בניכוי החיוב המערכתי. יש לבדוק את התשלום בפועל בחשבון. תוצאות זהות מקובצות וכל 14 האפשרויות נשמרות בדירוג.

## Development and handoff

The interface tests run on mock HA states without a connection to the plant. Keep credentials and installation data outside source control. Cloud access to the repositories does not grant access to Home Assistant.

With Python, Node.js, Playwright and its Chromium and WebKit binaries available, run these commands in the corresponding checkout. Set `PREVIEW_DIR` to an existing directory to save screenshots of synthetic data.

```sh
# Solar Yield Forecast
python -m pytest -q tests
node --test tests/test_card.cjs
node tests/browser.cjs
node --test tests/browser-webkit.cjs
node tests/browser-today.cjs
node tests/browser-payback.cjs
node tests/browser-adaptive.cjs
python tests/compare_sem.py ../sungrow-grid-pid
python tests/compare_surplus_sem.py ../sungrow-grid-pid

# Sungrow Energy Manager
python -m unittest discover -s tests
node tests/test_frontend_picker.cjs
node tests/test_frontend_switches.cjs
```

## Open-Meteo · RU

При часовом запросе Solar и SEM могут удерживать только уже принятый план до окончания его срока и максимум 30 секунд после границы часа. Новых команд в это время нет. Ошибка проверки или потеря телеметрии прекращает удержание. При включённом управлении по модели SEM читает точный максимум зарядки. Если лимит лежит вне сетки шага и его точное восстановление не подтверждено, SEM оставляет лимит без изменений, приостанавливает изменение цели экспорта и сохраняет штатную цель в настройках.

Счётчики и локальный пересчёт каждые пять минут не сдвигают часовую проверку. В 20:00 по местному времени Solar запрашивает данные для вечернего снимка. После сбоев повторяет через 5, 10, 20, 40 и далее 60 минут с учётом более долгого Retry-After. Время успешной проверки, получения полного ответа, изменения содержимого и локального пересчёта доступны отдельно в диагностике. При наличии валидаторов HTTP проверка может вернуть 304. Иначе Solar сверяет весь ответ. Полная сверка обязательна при смене даты и после шести часов.

При сбое основного запроса до истечения трёх часов с успешной проверки доступен осторожный режим. Требуются непрерывный профиль до конца дня, достоверные показания экспорта, SOC, резерва и лимита заряда. Действует только базовая цель SEM без новых прогнозных продаж и принудительных разрядов. По истечении срока или при пробелах прогнозное управление приостанавливается. Штатные защиты, тариф и настройки сохраняются. При перезапуске нужен новый ответ.

## Open-Meteo · EN

During an hourly request, Solar and SEM may retain an already accepted plan until its original expiry, for at most 30 seconds past the hour. No new control commands are issued during this hold. Failed checks or missing telemetry end the hold. With Model Control on, SEM reads an exact charge maximum. If the limit falls outside the step grid and exact restoration is unverified, SEM leaves the limit unchanged, pauses model export adjustments and preserves the configured base target.

Meter events and the five-minute local calculation leave hourly checks intact. Solar schedules an evening check at 20:00 local time. Failures back off for 5, 10, 20, 40, then 60 minutes or longer if Retry-After requires it. Diagnostics distinguish successful validation, full retrieval, changed content and local calculation. HTTP validators enable 304 responses. Otherwise Solar compares the full response, also required on date rollover and after six hours.

A failed primary check allows conservative operation for less than three hours since the last success. This requires coverage through today and valid export, SOC, reserve and charge-limit readings. Only the SEM baseline applies, with no new forecast sales or forced discharges. Gaps or expiry suspend forecast control. Normal guards, tariff and settings remain in force. Restart requires a new response.

## Open-Meteo · HE

בבדיקה השעתית ניתן לשמור רק תוכנית שכבר אושרה, עד תום התוקף המקורי ולכל היותר 30 שניות מעבר לשעה. בזמן ההמתנה אין פקודות חדשות. כשל בבדיקה או אובדן נתונים מפסיקים את ההמתנה. בבקרה לפי מודל SEM קורא את ערך הטעינה המרבי המדויק. אם הערך חורג ממדרגות הכוונון ואין אישור לשחזור מדויק, SEM שומר את המגבלה ללא שינוי, משהה את בקרת היצוא לפי המודל ושומר את יעד הבסיס בהגדרות.

עדכוני המונים והחישוב המקומי כל חמש דקות אינם דוחים את הבדיקה השעתית. הבדיקה בערב מתוזמנת לשעה 20:00 המקומית. אחרי כשל מנסים שוב אחרי 5, 10, 20, 40 ואז 60 דקות, או מאוחר יותר לפי Retry-After. האבחון מפריד בין בדיקה מוצלחת, קבלת נתונים מלאים, שינוי בתוכן וחישוב מקומי. אם השרת מאפשר אימות HTTP תיתכן תשובת 304. אחרת מתבצעת השוואה מלאה, וכן בחילוף התאריך ואחרי שש שעות.

בכשל של השירות הראשי מתאפשר מצב שמרני עד פחות משלוש שעות מהבדיקה המוצלחת האחרונה. נדרשים כיסוי עד סוף היום ונתונים עדכניים של ייצוא, טעינה, רזרבה ומגבלת טעינה. חל רק יעד הבסיס של SEM ללא מכירות חדשות לפי תחזית או פריקות כפויות. בחוסר נתונים או בתום הזמן בקרת התחזית מושהית. ההגנות, התעריף וההגדרות נשמרים. לאחר הפעלה מחדש נדרשת תשובה חדשה.
