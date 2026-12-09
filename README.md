# 🚀 LinkedIn Automated Content Pipeline | نظام النشر التلقائي على لينكدإن

An automated, Docker-ready pipeline that generates technical LinkedIn posts (GIS, Linux, Docker, Full-Stack) using **Google Gemini API** and publishes them automatically via the **LinkedIn REST API**, paired with a lightweight **Flask Web UI** for managing topics.

بايبلاين أوتوماتيك بالكامل جاهز يشتغل على Docker 24/7؛ بيولّد بوستات تقنية احترافية في مجالات الـ **GIS, Linux, Docker, Full-Stack** باستخدام **Google Gemini API**، وينشرها تلقائيًا على حسابك في **LinkedIn**، ومعاه واجهة ويب خفيفة بـ **Flask** عشان تضيف وتدير أفكار البوستات بسهولة.

---

## ✨ Features | المميزات

* 🤖 **AI-Powered Content Generation:** Generates structured, practical technical posts (Arabic & English) using Gemini models with automatic fallback and retry logic.
  * **توليد محتوى ذكي:** بيكتب بوستات تقنية عملية ومنظمة (بالعربي والإنجليزي) مع نظام تبديل تلقائي بين موديلات Gemini لو حصل ضغط على موديل معين.
* 📤 **Direct LinkedIn Publishing:** Publishes posts directly to your LinkedIn profile via the official REST API (`/rest/posts`) and tracks published URNs to avoid duplicates.
  * **نشر مباشر على LinkedIn:** بيرفع البوست على حسابك الشخصي أوتوماتيك ويسجّل حالته عشان ميتنشرش مرتين.
* 🌐 **Topics Manager Web App:** Clean Flask dashboard (`app.py`) to add, toggle status (`pending`/`drafted`), and delete topics in `topics.json` without editing JSON manually.
  * **واجهة ويب لإدارة الأفكار:** لوحة تحكم بسيطة بـ Flask تقدر تضيف منها مواضيع جديدة أو تعدل حالتها أو تمسحها بضغطة زرار بدل ما تعدل ملف الـ JSON بإيدك.
* 🐳 **Docker & Cron Ready:** Runs continuously on a Linux server with scheduled daily execution and persistent volumes.
  * **جاهز للعمل على Docker:** مصمم يشتغل على سيرفر Linux طول الوقت بجدولة يومية تلقائية وحفظ مستمر للبيانات والسجلات.

---

## 📂 Project Structure | هيكل المشروع

```text
linkedin-pipeline/
├── generate_post.py      # Generates the next pending post via Gemini API | توليد البوست بالذكاء الاصطناعي
├── publish_post.py       # Publishes drafted posts to LinkedIn API | نشر البوست على لينكدإن
├── run_daily.py          # Orchestrates generation + publishing & logs output | تشغيل الخطوتين وتسجيل اللوج
├── app.py                # Flask web interface for managing topics.json | تطبيق الويب لإدارة المواضيع
├── templates/
│   └── index.html        # Web UI template | واجهة صفحة الويب
├── topics.json           # Queue of post ideas and statuses | قائمة الأفكار وحالتها
├── generated_posts.json  # Archive of generated & published posts | أرشيف البوستات المولّدة والمنشورة
├── requirements.txt      # Python dependencies | المكتبات المطلوبة
├── Dockerfile            # Container setup with Cron | إعداد الكونتينر والجدولة
├── docker-compose.yml    # Multi-container / persistent volume config | تشغيل وإدارة الكونتينر
└── .env                  # API keys & secrets (ignored in Git) | المفاتيح السرية (غير مرفوعة على GitHub)