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
