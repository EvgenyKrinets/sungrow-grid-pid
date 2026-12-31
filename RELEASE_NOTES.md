## Русский

SEM проверяет разрешённый предел и показания инвертора перед приёмом адаптивной цели Solar. Смена таких целей ограничена интервалом 15 минут. При проблемах с данными сохраняются штатные проверки, пауза и механизм восстановления. Ручные параметры, расписание и резерв остаются прежними.

Обновите через HACS обе интеграции до Solar Yield Forecast 1.24.0 и Sungrow Energy Manager 4.7.0 и перезапустите Home Assistant. По умолчанию разрешённый экспорт в оптимизаторе равен нулю. Новая стратегия доступна для просмотра, прежний режим управления сохраняется. Положительное значение разрешает адаптивную цель только при включённом управлении по модели и успешных проверках. Сравнение на экране не включает управление, продажу утром или заряд от сети.

## English

SEM checks the permitted limit and inverter readings before accepting a rolling target from Solar. Changes to these targets are spaced by 15 minutes. Existing validation, pause and recovery rules apply on invalid input. Manual settings, schedule and reserve are preserved.

Update both integrations through HACS to Solar Yield Forecast 1.24.0 and Sungrow Energy Manager 4.7.0 and restart Home Assistant. Permitted export in Optimizer defaults to zero, keeping the new strategy in preview and preserving existing control. A positive value allows rolling targets only with Model Control enabled and all checks passed. Comparing scenarios never enables control, morning sales or grid charging.

## עברית

לפני אישור יעד דינמי מ־Solar, מערכת SEM בודקת את מגבלת היצוא המותרת ואת קריאות הממיר. מרווח שינוי היעד הוא 15 דקות. במקרה של נתונים שגויים נשמרים כללי הבדיקה, ההשהיה והשחזור הקיימים. ההגדרות הידניות, לוח הזמנים והרזרבה נשמרים.

עדכנו דרך HACS את שתי האינטגרציות לגרסאות Solar Yield Forecast 1.24.0 ו־Sungrow Energy Manager 4.7.0 והפעילו מחדש את Home Assistant. ברירת המחדל ליצוא המותר במיטוב היא אפס. המצב החדש זמין לצפייה והבקרה הקיימת נשמרת. ערך חיובי מאפשר יעדים דינמיים רק כאשר הבקרה לפי מודל מופעלת וכל הבדיקות עברו בהצלחה. השוואת תרחישים אינה מפעילה בקרה, מכירה בבוקר או טעינה מהרשת.
