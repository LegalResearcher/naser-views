# Naser Views

يسحب منشورات قناة `@muen2025` ويرسل طلبات المشاهدات للروابط المؤهلة في الطابور عبر نموذج الموقع باستخدام Playwright.

## الإعداد
أضف أسرار الحسابات الثلاثة من Settings > Secrets and variables > Actions:
- الحساب 1: `SITE_USERNAME_1` و`SITE_PASSWORD_1`
- الحساب 2: `SITE_USERNAME_2` و`SITE_PASSWORD_2`
- الحساب 3: `SITE_USERNAME_3` و`SITE_PASSWORD_3`

التشغيل الرئيسي يتم دوريًا من Supabase، ويمكن تشغيله يدويًا من Actions > Naser Views Standalone > Run workflow.
إعادة محاولة رابط محدد: Actions > Naser Views - Manual Link Retry > Run workflow.

## كيف يعمل
- يعالج كل رابط جديد 4 مرات بفاصل ساعة، وفي كل مرة بحساب واحد. المرات الثلاث الأولى بحسابات مختلفة.
- مواعيد المرات محفوظة في `state/schedule.json`، وسجل الروابط في `state/processed_links.txt`.
- المحاولة الفاشلة لا تعاد، وتبقى المرات التالية في مواعيدها.
- الإعادة اليدوية تنفذ الرابط المحدد مرة واحدة بحساب بالتناوب.

## تصفير الحالة
لحذف الحالة والبدء من جديد، احذف محتويات `state/` مع الانتباه إلى إعادة الخصم، ثم أبقِ `.gitkeep` فقط.
