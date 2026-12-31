## Русский

В SEM вместо второго тумблера видны владелец, подтверждённые решения и сохранённые ручные режимы. Управление включается администратором в **Solar → Оптимизация**. Экспорт, ночь и утро принимают решения Solar. Переключатель импорта, допуски и задержки остаются ручными.

Обновите через HACS обе интеграции до Solar Yield Forecast 1.25.0 и Sungrow Energy Manager 4.8.0 и перезапустите Home Assistant. **ON** разрешает автоматические действия при проверенном плане. **OFF** возвращает сохранённые ручные режимы. Настройки тарифа, допустимого экспорта, мощности разряда и резерва сохраняются. При нулевом разрешённом экспорте или неподтверждённом точном восстановлении лимита зарядки новые команды модели заблокированы.

## English

SEM displays ownership, confirmed decisions and saved manual modes. The administrator switch lives in **Solar → Optimization**. Solar supplies export, night and morning decisions. The import switch, dead bands, delays and protections stay independent.

Update both integrations through HACS to Solar Yield Forecast 1.25.0 and Sungrow Energy Manager 4.8.0 and restart Home Assistant. **ON** authorizes verified automatic decisions. **OFF** restores manual preferences. The tariff, approved export limit, discharge power and backup reserve are preserved. Zero permitted export or an unverified exact charge-limit restore blocks new model commands.

## עברית

ב־SEM מוצגים הגורם השולט, החלטות מאומתות והמצבים הידניים השמורים. מתג המנהל נמצא במסך **Solar ← מיטוב**. המודל מספק החלטות ליצוא, ללילה ולבוקר. מתג היבוא, טווחי הסטייה, ההשהיות וההגנות נשארים ידניים.

עדכנו דרך HACS לגרסאות Solar Yield Forecast 1.25.0 ו־Sungrow Energy Manager 4.8.0 והפעילו מחדש את Home Assistant. מצב **ON** מתיר החלטות אוטומטיות מאומתות. **OFF** מחזיר את המצבים הידניים השמורים. התעריף, מגבלת היצוא, הספק הפריקה והעתודה נשמרים. מגבלת יצוא מאושרת אפס או שחזור לא מאומת של מגבלת הטעינה חוסמים פקודות חדשות מהמודל.
