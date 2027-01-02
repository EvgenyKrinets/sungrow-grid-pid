const CARD_VERSION="4.10.1";
const SEM_TRANSLATIONS={"en":{"Grid & Battery Control":"Grid & Battery Control","Active":"Active","Stopped":"Stopped","Grid Export":"Grid Export","Battery Charge SP":"Battery Charge SP","Grid Target":"Grid Target","Battery Morning Discharge":"Battery Morning Discharge","Start Time":"Start Time","Stop SOC: Battery Reserved SoC for Backup (selected in integration options)":"Stop SOC: Battery Reserved SoC for Backup (selected in integration options)","Morning Discharge":"Morning Discharge","Night Tariff Mode":"Night Tariff Mode","Discount Start":"Discount Start","Discount End":"Discount End","Night Tariff":"Night Tariff","Discounted starting nights":"Discounted starting nights","During discount: Self-Consumption (no battery discharge). Outside: Self-Consumption (max battery discharge).":"During discount: Self-Consumption (no battery discharge). Outside: Self-Consumption (max battery discharge).","No-discharge scene is detected automatically by its Home Assistant name. Verify the scene really blocks battery discharge.":"No-discharge scene is detected automatically by name. Verify that it prevents battery discharge.","Monday":"Mon","Tuesday":"Tue","Wednesday":"Wed","Thursday":"Thu","Friday":"Fri","Saturday":"Sat","Sunday":"Sun","Export Target SP":"Export Target SP","Export Dead Band":"Export Dead Band","Export Delay Time":"Export Delay Time","Charge Gain SP":"Charge Gain SP","Empty SOC SP":"Empty SOC SP","Battery Forced Discharge Power":"Battery Forced Discharge Power","Желаемая мощность экспорта в сеть. Например, 14 000 Вт.":"Desired grid export power, for example 14,000 W.","Допустимое отклонение от Export Target в обе стороны. Пока экспорт в этом диапазоне, зарядка не изменяется.":"Allowed deviation from export target in either direction. No change while inside the band.","Сколько секунд отклонение должно непрерывно оставаться за пределами Dead Band до одного шага регулировки.":"Seconds the deviation must persist outside the dead band before a control step.","На сколько ватт увеличивать или уменьшать лимит зарядки после истечения таймера.":"Amount in watts to adjust the charge limit after the delay.","Утром принудительная разрядка запускается, только если фактический SOC выше этого порога и резерва батареи.":"Morning forced discharge starts only above this SOC and the backup reserve.","Лимит мощности принудительной разрядки. Изменения во время активной разрядки сразу отправляются инвертору.":"Forced discharge power limit. Changes during discharge are sent immediately.","Off":"Off","Not run yet":"Not run yet","Grid Target: charge at minimum":"Grid Target: charge at minimum","Grid Target: charge at maximum":"Grid Target: charge at maximum","Grid Target: charge at limit":"Grid Target: charge at limit","Grid Target: within dead band":"Grid Target: within dead band","Grid Target active":"Grid Target active","Battery Forced Discharge":"Battery Forced Discharge","Waiting for Self-Consumption scene":"Waiting for Self-Consumption scene","Waiting for valid export / charging power":"Waiting for valid export / charging power","ERROR: charge adjustment failed":"ERROR: charge adjustment failed","ERROR: Self-Consumption scene failed":"ERROR: Self-Consumption scene failed","ERROR: recovery scene unavailable":"ERROR: recovery scene unavailable","ERROR: cannot exit forced discharge":"ERROR: cannot exit forced discharge","ERROR: SOC unavailable/invalid; reverting mode":"ERROR: SOC unavailable/invalid; reverting mode","Morning discharge command failed":"Morning discharge command failed","Cannot start: SOC or backup reserve unavailable":"Cannot start: SOC or backup reserve unavailable","Not configured: choose Forced Discharge scene and power number in integration options":"Not configured: choose Forced Discharge scene and power number in integration options","ERROR: service call failed; inspect HA logs":"ERROR: service call failed; inspect HA logs","ERROR: Forced Discharge power entity unavailable":"ERROR: Forced Discharge power entity unavailable","ERROR: unsafe SOC/reserve; discharge power not changed":"ERROR: unsafe SOC/reserve; discharge power not changed","ERROR: failed to update Forced Discharge power":"ERROR: failed to update Forced Discharge power","Recovery: ending forced discharge (state or SOC unsafe)":"Recovery: ending forced discharge (state or SOC unsafe)","Resumed: monitoring forced discharge after HA restart":"Resumed: monitoring forced discharge after HA restart","Finished: Self-Consumption restored":"Finished: Self-Consumption restored","Paused: Morning Forced Discharge has priority":"Paused: Morning Forced Discharge has priority","ERROR: scene activation failed; retry in 30 seconds":"ERROR: scene activation failed; retry in 30 seconds","ERROR: select Self-Consumption Mode (no battery discharge) in Configure":"ERROR: select Self-Consumption Mode (no battery discharge) in Configure","ERROR: normal Self-Consumption scene unavailable":"ERROR: normal Self-Consumption scene unavailable","ERROR: no unique available Self-Consumption Mode (no battery discharge) scene found":"ERROR: no unique available Self-Consumption Mode (no battery discharge) scene found","ERROR: normal self-consumption scene unavailable; retry pending":"ERROR: normal self-consumption scene unavailable; retry pending","Off: max battery discharge scene activated":"Off: max battery discharge scene activated","Schedule changed: applying selected mode":"Schedule changed: applying selected mode","Discount: no battery discharge scene activated":"Discount: no battery discharge scene activated","Standard: max battery discharge scene activated":"Standard: max battery discharge scene activated","WARNING: discount scene unavailable; using normal Self-Consumption":"WARNING: discount scene unavailable; using normal Self-Consumption","ON":"ON","OFF":"OFF","Unavailable":"Unavailable","Grid Target: increase in ":"Grid Target: increase in ","Grid Target: decrease in ":"Grid Target: decrease in ","Grid Target: charge set to ":"Grid Target: charge set to ","Scheduled for ":"Scheduled for ","Skipped: SOC ":"Skipped: SOC ",", start threshold ":", start threshold ",", reserve ":", reserve ","Active: forced discharge at ":"Active: forced discharge at ","Active: forced discharge limit set to ":"Active: forced discharge limit set to ","ERROR: requested power outside ":"ERROR: requested power outside ","Import Control":"Import Control","Grid Import":"Grid Import","Discharge Step":"Discharge Step","Import Target SP":"Import Target SP","Import Dead Band":"Import Dead Band","Import Delay Time":"Import Delay Time","Desired grid import power.":"Desired grid import power.","Allowed deviation around the target.":"Allowed deviation around the target.","Continuous deviation before adjusting discharge.":"Continuous deviation before adjusting discharge.","Import off":"Import off","Import waiting":"Import waiting","Import paused":"Import paused","Import restore pending":"Import restore pending","Import inputs unavailable":"Import inputs unavailable","Import within limits":"Import within limits","Import discharge limit reached":"Import discharge limit reached","Import compensation active":"Import compensation active","Import command failed":"Import command failed","Discharge limit":"Discharge limit","Import sensor unavailable":"Import sensor unavailable","Import sensor unit invalid":"Import sensor unit invalid","Import discharge number invalid":"Import discharge number invalid","Import SOC unavailable":"Import SOC unavailable","Import reserve unavailable":"Import reserve unavailable","Import SOC reserve reached or invalid":"Import SOC reserve reached or invalid","Import reading stale":"Import reading stale","Import waiting for tariff scene":"Import waiting for tariff scene","Import discharge minimum reached":"Import control: minimum discharge limit reached"},"ru":{"Grid & Battery Control":"Управление сетью и батареей","Active":"Работает","Stopped":"Остановлено","Grid Export":"Экспорт в сеть","Battery Charge SP":"Лимит зарядки батареи","Grid Target":"Контроль экспорта","Battery Morning Discharge":"Утренняя разрядка","Start Time":"Время начала","Stop SOC: Battery Reserved SoC for Backup (selected in integration options)":"Остановка по резерву SOC, выбранному в настройках интеграции","Morning Discharge":"Утренняя разрядка","Night Tariff Mode":"Ночной тариф","Discount Start":"Начало скидки","Discount End":"Конец скидки","Night Tariff":"Ночной тариф","Discounted starting nights":"Дни начала скидки","During discount: Self-Consumption (no battery discharge). Outside: Self-Consumption (max battery discharge).":"Во время скидки разрядка запрещена; вне скидки обычная самообеспечивающая сцена.","Configure the no-battery-discharge scene in the integration options. Verify the scene really blocks battery discharge.":"Сцена без разрядки определяется автоматически по названию в Home Assistant. Проверьте, что она действительно запрещает разрядку.","Monday":"Пн","Tuesday":"Вт","Wednesday":"Ср","Thursday":"Чт","Friday":"Пт","Saturday":"Сб","Sunday":"Вс","Export Target SP":"Цель экспорта","Export Dead Band":"Допустимое отклонение","Export Delay Time":"Задержка регулировки","Charge Gain SP":"Шаг зарядки","Empty SOC SP":"Порог SOC утром","Battery Forced Discharge Power":"Мощность принудительной разрядки","Желаемая мощность экспорта в сеть. Например, 14 000 Вт.":"Желаемая мощность экспорта в сеть, например 14 000 Вт.","Допустимое отклонение от Export Target в обе стороны. Пока экспорт в этом диапазоне, зарядка не изменяется.":"Допустимое отклонение от цели экспорта в обе стороны. Внутри диапазона лимит зарядки не меняется.","Сколько секунд отклонение должно непрерывно оставаться за пределами Dead Band до одного шага регулировки.":"Сколько секунд экспорт должен находиться за пределами допустимого отклонения перед изменением лимита зарядки.","На сколько ватт увеличивать или уменьшать лимит зарядки после истечения таймера.":"На сколько ватт увеличить или уменьшить лимит зарядки после задержки.","Утром принудительная разрядка запускается, только если фактический SOC выше этого порога и резерва батареи.":"Утренняя разрядка начинается только при SOC выше этого порога и резерва батареи.","Лимит мощности принудительной разрядки. Изменения во время активной разрядки сразу отправляются инвертору.":"Лимит мощности принудительной разрядки. Изменения во время работы немедленно отправляются инвертору.","No-discharge scene is detected automatically by its Home Assistant name. Verify the scene really blocks battery discharge.":"Сцена без разрядки определяется автоматически по имени в Home Assistant. Убедитесь, что она действительно запрещает разрядку.","Off":"Выключено","Not run yet":"Ещё не запускалась","Grid Target: charge at minimum":"Контроль экспорта: лимит зарядки минимальный","Grid Target: charge at maximum":"Контроль экспорта: лимит зарядки максимальный","Grid Target: charge at limit":"Контроль экспорта: достигнут предел зарядки","Grid Target: within dead band":"Контроль экспорта: в пределах допустимого отклонения","Grid Target active":"Контроль экспорта работает","Battery Forced Discharge":"Принудительная разрядка батареи","Waiting for Self-Consumption scene":"Ожидание сцены самообеспечения","Waiting for valid export / charging power":"Ожидание данных экспорта и мощности зарядки","ERROR: charge adjustment failed":"ОШИБКА: не удалось изменить лимит зарядки","ERROR: Self-Consumption scene failed":"ОШИБКА: не удалось включить сцену самообеспечения","ERROR: recovery scene unavailable":"ОШИБКА: сцена возврата недоступна","ERROR: cannot exit forced discharge":"ОШИБКА: невозможно завершить принудительную разрядку","ERROR: SOC unavailable/invalid; reverting mode":"ОШИБКА: SOC недоступен или некорректен; возврат к обычному режиму","Morning discharge command failed":"Ошибка команды утренней разрядки","Cannot start: SOC or backup reserve unavailable":"Запуск невозможен: SOC или резерв батареи недоступен","Not configured: choose Forced Discharge scene and power number in integration options":"Не настроено: выберите сцену принудительной разрядки и регулятор мощности в настройках","ERROR: service call failed; inspect HA logs":"ОШИБКА: команда не выполнена; проверьте журнал HA","ERROR: Forced Discharge power entity unavailable":"ОШИБКА: регулятор мощности разрядки недоступен","ERROR: unsafe SOC/reserve; discharge power not changed":"ОШИБКА: недопустимый SOC/резерв; мощность не изменена","ERROR: failed to update Forced Discharge power":"ОШИБКА: не удалось обновить мощность разрядки","Recovery: ending forced discharge (state or SOC unsafe)":"Восстановление: завершение разрядки (состояние или SOC небезопасны)","Resumed: monitoring forced discharge after HA restart":"После перезапуска HA: контроль принудительной разрядки возобновлён","Finished: Self-Consumption restored":"Завершено: режим самообеспечения восстановлен","Paused: Morning Forced Discharge has priority":"Приостановлено: приоритет у утренней принудительной разрядки","ERROR: scene activation failed; retry in 30 seconds":"ОШИБКА: сцена не активирована; повтор через 30 секунд","ERROR: select Self-Consumption Mode (no battery discharge) in Configure":"ОШИБКА: выберите сцену без разрядки батареи в настройках","ERROR: normal Self-Consumption scene unavailable":"ОШИБКА: обычная сцена самообеспечения недоступна","ERROR: no unique available Self-Consumption Mode (no battery discharge) scene found":"ОШИБКА: не найдена единственная доступная сцена без разрядки батареи","ERROR: normal self-consumption scene unavailable; retry pending":"ОШИБКА: обычная сцена недоступна; запланирован повтор","Off: max battery discharge scene activated":"Выключено: активирована сцена максимальной разрядки","Schedule changed: applying selected mode":"Расписание изменено: применяется выбранный режим","Discount: no battery discharge scene activated":"Скидка: активирована сцена без разрядки батареи","Standard: max battery discharge scene activated":"Обычный тариф: активирована сцена максимальной разрядки","WARNING: discount scene unavailable; using normal Self-Consumption":"ВНИМАНИЕ: сцена скидки недоступна; включён обычный режим","ON":"ВКЛ","OFF":"ВЫКЛ","Unavailable":"Недоступно","Grid Target: increase in ":"Контроль экспорта: увеличение через ","Grid Target: decrease in ":"Контроль экспорта: уменьшение через ","Grid Target: charge set to ":"Контроль экспорта: лимит зарядки установлен ","Scheduled for ":"Запланировано на ","Skipped: SOC ":"Пропущено: SOC ",", start threshold ":", порог запуска ",", reserve ":", резерв ","Active: forced discharge at ":"Активна принудительная разрядка: ","Active: forced discharge limit set to ":"Активна разрядка: лимит установлен ","ERROR: requested power outside ":"ОШИБКА: мощность вне диапазона ","Import Control":"Контроль импорта","Grid Import":"Импорт из сети","Discharge Step":"Шаг разрядки","Import Target SP":"Цель импорта","Import Dead Band":"Допустимое отклонение","Import Delay Time":"Задержка регулировки","Desired grid import power.":"Желаемая мощность импорта из сети.","Allowed deviation around the target.":"Допустимое отклонение от цели.","Continuous deviation before adjusting discharge.":"Время непрерывного отклонения перед изменением разрядки.","Import off":"Контроль импорта выключен","Import waiting":"Ожидание задержки или свежих данных","Import paused":"Контроль импорта приостановлен","Import restore pending":"Ожидание восстановления лимита разрядки","Import inputs unavailable":"Нет корректных данных импорта, лимита или SOC","Import within limits":"Импорт в допустимых пределах","Import discharge limit reached":"Достигнут предел разрядки; импорт может превышать цель","Import compensation active":"Компенсация импорта активна","Import command failed":"Ошибка команды разрядки","Discharge limit":"Лимит разрядки","Import sensor unavailable":"Датчик импорта недоступен","Import sensor unit invalid":"Единица измерения импорта должна быть Вт","Import discharge number invalid":"Регулятор разрядки: проверьте единицы Вт, диапазон и шаг","Import SOC unavailable":"Датчик SOC не настроен или недоступен","Import reserve unavailable":"Датчик резерва SOC не настроен или недоступен","Import SOC reserve reached or invalid":"Достигнут резерв SOC или значения некорректны","Import reading stale":"Данные импорта не обновлялись более 15 секунд","Import waiting for tariff scene":"Ожидание переключения сцены ночного тарифа","Import discharge minimum reached":"Контроль импорта: минимальный лимит разрядки достигнут"},"he":{"Grid & Battery Control":"בקרת רשת וסוללה","Active":"פעיל","Stopped":"מופסק","Grid Export":"ייצוא לרשת","Battery Charge SP":"מגבלת טעינת סוללה","Grid Target":"יעד ייצוא לרשת","Battery Morning Discharge":"פריקת סוללה בבוקר","Start Time":"שעת התחלה","Stop SOC: Battery Reserved SoC for Backup (selected in integration options)":"עצירה לפי רזרבת SOC שנבחרה בהגדרות","Morning Discharge":"פריקת בוקר","Night Tariff Mode":"תעריף לילה","Discount Start":"תחילת ההנחה","Discount End":"סיום ההנחה","Night Tariff":"תעריף לילה","Discounted starting nights":"ימי תחילת ההנחה","During discount: Self-Consumption (no battery discharge). Outside: Self-Consumption (max battery discharge).":"בשעות ההנחה אין פריקת סוללה; מחוץ להן פועלת סצנת הצריכה העצמית הרגילה.","Configure the no-battery-discharge scene in the integration options. Verify the scene really blocks battery discharge.":"סצנת מניעת פריקה מזוהה אוטומטית לפי השם ב-Home Assistant. ודא שהיא אכן מונעת פריקה.","Monday":"ב׳","Tuesday":"ג׳","Wednesday":"ד׳","Thursday":"ה׳","Friday":"ו׳","Saturday":"ש׳","Sunday":"א׳","Export Target SP":"יעד הספק הייצוא","Export Dead Band":"תחום סטייה מותר","Export Delay Time":"השהיית ויסות","Charge Gain SP":"צעד הספק טעינה","Empty SOC SP":"סף SOC בבוקר","Battery Forced Discharge Power":"הספק פריקה מאולצת","Желаемая мощность экспорта в сеть. Например, 14 000 Вт.":"הספק הייצוא הרצוי לרשת, לדוגמה 14,000 ואט.","Допустимое отклонение от Export Target в обе стороны. Пока экспорт в этом диапазоне, зарядка не изменяется.":"סטייה מותרת מיעד הייצוא לשני הכיוונים. בגבולות התחום הטעינה לא משתנה.","Сколько секунд отклонение должно непрерывно оставаться за пределами Dead Band до одного шага регулировки.":"משך הסטייה הרצופה מחוץ לתחום המותר לפני צעד ויסות.","На сколько ватт увеличивать или уменьшать лимит зарядки после истечения таймера.":"גודל שינוי מגבלת הטעינה בוואט לאחר ההשהיה.","Утром принудительная разрядка запускается, только если фактический SOC выше этого порога и резерва батареи.":"פריקת הבוקר תתחיל רק אם SOC גבוה מהסף הזה ומרזרבת הגיבוי.","Лимит мощности принудительной разрядки. Изменения во время активной разрядки сразу отправляются инвертору.":"מגבלת הספק פריקה מאולצת. שינויים במהלך פריקה נשלחים מיד לממיר.","No-discharge scene is detected automatically by its Home Assistant name. Verify the scene really blocks battery discharge.":"סצנת מניעת פריקה מזוהה אוטומטית לפי שמה ב-Home Assistant. ודא שהיא אכן מונעת פריקה.","Off":"כבוי","Not run yet":"טרם הופעל","Grid Target: charge at minimum":"יעד ייצוא: מגבלת הטעינה במינימום","Grid Target: charge at maximum":"יעד ייצוא: מגבלת הטעינה במקסימום","Grid Target: charge at limit":"יעד ייצוא: הגעה למגבלת הטעינה","Grid Target: within dead band":"יעד ייצוא: בתוך תחום הסטייה המותר","Grid Target active":"בקרת הייצוא פעילה","Battery Forced Discharge":"פריקה מאולצת של הסוללה","Waiting for Self-Consumption scene":"ממתין לסצנת צריכה עצמית","Waiting for valid export / charging power":"ממתין לנתוני ייצוא והספק טעינה","ERROR: charge adjustment failed":"שגיאה: שינוי מגבלת הטעינה נכשל","ERROR: Self-Consumption scene failed":"שגיאה: הפעלת סצנת הצריכה העצמית נכשלה","ERROR: recovery scene unavailable":"שגיאה: סצנת השחזור אינה זמינה","ERROR: cannot exit forced discharge":"שגיאה: לא ניתן לצאת מפריקה מאולצת","ERROR: SOC unavailable/invalid; reverting mode":"שגיאה: נתון SOC חסר או לא תקין; חוזר למצב רגיל","Morning discharge command failed":"פקודת פריקת בוקר נכשלה","Cannot start: SOC or backup reserve unavailable":"לא ניתן להתחיל: נתוני SOC או רזרבת גיבוי חסרים","Not configured: choose Forced Discharge scene and power number in integration options":"לא מוגדר: בחר סצנת פריקה מאולצת ובקר הספק בהגדרות","ERROR: service call failed; inspect HA logs":"שגיאה: הפקודה נכשלה; בדוק את יומן HA","ERROR: Forced Discharge power entity unavailable":"שגיאה: בקר הספק הפריקה אינו זמין","ERROR: unsafe SOC/reserve; discharge power not changed":"שגיאה: SOC או רזרבה לא בטוחים; ההספק לא השתנה","ERROR: failed to update Forced Discharge power":"שגיאה: עדכון הספק הפריקה נכשל","Recovery: ending forced discharge (state or SOC unsafe)":"שחזור: מסיים פריקה מאולצת בגלל מצב או SOC לא בטוחים","Resumed: monitoring forced discharge after HA restart":"לאחר אתחול HA: הניטור של פריקה מאולצת חודש","Finished: Self-Consumption restored":"הסתיים: מצב צריכה עצמית שוחזר","Paused: Morning Forced Discharge has priority":"מושהה: לפריקת הבוקר המאולצת יש עדיפות","ERROR: scene activation failed; retry in 30 seconds":"שגיאה: הפעלת הסצנה נכשלה; ניסיון חוזר בעוד 30 שניות","ERROR: select Self-Consumption Mode (no battery discharge) in Configure":"שגיאה: בחר סצנה ללא פריקת סוללה בהגדרות","ERROR: normal Self-Consumption scene unavailable":"שגיאה: סצנת הצריכה העצמית הרגילה אינה זמינה","ERROR: no unique available Self-Consumption Mode (no battery discharge) scene found":"שגיאה: לא נמצאה סצנה יחידה זמינה ללא פריקת סוללה","ERROR: normal self-consumption scene unavailable; retry pending":"שגיאה: סצנת הצריכה העצמית הרגילה אינה זמינה; יבוצע ניסיון חוזר","Off: max battery discharge scene activated":"כבוי: הופעלה סצנת פריקה מרבית","Schedule changed: applying selected mode":"לוח הזמנים השתנה: המצב שנבחר מופעל","Discount: no battery discharge scene activated":"הנחה: הופעלה סצנה ללא פריקת סוללה","Standard: max battery discharge scene activated":"תעריף רגיל: הופעלה סצנת פריקה מרבית","WARNING: discount scene unavailable; using normal Self-Consumption":"אזהרה: סצנת ההנחה לא זמינה; הופעל מצב צריכה עצמית רגיל","ON":"פועל","OFF":"כבוי","Unavailable":"לא זמין","Grid Target: increase in ":"יעד ייצוא: הגדלה בעוד ","Grid Target: decrease in ":"יעד ייצוא: הקטנה בעוד ","Grid Target: charge set to ":"יעד ייצוא: מגבלת הטעינה נקבעה ל-","Scheduled for ":"מתוכנן לשעה ","Skipped: SOC ":"דולג: SOC ",", start threshold ":", סף התחלה ",", reserve ":", רזרבה ","Active: forced discharge at ":"פריקה מאולצת פעילה: ","Active: forced discharge limit set to ":"פריקה פעילה: מגבלת ההספק נקבעה ל-","ERROR: requested power outside ":"שגיאה: הספק מחוץ לטווח ","Import Control":"בקרת יבוא","Grid Import":"יבוא מהרשת","Discharge Step":"צעד פריקה","Import Target SP":"יעד יבוא","Import Dead Band":"תחום סטייה מותר","Import Delay Time":"השהיית ויסות","Desired grid import power.":"הספק היבוא הרצוי מהרשת.","Allowed deviation around the target.":"סטייה מותרת מהיעד.","Continuous deviation before adjusting discharge.":"משך סטייה רצופה לפני שינוי הפריקה.","Import off":"בקרת יבוא כבויה","Import waiting":"ממתין להשהיה או לנתונים חדשים","Import paused":"בקרת יבוא מושהית","Import restore pending":"ממתין לשחזור מגבלת הפריקה","Import inputs unavailable":"נתוני יבוא, מגבלה או SOC אינם זמינים","Import within limits":"היבוא בתחום המותר","Import discharge limit reached":"הושגה מגבלת פריקה; היבוא עלול לחרוג מהיעד","Import compensation active":"פיצוי יבוא פעיל","Import command failed":"פקודת פריקה נכשלה","Discharge limit":"מגבלת פריקה","Import sensor unavailable":"חיישן היבוא אינו זמין","Import sensor unit invalid":"יחידת היבוא חייבת להיות W","Import discharge number invalid":"בקר הפריקה: בדוק יחידות W, טווח וצעד","Import SOC unavailable":"חיישן SOC אינו מוגדר או זמין","Import reserve unavailable":"חיישן רזרבת SOC אינו מוגדר או זמין","Import SOC reserve reached or invalid":"הושגה רזרבת SOC או שהערכים אינם תקינים","Import reading stale":"נתוני היבוא לא עודכנו מעל 15 שניות","Import waiting for tariff scene":"ממתין למעבר סצנת תעריף לילה","Import discharge minimum reached":"בקרת יבוא: הושגה מגבלת הפריקה המזערית"}};

// SEM display v1. Keep the standalone cards independent of load order.
function modelDisplay(entity, states, connected, now=Date.now()/1000) {
  const a=entity?.attributes;
  if(connected===false || !['on','off'].includes(entity?.state) || a?.restored ||
     a?.sem_model_control!==true || typeof a.model_status!=='string')return null;
  const on=entity.state==='on',d=a.display,legacy=d===undefined;
  const w=v=>Number.isInteger(v)&&v>=0&&v<=17000&&v%100===0;
  const grid=legacy?states['switch.sem_grid_target']?.state==='on':d?.grid===true;
  const raw=states['number.sem_export_target']?.state;
  const base=legacy?(String(raw??'').trim()?Number(raw):null):d?.base_w;
  const peer=d?.solar, expiry=a.expires_at;
  const compatible=legacy||d?.version===1;
  const holding=peer?.weather_contract===2&&peer.weather==='checking'&&now-peer.updated>=3600;
  const limit=peer?.weather_contract===2?(holding?3630:3600):1800;
  const fresh=peer?.version===1&&[undefined,1,2].includes(peer.weather_contract)&&
    (peer.weather==='fresh'||holding)&&Number.isFinite(peer.updated)&&
    peer.updated<=now&&now-peer.updated<limit;
  const lease=w(a.target_w)&&Number.isFinite(expiry)&&now<expiry&&expiry<=now+1800&&
    Number.isFinite(a.gain);
  const revision=typeof d?.revision==='string'&&/^[a-f0-9]{32}$/.test(d.revision)?d.revision:null;
  const verified=!legacy&&compatible&&d?.restore_blocked!==true&&fresh&&peer.accepted===true&&revision&&d.running===true&&w(base);
  const active=on&&a.model_status==='active'&&grid&&lease&&!!(legacy||verified);
  let status=a.model_status,reason=a.reason;
  if(!['restoring','error'].includes(status)){
    if(!on)status=reason==='manual'?'manual':'off';
    else if(!compatible){status='unknown';reason='version'}
    else if(!grid){status='paused';reason=d?.dispatch?.owner==='solar'?(a.reason||'night'):'grid_off'}
    else if(status==='active'&&!active){
      status='paused';
      reason=!lease?'invalid_plan':peer?.version!==1?'version':!fresh?'weather':'unconfirmed';
    }else if(!['waiting','paused','active'].includes(status))status='unknown';
  }
  const baseline=compatible&&w(base)?base:null;
  const blocked=d?.restore_blocked===true;
  const usingBase=grid&&!blocked&&d?.running===true&&!['grid_off','forced','write_failed','telemetry'].includes(reason)&&
    ['paused','off','manual'].includes(a.model_status)&&
    a.target_w==null&&['paused','off','manual'].includes(status);
  const weather=compatible&&peer?.version===1?peer.weather:null;
  const updated=Number.isFinite(peer?.updated)?peer.updated:null;
  const dispatch=compatible&&d?.dispatch?.schema===1?d.dispatch:null;
  const current=on&&fresh&&!holding&&dispatch?.paired===true&&dispatch.owner==='solar';
  const live=end=>Number.isFinite(end)&&now<end&&end<=now+1200;
  // A night decision is independent of a daytime target and of its expiry.
  const separate=dispatch&&Object.hasOwn(dispatch,'night_verified')&&reason==='night';
  const nightLive=!!(current&&separate&&status==='paused'&&dispatch.policy==='verified'&&
    dispatch.night_verified===true&&live(dispatch.night_until)&&typeof dispatch.night==='boolean'&&
    dispatch.grid===false&&dispatch.morning!==true&&dispatch.confirmed!==true&&
    ((typeof dispatch.night_window==='string'&&dispatch.night_window.trim())||
     (dispatch.night_window===null&&!dispatch.night)));
  const policyLive=!!(current&&!separate&&reason!=='telemetry'&&live(dispatch.expires)&&
    (dispatch.policy==='verified'||dispatch.confirmed===true));
  const actionEnd=nightLive?dispatch.night_until:policyLive?dispatch.expires:null;
  const planEnd=active?Math.min(expiry,legacy?expiry:updated+limit):null;
  return {on,status,reason,active,legacy,revision,blocked,base:baseline,weather,updated,limit,
    dispatch,nightLive,policyLive,
    readback:active&&typeof d?.charge_readback==='boolean'?d.charge_readback:null,
    target:active?a.target_w:null, effective:active?a.target_w:usingBase?baseline:null,
    gain:active?a.gain:null, expiry:active?expiry:null,
    deadline:actionEnd?Math.min(actionEnd,updated+limit,planEnd??Infinity):planEnd};
}

function modelDetail(view,lang) {
  if(view?.status!=='paused')return '';
  const p=view.dispatch;
  if(view.nightLive){
    const decision=!p.night_window?['Вне часов скидки','Outside discount hours','מחוץ לשעות ההנחה']:
      p.night?['Сохранение заряда ночью подтверждено','Night hold confirmed','שמירת טעינה בלילה אושרה']:
      ['Ночной план подтверждён без сохранения заряда','Night plan confirmed without hold','תוכנית הלילה אושרה ללא שמירת טעינה'];
    return ['Дневной экспорт ждёт солнца','Daytime export awaits sunlight','יצוא בשעות היום ממתין לשמש'][lang]+' · '+decision[lang];
  }
  if(view.reason!=='telemetry'||!p)return '';
  const names={
    reserve:['Резерв батареи','Backup reserve','עתודת סוללה'],
    charge:['Лимит зарядки','Charge limit','מגבלת טעינה'],
    bms_charge:['Лимит тока зарядки BMS','BMS charge current limit','מגבלת זרם טעינה של BMS'],
    bms_discharge:['Лимит тока разряда BMS','BMS discharge current limit','מגבלת זרם פריקה של BMS'],
    voltage:['Напряжение батареи','Battery voltage','מתח הסוללה'],
    temperature:['Температура батареи','Battery temperature','טמפרטורת הסוללה'],
    export:['Мощность импорта и экспорта','Grid import and export power','הספק יבוא ויצוא מהרשת'],
    limit:['Лимит экспорта','Export limit','מגבלת יצוא'],
    soc:['Заряд батареи','Battery SOC','רמת טעינה'],
    discharge:['Лимит разряда','Discharge limit','מגבלת פריקה'],
    mode:['Режим инвертора','Inverter mode','מצב הממיר']
  };
  const problems={
    stale:['данные устарели','stale reading','קריאה ישנה'],
    unavailable:['нет данных','unavailable','אין נתונים'],
    mismatch:['показания расходятся','readings disagree','הקריאות אינן תואמות'],
    startup:['ждём первый опрос после запуска','awaiting first poll after startup','ממתינים לקריאה ראשונה לאחר ההפעלה'],
    invalid:['некорректное значение','invalid reading','קריאה שגויה'],
    unverified:['нет подтверждения','unverified','ללא אימות']
  };
  const issue=p.telemetry_issue;
  if(!Object.hasOwn(names,issue))return '';
  const parts=[['Пауза','Paused','השהיה'][lang],names[issue][lang],
    (Object.hasOwn(problems,p.telemetry_problem)?problems[p.telemetry_problem]:problems.unverified)[lang]];
  const seconds=[' с',' s',' שנ׳'][lang];
  if(Number.isSafeInteger(p.telemetry_age)&&p.telemetry_age>=0)
    parts.push(['возраст ','age ','גיל הקריאה '][lang]+p.telemetry_age+seconds);
  if(Number.isSafeInteger(p.telemetry_limit)&&p.telemetry_limit>0)
    parts.push(['порог ','limit ','סף '][lang]+p.telemetry_limit+seconds);
  if(issue==='bms_charge'||issue==='bms_discharge')
    parts.push(['Ждём опрос BMS','Waiting for a BMS reading','ממתינים לקריאת BMS'][lang]);
  return parts.join(' · ');
}

function modelReading(states, id, unit) {
  const entity=states[id], a=entity?.attributes, value=Number(entity?.state);
  if(!id||a?.restored||!['string','number'].includes(typeof entity?.state)||
     !String(entity.state).trim()||!Number.isFinite(value)||value<0)return null;
  if(unit==='%'&&value>100)return null;
  if(unit==='W'&&a?.unit_of_measurement==='kW')return value*1000;
  return a?.unit_of_measurement===unit?value:null;
}

function modelForecast(state, lang, zone) {
  const words={
    age:['Прогнозу 30 минут или больше','Forecast at least 30 minutes old','גיל התחזית לפחות 30 דקות'],
    checking:['Проверяем погоду','Checking weather','בדיקת מזג אוויר'],
    overdue:['Проверка погоды просрочена','Weather check overdue','בדיקת מזג האוויר באיחור'],
    expired:['Прошло 3 часа без проверки','No successful check for 3 hours','חלפו 3 שעות ללא בדיקה מוצלחת'],
    cached:['Сохранённый прогноз · последняя проверка','Cached forecast · last check','תחזית שמורה · בדיקה אחרונה'],
    profile:['Неполный или некорректный профиль мощности','Incomplete or invalid power profile','פרופיל הספק חסר או לא תקין'],
    missing:['Нет корректной даты прогноза','Missing or invalid forecast time','זמן תחזית חסר או שגוי'],
    clock:['Дата прогноза в будущем','Forecast timestamp in the future','זמן התחזית בעתיד'],
    source:['Источник пометил прогноз устаревшим','Source marked the forecast stale','המקור סימן תחזית ישנה'],
    error:['Ошибка обновления прогноза','Forecast refresh failed','עדכון התחזית נכשל'],
    fresh:['Прогноз актуален','Forecast current','התחזית עדכנית']
  };
  const time=state?.updated,age=Date.now()/1000-time;
  let code=state?.weather;
  if((code==='fresh'||code==='checking')&&age>=(state?.limit||1800))code='age';
  if(code==='age'&&state?.limit>=3600)code='overdue';
  if(code==='cached'&&age>=10800)code='expired';
  if(['fresh','cached','checking'].includes(code)&&age<0)code='clock';
  const title=words[code]?.[lang];
  if(typeof title!=='string')return '';
  if(!Number.isFinite(time)||Math.abs(time)>8640000000000)return title;
  return title+' · '+new Date(time*1000).toLocaleString(['ru','en','he'][lang],
    {timeZone:zone,day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'});
}

const SEM_MODEL_SWITCH="switch.sem_model_control";
const SEM_OUTPUT_KEYS={
  "switch.sem_grid_target":"grid",
  "switch.sem_morning_discharge":"morning",
  "switch.sem_night_tariff":"night"
};

// Native HA switches store manual preferences. Only a live SEM report can
// identify the outputs while Solar owns the three controls.
function semOutputs(view,now=Date.now()/1000){
  const p=view?.dispatch;
  if(!p||!(view.policyLive||view.nightLive)||["error","restoring"].includes(view.status))return null;
  const explicit=Object.hasOwn(p,"outputs");
  if(explicit&&(!Number.isFinite(p.expires)||p.expires<=now||p.expires>now+1200))return null;
  if(explicit&&Object.hasOwn(p,"outputs_until")&&
     (!Number.isFinite(p.outputs_until)||p.outputs_until<=now||p.outputs_until>p.expires))return null;
  const morning=p.policy==="morning"&&p.morning===true&&p.confirmed===true;
  const day=view.active&&p.policy==="verified"&&p.grid===true;
  const night=view.nightLive||(!explicit&&!Object.hasOwn(p,"night_verified")&&
    view.reason==="night"&&p.policy==="verified"&&p.grid===false);
  if(!day&&!night&&!morning)return null;
  const expected={grid:day,night:night&&p.night,morning};
  if(p.grid!==day||p.night!==expected.night||(p.morning===true||p.confirmed===true)!==morning)return null;
  if(!explicit)return expected;
  const outputs=p.outputs;
  if(!outputs||Object.keys(expected).some(k=>outputs[k]!=null&&outputs[k]!==expected[k]))return null;
  return outputs;
}
// Localized explanations for the control contract. Unknown reasons stay generic.
const SEM_MODEL_TEXT = {
  title: ["Model Control", "Управление по модели", "בקרה לפי מודל"],
  base: ["Base export target", "Штатная цель экспорта", "יעד ייצוא רגיל"],
  baseHelp: ["Editing this target turns Model Control off.", "Смена цели отключит управление по модели.", "שינוי היעד מכבה את הבקרה לפי המודל."],
  off: ["Direct SEM control", "Управляет SEM", "בקרה ישירה של SEM"],
  manual: ["SEM resumed after a manual change", "После ручного изменения управляет SEM", "הבקרה חזרה ל־SEM לאחר שינוי ידני"],
  waiting: ["Waiting for the plan", "Ждём расчёт плана", "ממתינים לחישוב התוכנית"],
  active: ["Active · temporary export target", "Действует временная цель", "פעיל · יעד ייצוא זמני"],
  retained: ["Plan kept the base target", "План сохранил штатную цель", "התוכנית שמרה על היעד הרגיל"],
  paused: ["Paused", "Пауза", "בהשהיה"],
  exportPaused: ["Export control paused", "Контроль экспорта на паузе", "בקרת הייצוא בהשהיה"],
  chargeRequest: ["Charge limit requested", "Запрошен лимит зарядки", "התבקשה מגבלת טעינה"],
  cached: ["Conservative mode", "Осторожный режим", "מצב שמרני"],
  restoring: ["Restoring the charge limit", "Восстанавливаем лимит зарядки", "מגבלת הטעינה בתהליך שחזור"],
  error: ["Control error", "Ошибка управления", "שגיאת בקרה"],
  unknown: ["Model status unavailable", "Состояние модели неизвестно", "מצב המודל אינו זמין"],
  admin: ["Only an administrator can enable this mode.", "Включить режим может только администратор.", "רק מנהל מערכת יכול להפעיל את המצב."],
  blocked: ["New morning discharges are blocked, even while paused.", "Новые утренние разрядки заблокированы даже на паузе.", "פריקות בוקר חדשות חסומות גם בהשהיה."],
  recovering: ["Morning starts resume after recovery.", "Утренние запуски возобновятся после восстановления.", "הפעלות הבוקר יתחדשו לאחר השחזור."],
  warning: ["ON blocks new morning discharges, even while paused.", "При ON утренняя разрядка не запустится даже на паузе.", "במצב ON אין הפעלה חדשה של פריקת בוקר גם בהשהיה."],
  how: ["How the plan works", "Как работает план", "איך התוכנית פועלת"],
  help: [
    "Solar Forecast adjusts the export target to reach the requested battery level by the end of solar production. Morning discharge makes room for expected surplus only when needed. Switching off restores manual settings. Import control is independent.",
    "Solar Forecast меняет цель экспорта, чтобы набрать заданный заряд к концу выработки. Утренняя разрядка освобождает место, только если ожидаемый избыток не поместится в батарее. При выключении вернутся ручные настройки. Импорт регулируется отдельно.",
    "Solar Forecast מתאים את יעד הייצוא כדי להגיע לרמת הטעינה הרצויה בסיום הייצור. פריקת בוקר מפנה מקום רק אם הקיבולת הפנויה לא תספיק לעודפי הייצור הצפויים. כיבוי מחזיר את ההגדרות הידניות. בקרת היבוא נפרדת."
  ],
  manualMode:["Manual","Вручную","ידני"],
  nightHelp:[
    "The schedule defines discount hours. ON means Solar has enabled night hold. OFF means night hold is off.",
    "Расписание задаёт часы скидки. ON означает сохранение заряда по решению Solar. При OFF ночное сохранение заряда отключено.",
    "לוח הספק קובע את שעות ההנחה. במצב ON נשמרת הטעינה לפי החלטת Solar. במצב OFF שמירת הטעינה בלילה כבויה."
  ],
  stopping:["Stopping discharge","Останавливаем разряд","הפסקת הפריקה"],
  checkingMode:["Checking the inverter","Проверяем инвертор","בדיקת הממיר"],
  returnManual:[
    "To restore manual settings, turn off Model Control in Solar Forecast → Optimization.",
    "Для возврата к ручным настройкам отключите «Управление по модели» в Solar Forecast → Оптимизация.",
    "כדי לחזור להגדרות הידניות, כבו את הבקרה לפי מודל במסך המיטוב של Solar Forecast."
  ],
  solarTarget:["Current target from Solar Forecast","Текущая цель от Solar Forecast","היעד הנוכחי מ־Solar Forecast"],
  chargeRamp:["SEM · automatic charge ramp","SEM · плавное изменение зарядки","SEM · קצב שינוי טעינה אוטומטי"],
  solarBand:[
    "Tolerance around the target. In surplus mode SEM may narrow it near zero or the export limit.",
    "Допустимое отклонение от цели. При зарядке от избытка SEM может сузить диапазон вблизи нуля или лимита экспорта.",
    "טווח הסטייה מהיעד. בטעינה מעודפים SEM עשוי לצמצם את הטווח ליד האפס או מגבלת הייצוא."
  ],
  noTarget:["No active export target","Сейчас нет действующей цели экспорта","אין יעד ייצוא פעיל כעת"],
  owner: ["Solar Forecast · import stays manual","Solar Forecast · импорт вручную","Solar Forecast · יבוא ידני"],
  setting: ["Change in Solar Forecast → Optimization","Переключение в Solar Forecast → Оптимизация","שינוי ב־Solar Forecast ← מיטוב"],
  saved: ["Saved manual modes","Сохранено вручную","מצבים ידניים שמורים"],
  decisions: ["Export / night hold / morning","Экспорт / ночь / утро","יצוא / לילה / בוקר"],
  unverified: ["No confirmed decision","Нет подтверждённого решения","אין החלטה מאושרת"],
  gain: ["Estimated difference vs. base target", "Оценка разницы со штатной целью", "הפרש משוער ביחס ליעד הרגיל"],
  matched: ["HA charge limit matches the command", "Лимит зарядки в HA совпадает с командой", "מגבלת הטעינה ב־HA תואמת לפקודה"],
  unmatched: ["Charge command not confirmed in HA", "Команда зарядки не подтверждена в HA", "פקודת הטעינה טרם אושרה ב־HA"],
  effective: ["Effective target", "Действующая цель", "יעד בפועל"],
  until: ["Until", "До", "עד"],
  backup: ["Backup", "Резерв", "רזרבה"],
  reasons: {
    scene_wait:["Checking inverter mode","Проверяем режим инвертора","בדיקת מצב הממיר"],
    scene_conflict:["External mode change","Режим изменён извне","שינוי מצב חיצוני"],
    morning:["Morning window","Утреннее окно","חלון בוקר"],
    version: ["Incompatible status data", "Статусы версий несовместимы", "נתוני מצב לא תואמים"],
    unconfirmed: ["Plan not confirmed", "План не подтверждён", "התוכנית לא אושרה"],
    grid_off: ["Enable Grid Target", "Включите контроль экспорта", "יש להפעיל את בקרת הייצוא"],
    no_source: ["Check that one SEM and one Solar Yield Forecast are configured", "Нужны по одной интеграции SEM и Solar Yield Forecast", "נדרשת הגדרה יחידה של SEM ושל Solar Yield Forecast"],
    no_plan: ["No valid plan for today", "Нет действующего плана на сегодня", "אין תוכנית תקפה להיום"],
    invalid_plan: ["Plan invalid or expired", "План устарел или некорректен", "התוכנית לא תקינה או שפג תוקפה"],
    telemetry: ["Check power, charge and reserve readings", "Проверьте показания мощности, заряда и резерва", "יש לבדוק את נתוני ההספק, הטעינה והרזרבה"],
    forced: ["An earlier discharge is still running", "Идёт ранее начатая разрядка", "פריקה שהחלה קודם עדיין פעילה"],
    tariff: ["Check the tariff schedule and time zone", "Проверьте тарифное расписание и часовой пояс", "יש לבדוק את לוח התעריפים ואזור הזמן"],
    checking: ["Weather check · target held", "Проверка погоды · цель сохранена", "בדיקת מזג אוויר · היעד נשמר"],
    settling: ["Waiting before changing target", "Выдерживаем интервал между сменами цели", "המתנה לפני שינוי יעד"],
    restore_unverified: ["Charge limit unchanged · exact restore unverified", "Лимит зарядки сохранён · точное восстановление не подтверждено", "מגבלת הטעינה נשמרה · שחזור מדויק לא אומת"],
    write_failed: ["Charge limit update failed", "Не удалось изменить лимит зарядки", "עדכון מגבלת הטעינה נכשל"],
    binding: ["Check the integration and sensor selections", "Проверьте выбор интеграций и датчиков", "יש לבדוק את בחירת האינטגרציות והחיישנים"],
    battery: ["Check battery charge and reserve", "Проверьте заряд и резерв батареи", "יש לבדוק את הטעינה והרזרבה"],
    cached: ["SEM baseline only", "Только базовая цель SEM", "יעד בסיס של SEM בלבד"],
    weather: ["Waiting for a fresh, complete forecast", "Ждём свежий полный прогноз", "ממתינים לתחזית עדכנית ומלאה"],
    target: ["Check the export target and limit", "Проверьте цель и лимит экспорта", "יש לבדוק את יעד הייצוא ואת מגבלת הייצוא"],
    night: ["Little solar power expected now", "Сейчас ожидается мало солнца", "צפוי כעת ייצור סולארי נמוך"],
    pending: ["Waiting for a new plan", "Ждём новый план", "ממתינים לתוכנית חדשה"],
    disabled: ["Control is disabled", "Управление отключено", "הבקרה כבויה"],
    error: ["Plan calculation failed", "Не удалось рассчитать план", "חישוב התוכנית נכשל"]
  }
};
class SungrowGridPidCard extends HTMLElement {
  constructor(){super();this.attachShadow({mode:"open"});this._config={};this._editing=null;this._timePickerEngaged=false;this._pendingTimeValue=null;}
  setConfig(v){
    const next=v||{};
    const changed=JSON.stringify(next)!==JSON.stringify(this._config);
    this._config=next;
    if(changed || !this.shadowRoot.querySelector("ha-card"))this.render();
    else this.updateLive();
  }
  set hass(h){
    const languageChanged=Boolean(this._hass && this._hass.language!==h.language);
    this._hass=h;
    if(languageChanged){this.render();return;}
    // Never replace the time input when HA publishes new states.
    // Replacing it closes the browser's native time picker on desktop/mobile.
    if(!this.shadowRoot.querySelector("ha-card"))this.render();
    else this.updateLive();
  }
  _tr(key){const lang=(this._hass?.language||"en").split("-")[0];return SEM_TRANSLATIONS[lang]?.[key]||SEM_TRANSLATIONS.en[key]||key;}
  _model(key,source=SEM_MODEL_TEXT){
    const lang=(this._hass?.language||"en").split("-")[0];
    const words=source[key];
    return Array.isArray(words) ? words[lang==="he"?2:lang==="ru"?1:0] : "";
  }
  _status(value){
    const raw=String(value??"—");
    if(raw==="—")return raw;
    if(raw==="blocked_by_model")return this._model("blocked");
    if(raw==="Grid Target: paused")return this._model("exportPaused");
    if(raw.startsWith("Grid Target: charge requested "))return this._model("chargeRequest")+" "+raw.slice("Grid Target: charge requested ".length);
    if(raw==="Charge unchanged: exact restore unverified")return this._model("restore_unverified",SEM_MODEL_TEXT.reasons);
    if(raw==="Grid Target: checking weather")return this._model("checking",SEM_MODEL_TEXT.reasons);
    const direct=this._tr(raw);
    if(direct!==raw)return direct;
    const parts=["Grid Target: increase in ","Grid Target: decrease in ","Grid Target: charge set to ","Scheduled for ","Skipped: SOC ",", start threshold ",", reserve ","Active: forced discharge limit set to ","Active: forced discharge at ","ERROR: requested power outside "];
    let out=raw;
    for(const part of parts)out=out.split(part).join(this._tr(part));
    return out;
  }
  getCardSize(){return 9;}
  static getStubConfig(){return {};}
  _value(id){const v=this._hass?.states[id]?.state;return v===undefined?"—":v;}
  _fmt(id){
    const state=this._hass.states[id],raw=state?.state;
    if(this._hass.connected===false||state?.attributes?.restored||!String(raw??"").trim())return "—";
    const v=Number(raw);
    return Number.isFinite(v)?v.toLocaleString(this._hass.language||"en"):"—";
  }
  _send(domain,service,data){return this._hass.callService(domain,service,data);}
  _more(id){this.dispatchEvent(new CustomEvent("hass-more-info",{detail:{entityId:id},bubbles:true,composed:true}));}
  _modelEntityId(){
    // Entity IDs can be renamed or reused. Never guess a writable switch by name.
    const {states,entities}=this._hass;
    let match=null;
    for(const id in states){
      if(!id.startsWith("switch."))continue;
      const attrs=states[id]?.attributes;
      if(attrs?.sem_model_control!==true)continue;
      const platform=entities?.[id]?.platform;
      if(platform && platform!=="sungrow_grid_pid")continue;
      if(match || !["off","waiting","active","paused","restoring","error"].includes(attrs.model_status))return null;
      match=id;
    }
    return match;
  }
  _owner(view,id){
    if(this._hass.connected===false)return "unknown";
    if(!view){
      // No master is normal for older standalone cards. Losing ownership
      // information after a paired session must never enable manual writes.
      if(this._hadMaster||id||this._hass.states[SEM_MODEL_SWITCH]||
         Object.values(this._hass.states).some(s=>s?.attributes?.sem_model_control))return "unknown";
      return "manual";
    }
    const policy=view.dispatch;
    if(view.on&&policy?.paired===true&&policy.owner==="solar")return "solar";
    if(view.on&&this._hass.states[id]?.attributes?.display?.dispatch!==undefined&&
       (policy?.paired!==false||policy.owner!=="legacy"))return "unknown";
    if(["restoring","error","unknown"].includes(view.status)||
       policy?.owner==="solar"||view.on&&(this._hadMaster||policy?.paired))return "unknown";
    return "manual";
  }
  _canEdit(id){
    if(this._hass.connected===false)return false;
    const entity=this._hass.states[id];
    if(!entity||entity.attributes?.restored||["unknown","unavailable"].includes(entity.state))return false;
    if(!Object.hasOwn(SEM_OUTPUT_KEYS,id)&&id!=="number.sem_export_target")return true;
    // Recheck ownership at the event, including an edit that began before
    // a model takeover or an already queued keyboard activation.
    const master=this._modelEntityId(),states=this._hass.states;
    return this._owner(modelDisplay(states[master],states,this._hass.connected),master)==="manual";
  }
  _syncModeSwitch(btn){
    const id=btn.dataset.switch,model=id===SEM_MODEL_SWITCH;
    const key=SEM_OUTPUT_KEYS[id],managed=key&&this._ownerMode==="solar";
    const entity=this._hass.states[model?this._modelId:id];
    const available=this._hass.connected!==false&&!entity?.attributes?.restored&&
      ["on","off"].includes(entity?.state)&&(!key||this._ownerMode!=="unknown");
    const actual=managed?this._outputs?.[key]:entity?.state==="on";
    const known=available&&typeof actual==="boolean";
    const state=!available?"unavailable":!known?"paused":managed?"auto":"manual";
    // The thumb shows who controls the section. The note shows Solar's
    // confirmed output, which may be OFF even while AUTO remains selected.
    const output=known?(actual?"ON":"OFF"):"—";
    const position=managed&&available?"AUTO":output;
    const track=btn.firstElementChild;
    if(track.textContent!==position)track.textContent=position;
    btn.dataset.position=position;
    // Only an editable manual setting is a binary switch. Assistive technology
    // must not announce AUTO, an expired decision or missing data as OFF.
    if(managed||!known){
      btn.removeAttribute("role");
      btn.removeAttribute("aria-checked");
    }else{
      btn.setAttribute("role","switch");
      btn.setAttribute("aria-checked",String(actual));
    }
    btn.toggleAttribute("data-unavailable",!available);
    const adminOnly=model&&entity?.state==="off"&&this._hass.user?.is_admin!==true;
    btn.disabled=!!managed||!known||adminOnly||this._pendingSwitches.has(id);
    const row=btn.parentElement;
    if(!row)return;
    row.dataset.mode=state;
    const label=row.querySelector("strong").textContent;
    const note=row.querySelector("[data-mode-note]");
    const summary=!available?this._tr("Unavailable"):
      managed?"Solar Forecast · "+(known?output:this._model("paused")):
      "SEM · "+this._model("manualMode");
    if(note.textContent!==summary)note.textContent=summary;
    const name=managed&&available?[label,position,summary].join(" · "):label;
    btn.setAttribute("aria-label",name);
    btn.setAttribute("aria-describedby",managed&&available?"model-notice":note.id);
    btn.title=managed&&available?name+" · "+this._model("returnManual"):summary;
  }
  disconnectedCallback(){clearTimeout(this._modelTimer);this._modelExpiry=null;}
  connectedCallback(){if(this._hass)this.updateLive();}
  _syncModel(setText){
    this._modelId=this._modelEntityId();
    const state=this._value(this._modelId);
    const on=state==="on";
    const attrs=this._hass.states[this._modelId]?.attributes||{};
    let view=modelDisplay(this._hass.states[this._modelId],this._hass.states,this._hass.connected);
    const policy=view?.dispatch;
    this._ownerMode=this._owner(view,this._modelId);
    this._managed=this._ownerMode==="solar";
    if(this._managed)this._hadMaster=true;
    else if(view&&!view.on&&this._ownerMode==="manual")this._hadMaster=false;
    const outputs=this._outputs=this._managed?semOutputs(view):null;
    // Keep the summary consistent with lost or expired output evidence.
    if(this._managed&&Object.hasOwn(policy,"outputs")&&
       (view.active&&!outputs?.grid||view.nightLive&&typeof outputs?.night!=="boolean"||
        view.reason==="morning"&&policy.confirmed&&!outputs?.morning)){
      view={...view,status:"paused",reason:"unconfirmed",active:false,nightLive:false,
        readback:null,target:null,effective:null,gain:null};
    }
    const {status,reason,active,target:target_w,gain,base,effective}=view||{};
    const locale=this._hass.language||"en";
    const zone=this._hass.config?.time_zone;
    const lang=({ru:0,he:2})[locale.split("-")[0]]??1;
    const forecast=modelForecast(view,lang,zone);
    const label=this._model(status==="paused"&&reason==="cached"?"cached":
      active&&target_w===base?"retained":status||"unknown");
    const detail=view?.blocked&&status==="paused"?this._model("restore_unverified",SEM_MODEL_TEXT.reasons):
      ["error","paused","unknown"].includes(status)?
      this._model(reason,SEM_MODEL_TEXT.reasons):"";
    const watts=v=>Number.isFinite(v)?v.toLocaleString(locale)+" W":"—";
    const fields=[this._model("base")+" "+watts(base),this._model("effective")+" "+watts(effective)];
    if(active)fields.push(this._model("until")+" "+new Date(view.expiry*1000).toLocaleTimeString(locale,
      {timeZone:zone,hour:"2-digit",minute:"2-digit"}));
    if(view?.readback!=null)fields.push(this._model(view.readback?"matched":"unmatched"));
    setText("[data-model-values]",fields.join(" · "));
    setText("[data-model-weather]",forecast);
    const d=attrs.display;
    const percent=id=>{
      if(/\.battery_min_soc$/.test(id))return "—";
      const value=modelReading(this._hass.states,id,"%");
      return value==null?"—":value.toLocaleString(locale)+"%";
    };
    setText("[data-model-battery]",view&&d?.version===1&&d.soc!==d.reserve?
      "SOC "+percent(d.soc)+" · "+this._model("backup")+" "+percent(d.reserve):"");
    setText("[data-model-status]",outputs?.morning===true?
      this._tr("Morning Discharge")+" · ON":modelDetail(view,lang)||(detail ? label+" · "+detail : label));
    setText("[data-model-target]",active ? target_w.toLocaleString(locale)+" W" : "");
    const difference=this._hass.user?.is_admin===true && active && Number.isFinite(gain) ?
      gain.toLocaleString(locale,{style:"currency",currency:"ILS"}) : "";
    setText("[data-model-gain]",difference ? this._model("gain")+" · "+difference : "");
    setText("[data-model-help]",this._model("help"));
    const flags=values=>values.map(v=>typeof v==="boolean"?(v?"ON":"OFF"):"—").join(" / ");
    setText("[data-master]",view?(on?"ON":"OFF"):"—");
    setText("[data-policy]",this._managed?this._model("decisions")+" · "+
      (outputs&&Object.values(outputs).some(v=>typeof v==="boolean")?
        flags([outputs.grid,outputs.night,outputs.morning]):this._model("unverified")):"");
    setText("[data-saved]",this._managed?this._model("saved")+" · "+
      flags([policy.manual_grid,policy.manual_night,policy.manual_morning]):"");
    const goal=this.shadowRoot.querySelector('[data-entity="number.sem_export_target"]');
    if(goal){
      const manual=this._hass.states[goal.dataset.entity],wasDisabled=goal.disabled;
      goal.disabled=this._ownerMode!=="manual"||!manual||manual.attributes?.restored===true||
        ["unknown","unavailable"].includes(manual.state);
      // The HA number stores manual intent. Never substitute it for a missing
      // Solar decision, or allow a draft begun before takeover to win.
      if(goal.disabled){
        if(this._editing===goal.dataset.entity)this._editing=null;
        const value=this._managed&&active?String(target_w):"";
        if(goal.value!==value)goal.value=value;
      }else if(wasDisabled){
        // WebKit can keep the disabled field focused and skip the ordinary
        // editor refresh. Restore the saved target before accepting edits.
        goal.value=manual.state;
      }
      setText("[data-target-label]",this._ownerMode==="manual"?this._model("base"):this._tr("Export Target SP"));
      setText("[data-target-help]",this._model(this._managed?(active?"solarTarget":"noTarget"):
        goal.disabled?"unknown":"baseHelp"));
    }
    const ramp=this._managed && active && Number.isFinite(attrs.display?.ramp_w_min)
      ?attrs.display.ramp_w_min:0;
    for(const id of ["number.sem_charge_gain","number.sem_delay"]){
      const field=this.shadowRoot.querySelector('[data-entity="'+id+'"]');
      if(field)field.closest("label").style.display=ramp?"none":"";
    }
    setText("[data-band-help]",ramp?this._model("chargeRamp")+" · "+ramp+" W/min · ±75 W max":
      this._managed?this._model("solarBand"):
      this._tr("Допустимое отклонение от Export Target в обе стороны. Пока экспорт в этом диапазоне, зарядка не изменяется."));
    let notice=this._managed?"owner":on?"blocked":"setting";
    if(state==="off" && (status==="restoring" || status==="error"))notice="recovering";
    else if(state==="off" && this._hass.user?.is_admin!==true)notice="admin";
    setText("[data-model-notice]",this._managed?
      this._model("owner")+" · "+this._model("returnManual"):
      this._ownerMode==="unknown"?this._model("unknown"):this._model(notice));
    // Never keep an expired target on screen if HA stops publishing updates.
    const expiry=outputs&&Object.hasOwn(policy,"outputs")?
      Math.min(view.deadline,policy.expires,policy.outputs_until??Infinity):view?.deadline??null;
    if(this.isConnected && expiry!==this._modelExpiry){
      clearTimeout(this._modelTimer);
      this._modelExpiry=expiry;
      if(expiry)this._modelTimer=setTimeout(()=>{
        this._modelExpiry=null;
        this.updateLive();
      },Math.min(1800000,expiry*1000-Date.now()+1));
    }
  }
  updateLive(){
    if(!this._hass)return;
    // A reloaded JS module can inherit mounted markup from an older card.
    if(!this._pendingSwitches || !this.shadowRoot.querySelector("[data-model-status]")||
       (this.shadowRoot.querySelector(".mode-switch")&&!this.shadowRoot.querySelector("[data-target-label]"))){this.render();return;}
    const root=this.shadowRoot;
    const exportId=this._config.export_entity||"sensor.export_power";
    const chargeId=this._config.charge_entity||"number.battery_max_charge_power";
    const setText=(selector,text)=>{
      const node=root.querySelector(selector);
      if(node && node.textContent!==text)node.textContent=text;
    };
    setText('[data-stat="export"] b',this._fmt(exportId)+" W");
    setText('[data-stat="charge"] b',this._fmt(chargeId)+" W");
    setText('[data-stat="import"] b',this._fmt("sensor.import_power")+" W");
    setText('[data-stat="discharge"] b',this._fmt("number.battery_max_discharge_power")+" W");
    setText("[data-import-step]",this._fmt("sensor.sem_import_discharge_step")+" W");
    setText("[data-import-status]",this._status(this._value("sensor.sem_import_status")));
    setText("[data-grid-status]",this._status(this._value("sensor.sem_manager_status")));
    this._syncModel(setText);
    const modeStatus=(key,entity)=>{
      const raw=this._value(entity);
      if(this._ownerMode==="unknown")return this._tr("Unavailable");
      if(!this._managed||String(raw).startsWith("ERROR:"))return this._status(raw);
      if(raw==="Solar · stopping")return this._model("stopping");
      if(raw==="Solar · checking")return this._model("checkingMode");
      const output=this._outputs?.[key];
      return typeof output==="boolean"?(output?"ON":"OFF"):this._model("unverified");
    };
    setText("[data-morning-status]",this._tr("Morning Discharge")+" · "+modeStatus("morning","sensor.sem_morning_discharge_status"));
    setText("[data-tariff-status]",this._tr("Night Tariff")+" · "+modeStatus("night","sensor.sem_night_tariff_status"));
    setText("[data-tariff-help]",this._managed?this._model("nightHelp"):
      this._tr("During discount: Self-Consumption (no battery discharge). Outside: Self-Consumption (max battery discharge)."));
    root.querySelectorAll("[data-switch]").forEach(btn=>this._syncModeSwitch(btn));
    root.querySelectorAll("[data-day]").forEach(btn=>{const state=this._hass.states[btn.dataset.day];btn.classList.toggle("on",state?.state==="on");btn.disabled=!state || state.state==="unavailable" || state.state==="unknown";});
    // Refresh non-edited SP values without destroying or replacing any controls.
    root.querySelectorAll("[data-entity]").forEach(el=>{
      if(el.disabled&&el.dataset.entity==="number.sem_export_target")return;
      if(el===root.activeElement || this._editing===el.dataset.entity)return;
      const state=this._hass.states[el.dataset.entity];
      if(!state)return;
      const num=Number(state.state);
      const value=Number.isFinite(num)?String(Math.round(num)):state.state;
      if(el.value!==value)el.value=value;
    });
    root.querySelectorAll("[data-time]").forEach(timeInput=>{
      const time=this._value(timeInput.dataset.time).slice(0,5);
      const pending=this._pendingTimeValue;
      if(pending && pending.entityId===timeInput.dataset.time && pending.value===time)
        this._pendingTimeValue=null;
      const waitForThis=pending && pending.entityId===timeInput.dataset.time;
      if(!this._timePickerEngaged && !waitForThis && timeInput!==root.activeElement
         && /^\d{2}:\d{2}$/.test(time) && timeInput.value!==time)timeInput.value=time;
    });
  }
  render(){
    if(!this._hass)return;
    const days=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
    const importSettings=[
      [this._tr("Import Target SP"),"number.sem_import_target","W",this._tr("Desired grid import power.")],
      [this._tr("Import Dead Band"),"number.sem_import_dead_band","W",this._tr("Allowed deviation around the target.")],
      [this._tr("Import Delay Time"),"number.sem_import_delay","s",this._tr("Continuous deviation before adjusting discharge.")]
    ];
    const settings=[
      [this._model("base"),"number.sem_export_target","W",this._model("baseHelp")],
      [this._tr("Export Dead Band"),"number.sem_dead_band","W",""],
      [this._tr("Export Delay Time"),"number.sem_delay","s",this._tr("Сколько секунд отклонение должно непрерывно оставаться за пределами Dead Band до одного шага регулировки.")],
      [this._tr("Charge Gain SP"),"number.sem_charge_gain","W",this._tr("На сколько ватт увеличивать или уменьшать лимит зарядки после истечения таймера.")],
      [this._tr("Empty SOC SP"),"number.sem_empty_soc","%",this._tr("Утром принудительная разрядка запускается, только если фактический SOC выше этого порога и резерва батареи.")],
      [this._tr("Battery Forced Discharge Power"),"number.sem_discharge_power","W",this._tr("Лимит мощности принудительной разрядки. Изменения во время активной разрядки сразу отправляются инвертору.")]
    ];
    this._pendingSwitches ??= new Set();
    const modeHeader=(key,id)=>`<div class="line mode-line">
      <div class="mode-info">
        <strong>${this._tr(key)}</strong>
        <small id="${id}-note" data-mode-note></small>
      </div>
      <button type="button" class="mode-switch" role="switch" dir="ltr" data-switch="${id}"
              aria-label="${this._tr(key)}" aria-checked="false" disabled><span class="track" aria-hidden="true"></span></button>
    </div>`;
    const charging=this._config.charge_entity||"number.battery_max_charge_power";
    const exportId=this._config.export_entity||"sensor.export_power";
    const input=(label,id,unit,description)=>{
      const obj=this._hass.states[id];
      const target=id==="number.sem_export_target";
      const help=target?"data-target-help":id==="number.sem_dead_band"?"data-band-help":"";
      return `<label class="setting"><span class="settingText"><strong ${target?"data-target-label":""}>${label}</strong><small class="help" ${help}>${description}</small></span><div class="edit"><input data-entity="${id}" type="number" placeholder="—" inputmode="decimal" min="${obj?.attributes.min??0}" max="${obj?.attributes.max??100000}" step="${obj?.attributes.step??1}" value="${obj && Number.isFinite(Number(obj.state)) ? Math.round(Number(obj.state)) : (obj?.state??'')}" ${obj?"":"disabled"} /><small>${unit}</small></div></label>`;
    };
    this.shadowRoot.innerHTML=`<style>\n      .settingText{display:flex;flex-direction:column;gap:3px;flex:1;min-width:0}.settingText strong{font-weight:500}.settingText .help{display:block;line-height:1.35;color:var(--secondary-text-color);font-size:11px;max-width:330px}
      *{box-sizing:border-box}ha-card{padding:16px;border-radius:16px;color:var(--primary-text-color)}
      .title{font-size:20px;font-weight:700}.muted{font-size:12px;color:var(--secondary-text-color)}
      .line,.setting,.edit,.stats{display:flex;align-items:center;justify-content:space-between;gap:12px}
      .section{border-top:1px solid var(--divider-color);padding-top:14px;margin-top:14px}
      .setting{margin:10px 0;font-size:13px}.edit{gap:6px}input{width:112px;min-width:0;padding:9px 8px;border:1px solid var(--divider-color);border-radius:9px;background:var(--card-background-color);color:var(--primary-text-color);font:inherit;font-size:14px}
      input[type=time]{width:120px}small{min-width:18px;color:var(--secondary-text-color)}
      button{background:var(--secondary-background-color);border:1px solid var(--divider-color);color:var(--primary-text-color);border-radius:9px;padding:9px 12px;cursor:pointer}
      button.on{background:var(--success-color,#388e3c);color:white}
      button:disabled{opacity:.5}
      .mode-switch{position:relative;appearance:none;flex:0 0 114px;height:44px;padding:0;border:0;border-radius:22px;
        background:transparent;touch-action:manipulation;--stop:var(--secondary-text-color,#626e7d)}
      .mode-switch[data-switch="switch.sem_import_control"]{flex-basis:96px}
      .mode-switch::before{content:"";position:absolute;inset:4px 0;border-radius:20px;
        background:radial-gradient(circle at 27px 50%,var(--stop) 2px,transparent 2.6px),
          radial-gradient(circle at calc(100% - 27px) 50%,var(--stop) 2px,transparent 2.6px),
          radial-gradient(circle,var(--stop) 2px,transparent 2.6px) var(--secondary-background-color,#eaedf1);
        box-shadow:inset 0 0 0 1px var(--divider-color,#d6dce3)}
      .mode-switch[data-switch="switch.sem_import_control"]::before{background-size:100% 100%,100% 100%,0 0}
      .mode-switch:focus-visible{outline:2px solid var(--primary-color,#0378b0);outline-offset:2px}
      .mode-switch:disabled{opacity:1;cursor:wait}
      .mode-info{min-width:0;flex:1}.mode-info strong{display:block}
      [data-mode-note]{font-size:12px}
      [data-entity="number.sem_export_target"]:disabled::-webkit-inner-spin-button,
      [data-entity="number.sem_export_target"]:disabled::-webkit-outer-spin-button{-webkit-appearance:none;margin:0}
      [data-entity="number.sem_export_target"]:disabled{appearance:textfield;opacity:1;font-weight:600;cursor:default;
        color:var(--primary-text-color,inherit);-webkit-text-fill-color:currentColor;
        background:var(--secondary-background-color,#eff6ff);border-color:transparent;font-variant-numeric:tabular-nums}
      .mode-switch .track{position:absolute;left:3px;top:7px;width:48px;height:30px;border-radius:16px;
        background:#616161;color:#fff;font:700 12px/30px var(--primary-font-family,Arial,sans-serif);
        text-align:center;box-shadow:0 1px 2px #0002;transition:left .16s ease,background-color .16s ease}
      .mode-switch[data-position="ON"] .track{left:calc(100% - 51px);background:#187442}
      .mode-switch[data-position="AUTO"]{cursor:default}
      .mode-switch[data-position="AUTO"] .track{left:calc(50% - 24px);background:#075f9e}
      [data-mode=paused] .mode-switch .track{background:#925500}
      [data-mode=paused] [data-mode-note]{font-weight:600;color:var(--primary-text-color,inherit)}
      .mode-switch[data-unavailable]{cursor:not-allowed}
      .mode-switch[data-unavailable]::before{background:var(--secondary-background-color,#eaedf1)}
      .mode-switch[data-unavailable] .track{left:0;width:100%;background:transparent;box-shadow:none;color:var(--stop)}
      @media(prefers-reduced-motion:reduce){.mode-switch .track{transition:none}}
      .stats{margin-top:14px}.stat{flex:1;background:var(--secondary-background-color);padding:12px;border-radius:10px;cursor:pointer}.stat b{display:block;font-size:19px;margin-top:5px}
      .status{margin-top:10px;padding:10px;background:var(--secondary-background-color);border-radius:9px;font-size:12px}
      .live-values{font-size:14px;margin-block:6px;font-variant-numeric:tabular-nums}
      button,input{min-height:44px}button{min-width:44px}
      .model{padding:4px 12px 10px;background:var(--secondary-background-color);border-radius:10px;overflow-wrap:anywhere}
      .model .line{gap:8px;font-size:15px}.model strong,.settingText{overflow-wrap:anywhere}
      .model-state{display:flex;gap:4px 10px;align-items:baseline;justify-content:space-between;flex-wrap:wrap;font-size:13px;font-weight:600}
      [data-model-target]{font-size:16px;white-space:nowrap;font-variant-numeric:tabular-nums}
      [data-model-target]:empty,[data-model-gain]:empty{display:none}
      .model .muted{line-height:1.4;margin-top:4px}
      .model summary{display:flex;align-items:center;gap:9px;cursor:pointer;min-height:44px;font-size:13px;list-style:none}
      .model summary::-webkit-details-marker{display:none}
      .model summary::before{content:"";width:6px;height:6px;border-inline-end:1.5px solid;border-bottom:1.5px solid;transform:rotate(45deg);margin-bottom:4px}
      .model summary:dir(rtl)::before{transform:rotate(-45deg)}
      .model details[open]{padding-bottom:6px}.model details[open] summary::before{scale:1 -1;margin:4px 0 0}
      @media(max-width:430px){.setting{align-items:flex-start}.setting span{max-width:54%}input{width:96px}.settingText .help{font-size:12px}.stats{gap:7px}.stat{padding:9px}.stat b{font-size:16px}}
      ha-card{display:block;font-family:var(--primary-font-family,Arial,sans-serif);line-height:1.4;overflow-wrap:anywhere}
      .model{border:1px solid var(--divider-color,#ddd);padding:8px 12px}
      .model .line{min-height:44px}
      [data-model-status]{font-weight:650;color:var(--primary-color,inherit)}
      .stat{min-width:0}
      .live-values{line-height:1.6}
      @media(min-width:850px){.model{display:grid;grid-template-columns:1fr 1fr;column-gap:24px}
        .model .line,.model details,.model [data-model-notice]{grid-column:1/-1}}
    </style><ha-card>
      <div class="header"><div class="title">Sungrow Energy Manager</div><div class="muted">SEM v${CARD_VERSION} · ${this._tr("Grid & Battery Control")}</div></div>
      <div class="stats"><div class="stat" data-stat="export" data-more="${exportId}"><span class="muted">${this._tr("Grid Export")}</span><b>${this._fmt(exportId)} W</b></div><div class="stat" data-stat="charge" data-more="sensor.sungrow_pid_charge_history"><span class="muted">${this._tr("Battery Charge SP")}</span><b>${this._fmt(charging)} W</b></div></div>
      <div class="section model">
        <div class="line"><strong>${this._model("title")}</strong><bdi data-master aria-live="polite"></bdi></div>
        <div class="muted" data-policy></div><div class="muted" data-saved></div>
        <div class="model-state" role="status" aria-atomic="true"><span data-model-status></span><bdi dir="ltr" data-model-target></bdi></div>
        <div class="live-values" data-model-values></div>
        <div class="muted" data-model-weather></div>
        <div class="muted" data-model-battery></div>
        <div class="muted" data-model-gain></div>
        <div id="model-notice" class="muted" data-model-notice></div>
        <details><summary>${this._model("how")}</summary>
          <div class="muted" data-model-help></div>
        </details>
      </div>
      <div class="section grid-target">${modeHeader("Grid Target","switch.sem_grid_target")}
      ${settings.slice(0,4).map(i=>input(...i)).join("")}
      <div class="status" data-grid-status>${this._value("sensor.sem_manager_status")}</div></div>
      <div class="section">${modeHeader("Import Control","switch.sem_import_control")}
      <div class="stats"><div class="stat" data-stat="import" data-more="sensor.import_power"><span class="muted">${this._tr("Grid Import")}</span><b>${this._fmt("sensor.import_power")} W</b></div><div class="stat" data-stat="discharge" data-more="number.battery_max_discharge_power"><span class="muted">${this._tr("Discharge limit")}</span><b>${this._fmt("number.battery_max_discharge_power")} W</b></div></div>
      ${importSettings.map(i=>input(...i)).join("")}
      <div class="setting"><span>${this._tr("Discharge Step")}</span><strong data-import-step>—</strong></div>
      <div class="status" data-import-status>${this._status(this._value("sensor.sem_import_status"))}</div></div>
      <div class="section">${modeHeader("Battery Morning Discharge","switch.sem_morning_discharge")}
      <label class="setting"><span>${this._tr("Start Time")}</span><div class="edit"><input type="time" data-time="time.sem_morning_start" value="${this._value("time.sem_morning_start").slice(0,5)}"></div></label>
      ${settings.slice(4).map(i=>input(...i)).join("")}
      <div class="muted">${this._tr("Stop SOC: Battery Reserved SoC for Backup (selected in integration options)")}</div><div class="status" data-morning-status>Morning Discharge: ${this._status(this._value("sensor.sem_morning_discharge_status"))}</div></div>
      <div class="section">${modeHeader("Night Tariff Mode","switch.sem_night_tariff")}
      <div class="muted" style="margin-top:8px">${this._tr("Discounted starting nights")} · Home Assistant</div>
      <div class="days" style="display:flex;gap:5px;flex-wrap:wrap;margin-top:8px">${days.map(day=>`<button data-day="switch.sem_discount_${day.toLowerCase()}" class="${this._value("switch.sem_discount_"+day.toLowerCase())==="on"?"on":""}">${this._tr(day)}</button>`).join("")}</div>
      <label class="setting"><span>${this._tr("Discount Start")}</span><div class="edit"><input type="time" data-time="time.sem_tariff_start" value="${this._value("time.sem_tariff_start").slice(0,5)}"></div></label>
      <label class="setting"><span>${this._tr("Discount End")}</span><div class="edit"><input type="time" data-time="time.sem_tariff_end" value="${this._value("time.sem_tariff_end").slice(0,5)}"></div></label>
      <div class="muted" data-tariff-help></div>
      <div class="status" data-tariff-status>Night Tariff: ${this._status(this._value("sensor.sem_night_tariff_status"))}</div>
      <div class="muted">${this._tr("Configure the no-battery-discharge scene in the integration options. Verify the scene really blocks battery discharge.")}</div></div>
    </ha-card>`;
    this.shadowRoot.querySelectorAll("[data-switch]").forEach(btn=>btn.onclick=async()=>{
      const key=btn.dataset.switch;
      if(btn.disabled||key===SEM_MODEL_SWITCH||!btn.isConnected||!this._canEdit(key))return;
      const entityId=key;
      const state=this._value(entityId);
      if(this._pendingSwitches.has(key) || (state!=="on" && state!=="off"))return;
      this._pendingSwitches.add(key);
      this._syncModeSwitch(btn);
      try{await this._send("switch",state==="on"?"turn_off":"turn_on",{entity_id:entityId});}
      catch(e){
        console.error("SEM switch error",e);
        if(entityId==="switch.sem_night_tariff" && /no-battery-discharge scene/i.test(String(e.message))){
          const note=this.shadowRoot.querySelector("[data-tariff-status]");
          const lang=(this._hass?.language||"en").split("-")[0];
          if(note)note.textContent=lang==="ru"?"Ночной тариф не включён: выберите сцену «Self-Consumption Mode (no battery discharge)» в настройках интеграции.":lang==="he"?"תעריף הלילה לא הופעל: בחר סצנה Self-Consumption Mode (no battery discharge) בהגדרות האינטגרציה.":"Night tariff was not enabled: select the Self-Consumption Mode (no battery discharge) scene in integration settings.";
        }else alert("SEM: "+e.message);
      }finally{
        this._pendingSwitches.delete(key);
        // A language/config change can replace the button during the service call.
        const current=this.shadowRoot.querySelector(`[data-switch="${key}"]`);
        if(current)this._syncModeSwitch(current);
      }
    });
    this.shadowRoot.querySelectorAll("[data-day]").forEach(btn=>btn.onclick=async()=>{
      const entityId=btn.dataset.day;
      if(!this._hass.states[entityId])return;
      btn.disabled=true;
      try{await this._send("switch",this._value(entityId)==="on"?"turn_off":"turn_on",{entity_id:entityId});}
      catch(e){console.error("SEM discount day error",e);alert("SEM: "+e.message);}
      finally{btn.disabled=false;this.updateLive();}
    });
    this.shadowRoot.querySelectorAll("[data-entity]").forEach(el=>{
      el.onfocus=()=>{this._editing=el.dataset.entity;};
      el.onblur=()=>{this._editing=null;};
      el.onchange=async()=>{
        if(el.disabled||!el.isConnected||!this._canEdit(el.dataset.entity)){
          this._editing=null;
          this.updateLive();
          return;
        }
        try{await this._send("number","set_value",{entity_id:el.dataset.entity,value:Number(el.value)});}
        catch(e){console.error("SEM set value error",e);alert("SEM: "+e.message);}
        finally{this._editing=null;this.updateLive();}
      };
    });
    this.shadowRoot.querySelectorAll("[data-time]").forEach(el=>{
      // The native time picker can temporarily blur the input while its popup
      // is still open. Keep the node and its draft value intact in that case.
      el.onpointerdown=()=>{this._timePickerEngaged=true;};
      el.onfocus=()=>{this._timePickerEngaged=true;this._editing="time";};
      el.onblur=()=>{this._editing=null;};
      el.onchange=async()=>{
        this._timePickerEngaged=true;
        const newTime=el.value;
        try{
          if(/^\d{2}:\d{2}$/.test(newTime)){
            this._pendingTimeValue={entityId:el.dataset.time,value:newTime};
            await this._send("time","set_value",{entity_id:el.dataset.time,time:newTime+":00"});
          }
        }catch(e){
          this._pendingTimeValue=null;
          console.error("SEM time update error",e);
          alert("SEM: "+e.message);
        }
        finally{this._editing=null;this._timePickerEngaged=false;this.updateLive();}
      };
    });
    // Clicking elsewhere inside the card releases a dismissed native picker,
    // without requiring the browser to fire a blur/change event.
    if(!this._pickerDismissListenerAdded){
      this.shadowRoot.addEventListener("pointerdown",e=>{
        if(!e.target || !e.target.matches || !e.target.matches("[data-time]")){
          this._timePickerEngaged=false;
        }
      });
      this._pickerDismissListenerAdded=true;
    }
    this.updateLive();
    this.shadowRoot.querySelectorAll("[data-more]").forEach(el=>el.onclick=()=>this._more(this._hass.states[el.dataset.more]?el.dataset.more:charging));
  }
}
if(customElements.get("sungrow-grid-pid-card")){
 const proto=customElements.get("sungrow-grid-pid-card").prototype;
 for(const key of Object.getOwnPropertyNames(SungrowGridPidCard.prototype)){if(key!=="constructor")Object.defineProperty(proto,key,Object.getOwnPropertyDescriptor(SungrowGridPidCard.prototype,key));}
}else customElements.define("sungrow-grid-pid-card",SungrowGridPidCard);
window.customCards=window.customCards||[];
if(!window.customCards.some(c=>c.type==="sungrow-grid-pid-card"))window.customCards.push({type:"sungrow-grid-pid-card",name:"Sungrow Energy Manager",description:"Stepped export control and scheduled morning battery discharge",preview:false});
