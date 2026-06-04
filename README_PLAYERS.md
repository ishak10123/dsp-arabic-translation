# تعريب لعبة Dyson Sphere Program | Dyson Sphere Program Arabic Translation

مرحباً بك! هذا المجلد يحتوي على ملفات التعريب الخاصة بلعبة **Dyson Sphere Program** بالإضافة إلى أداة تثبيت تلقائية وسهلة الاستخدام.

---

## 📥 طريقة التثبيت (Installation)

لتثبيت التعريب تلقائياً في ملفات اللعبة الخاصة بك، اتبع الخطوات البسيطة التالية:

1. **فك الضغط** عن الملف الذي قمت بتحميله وضعه في أي مكان على جهازك.
2. انقر نقراً مزدوجاً (Double-click) على الملف **`2_inject.bat`**.
3. ستفتح لك نافذة سطر الأوامر (Command Prompt):
   - ستعمل الأداة تلقائياً على **البحث عن مسار تثبيت اللعبة** في جهازك (عبر Steam أو المسارات الافتراضية).
   - إذا لم يتم العثور على اللعبة تلقائياً، ستطلب منك الأداة إدخال مسار مجلد اللعبة يدوياً (مثال: `C:\SteamLibrary\steamapps\common\Dyson Sphere Program`).
   - اختر الخيار **`1`** لتثبيت التعريب (Inject Translations).
4. **شغّل اللعبة!** ستعمل اللعبة باللغة العربية مباشرة (حيث يتم استبدال اللغة الفرنسية باللغة العربية).

> [!NOTE]
> تقوم الأداة تلقائياً بأخذ نسخة احتياطية من ملفات اللعبة الأصلية قبل التعديل عليها، لضمان إمكانية استعادتها في أي وقت.

---

## 🔄 طريقة إزالة التعريب واستعادة اللعبة الأصلية (Uninstall / Revert)

إذا كنت ترغب في حذف التعريب والعودة إلى النسخة الأصلية للعبة:

1. انقر نقراً مزدوجاً على الملف **`2_inject.bat`**.
2. اختر الخيار **`2`** (Revert / Restore original game files).
3. ستقوم الأداة بحذف ملفات التعريب واستعادة الملفات الأصلية التي تم حفظها احتياطياً بشكل كامل.

---

## 🛠️ الدعم والتحكم اليدوي (Manual / Non-Windows Users)

إذا كنت تستخدم نظام تشغيل آخر (مثل Linux/Steam Deck) أو تفضل تشغيل الأداة عبر سطر الأوامر:
1. افتح الطرفية (Terminal) في مجلد التعريب.
2. نفّذ الأمر التالي لتثبيت التعريب:
   ```bash
   python inject_translations.py
   ```
3. اختر الخيار **`1`** للتثبيت أو **`2`** للإزالة.

---

## 💖 شكر وتقدير
نتمنى لك تجربة ممتعة في بناء دايسون سفير باللغة العربية! إذا واجهتك أي مشكلة، فلا تتردد في فتح Issue في مستودع GitHub الخاص بنا.

---

# English Instructions

Welcome! This package contains the Arabic translation files for **Dyson Sphere Program** along with an easy-to-use automatic installer.

## 📥 Installation

1. **Extract** the downloaded zip file anywhere on your computer.
2. Double-click the file **`2_inject.bat`**.
3. In the command prompt window:
   - The tool will automatically locate your game path. If not found, it will ask you to enter it manually.
   - Enter **`1`** to inject the Arabic translation.
4. **Launch the game!** The game will run in Arabic (it registers Arabic under the French language code `1036`).

## 🔄 Revert to Vanilla Game

1. Double-click **`2_inject.bat`**.
2. Enter **`2`** to revert and restore the original vanilla files.
