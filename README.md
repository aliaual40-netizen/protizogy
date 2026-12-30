# Protizogy

বাংলাদেশের সরকারি ও ব্যাংক চাকরির নতুন বিজ্ঞপ্তি, পরীক্ষার তারিখ, অ্যাডমিট কার্ড ও রেজাল্টের আপডেটের ওয়েবসাইট।
ডিজাইন: Design 1 — হালকা সবুজ-সাদা নিউজ/ব্লগ স্টাইল।

## GitHub Pages-এ ডিপ্লয়

1. GitHub-এ `protizogy` নামে একটি public repository বানান।
2. এই ফোল্ডারের সব ফাইল repository-তে upload/push করুন (`index.html`, `.github/workflows/deploy.yml`, এই README)।
3. Repository-র **Settings → Pages**-এ গিয়ে Source হিসেবে **GitHub Actions** বেছে নিন।
4. `main` branch-এ push হলেই `.github/workflows/deploy.yml` নিজে নিজে সাইট ডিপ্লয় করবে।
5. সাইটের ঠিকানা হবে: `https://<github-username>.github.io/protizogy/`

Custom GitHub Actions workflow ব্যবহার করায় GitHub Pages-এর ঘণ্টায় ১০ বিল্ডের soft limit প্রযোজ্য নয়, তাই অটোমেশনে বারবার পোস্ট/আপডেট ডিপ্লয় করা যাবে।

## অটোমেশন পরিকল্পনা

- নিয়মিত Alljobs by Teletalk চেক করা হবে (নতুন বিজ্ঞপ্তি + General Notice)।
- নতুন বিজ্ঞপ্তি পেলে ব্লগ আকারে পোস্ট যোগ হবে; একই চাকরির পরীক্ষার তারিখ, অ্যাডমিট কার্ড ও রেজাল্ট এলে ওই পোস্টেই আপডেট হবে।
- Admit Card/Result পেজের ওপর শুধু ভরসা না করে General Notice পড়ে ক্যাটাগরি আলাদা করা হবে।
- প্রতিটি পোস্টে অফিসিয়াল আবেদন/নোটিশের লিংক থাকবে; আবেদনের আগে অফিসিয়াল বিজ্ঞপ্তি যাচাই করতে বলা হবে।

## অটোমেশন (চালু)

- `.github/workflows/update.yml` প্রতি আধা ঘণ্টায় (cron `7,37 * * * *`) নিজে নিজে চলে; Actions ট্যাব থেকে **Run workflow** দিয়েও হাতে চালানো যায়।
- `scripts/update_jobs.py` (শুধু Python stdlib) Alljobs by Teletalk-এর নিজের ওয়েবসাইট যে public JSON API ব্যবহার করে (`/api/v1/govt-jobs/...`, `/api/v1/notices/list`) সেখান থেকে নতুন সরকারি চাকরির বিজ্ঞপ্তি আর General Notice আনে। নোটিশগুলো কীওয়ার্ড দিয়ে পরীক্ষার তারিখ / অ্যাডমিট কার্ড / রেজাল্ট / বিজ্ঞপ্তি ক্যাটাগরিতে ভাগ হয়।
- নতুন পোস্ট `data/posts.json`-এ যোগ হয় (ডুপ্লিকেট বাদ, নতুন আগে, সর্বোচ্চ ২০০টি)। ডেটা বদলালে workflow নিজেই commit+push করে একই run-এ GitHub Pages-এ ডিপ্লয় করে।
- Alljobs থেকে ডেটা আনতে ব্যর্থ হলে স্ক্রিপ্ট error দিয়ে থামে এবং পুরনো `data/posts.json` অক্ষত থাকে — সাইট কখনো খালি হয় না।
- হোমপেজ (`index.html`) লোডের সময় `data/posts.json` পড়ে; ফাইল না পেলে ভেতরে থাকা নমুনা পোস্ট দেখায়।
- লোকালি পরীক্ষা: `python3 scripts/update_jobs.py`
