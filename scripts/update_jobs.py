#!/usr/bin/env python3
"""Protizogy automation: pull new circulars + notices from Alljobs by Teletalk.

Alljobs is a JS single-page app (the HTML is an empty shell), so this uses the
same public JSON API its own frontend calls:
  GET /api/v1/govt-jobs/org-list?page=1&limit=10      newest organizations+jobs
  GET /api/v1/govt-jobs/list?orgId=<id>&skipLimit=YES job details (vacancy/deadline)
  GET /api/v1/notices/list?page=1&limit=30            General Notice list

Merges into data/posts.json (newest first, capped). Fail-safe: if any fetch
fails or nothing parses, exits non-zero and leaves posts.json untouched.
Stdlib only. Run: python3 scripts/update_jobs.py
"""
import html
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://alljobs.teletalk.com.bd"
API = BASE + "/api/v1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS_FILE = os.path.join(ROOT, "data", "posts.json")
MAX_POSTS = 200
MAX_ORGS = 6  # detail fetches per run; keeps requests low (8 total)
UA = "ProtizogyBot/1.0 (+https://protizogy.github.io/protizogy/; job updates every 30 minutes)"
DHAKA = timezone(timedelta(hours=6))

BN_MONTHS = ["জানুয়ারি", "ফেব্রুয়ারি", "মার্চ", "এপ্রিল", "মে", "জুন",
             "জুলাই", "আগস্ট", "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"]
BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(str(text or ""))).strip()


def parse_date(value):
    """ISO timestamp -> aware datetime in Dhaka time, or None."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(DHAKA)
    except ValueError:
        return None


def bn_date(dt):
    return f"{dt.day} {BN_MONTHS[dt.month - 1]} {dt.year}".translate(BN_DIGITS)


BN_TO_EN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def vacancy_number(job):
    """Numeric vacancy, or None when unspecified/unparseable."""
    if job.get("vacancy_not_specific"):
        return None
    m = re.search(r"\d+", clean(job.get("vacancy")).translate(BN_TO_EN))
    return int(m.group()) if m else None


def teletalk_url(value):
    """Only https URLs on teletalk.com.bd (apply sites / files) are kept."""
    value = clean(value)
    return value if re.match(r"https://([a-z0-9-]+\.)*teletalk\.com\.bd(/|$)", value) else ""


def badge(org_name, short_name=""):
    if short_name:
        return clean(short_name)[:10]
    m = re.search(r"\(([A-Za-z]{2,10})\)", org_name or "")
    if m:
        return m.group(1)
    words = clean(org_name).split()
    return (words[0][:10] if words else "নোটিশ")


def circular_posts():
    """Newest government job circulars, one post per job."""
    data = fetch_json(f"{API}/govt-jobs/org-list?page=1&limit=10")
    orgs = data.get("govtOrgJobs") or []
    posts = []
    for org in orgs[:MAX_ORGS]:
        details = fetch_json(f"{API}/govt-jobs/list?orgId={org['id']}&skipLimit=YES")
        for job in details.get("govtJobs") or []:
            info = job.get("job_utilities_govtorganization") or org
            org_name = clean(info.get("name_bn") or info.get("name"))
            title_bn = clean(job.get("job_title_bn") or job.get("job_title"))
            # created_at = when the circular appeared; published_date can be a
            # future application-start date, so don't sort by it.
            published = parse_date(job.get("created_at") or job.get("published_date"))
            deadline = parse_date(job.get("deadline_date"))
            meta = [f"পদ: {clean(job.get('job_title'))}"]
            if job.get("vacancy") and not job.get("vacancy_not_specific"):
                meta.append(f"শূন্যপদ: {clean(job['vacancy']).translate(BN_DIGITS)}টি")
            meta.append("আবেদন চলমান")
            start = parse_date(job.get("published_date"))
            posts.append({
                "id": f"job-{job['id']}",
                "cat": "circular",
                "org": badge(org_name, info.get("short_name")),
                "org_name": org_name,
                "post_bn": title_bn,
                "post_en": clean(job.get("job_title")),
                "vacancy": vacancy_number(job),
                "title": f"{org_name} — {title_bn} পদে নিয়োগ",
                "meta": " • ".join(meta),
                "deadline": bn_date(deadline) if deadline else "অফিসিয়াল বিজ্ঞপ্তি দেখুন",
                "deadline_iso": deadline.date().isoformat() if deadline else "",
                "application_start": bn_date(start) if start else "",
                "url": f"{BASE}/jobs/government/{org['id']}?jobId={job['id']}",
                # application_site = the org's Teletalk apply site (real API
                # field). The job API has no circular-PDF field, so pdf_url
                # stays empty for circulars until Alljobs exposes one.
                "apply_url": teletalk_url(job.get("application_site")),
                "pdf_url": "",
                "date": published.date().isoformat() if published else "",
            })
    return posts


KEYWORDS = [
    ("admit", ["admit", "অ্যাডমিট", "প্রবেশপত্র"]),
    ("result", ["result", "রেজাল্ট", "ফলাফল", "উত্তীর্ণ"]),
    ("exam", ["exam", "পরীক্ষা", "সময়সূচি", "স্থগিত", "viva", "মৌখিক", "লিখিত", "ব্যবহারিক"]),
]
DEADLINE_LABEL = {"admit": "অ্যাডমিট দেখুন", "result": "রেজাল্ট দেখুন",
                  "exam": "নোটিশ দেখুন", "circular": "নোটিশ দেখুন"}


def classify(title):
    low = title.lower()
    for cat, words in KEYWORDS:
        if any(w in low for w in words):
            return cat
    return "circular"


def notice_posts():
    """General Notice items classified into exam/admit/result/circular."""
    data = fetch_json(f"{API}/notices/list?page=1&limit=30")
    notices = [n for n in (data.get("notices") or []) if n.get("is_active", True)]
    notices.sort(key=lambda n: n.get("published_at") or "", reverse=True)
    posts = []
    for n in notices[:30]:
        title = clean(n.get("notice_title"))
        if not title:
            continue
        cat = classify(title)
        published = parse_date(n.get("published_at") or n.get("created_at"))
        org_name = clean(n.get("organization_name"))
        meta = (org_name + " • " if org_name else "") + \
            (f"প্রকাশ: {bn_date(published)}" if published else "Alljobs General Notice")
        if cat == "exam":
            meta += " • আসল পরীক্ষার তারিখ নোটিশের ভেতরে"
        # attachment is a relative path; the SPA serves files from /media/.
        att = clean(n.get("attachment")).lstrip("/")
        att_url = teletalk_url(f"{BASE}/media/{att}") if att else ""
        desc = clean(re.sub(r"<[^>]+>", " ", str(n.get("description") or "")))
        posts.append({
            "id": f"notice-{n['id']}",
            "cat": cat,
            "org": badge(org_name),
            "org_name": org_name,
            "title": title,
            "meta": meta,
            "deadline": DEADLINE_LABEL[cat],
            "url": f"{BASE}/general-notices",
            "pdf_url": att_url if att_url.lower().endswith(".pdf") else "",
            "attachment_url": att_url,
            "notice_desc": desc[:300],
            "date": published.date().isoformat() if published else "",
        })
    return posts


def load_existing():
    try:
        with open(POSTS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def key(post):
    return post.get("id") or post.get("url") or post.get("title")


def main():
    try:
        fresh = circular_posts() + notice_posts()
    except Exception as exc:  # network, HTTP, JSON, shape changes
        print(f"ERROR: fetch/parse failed, posts.json left untouched: {exc!r}", file=sys.stderr)
        return 1
    if not fresh:
        print("ERROR: zero items parsed, posts.json left untouched", file=sys.stderr)
        return 1

    merged = {key(p): p for p in load_existing()}
    new_count = sum(1 for p in fresh if key(p) not in merged)
    merged.update({key(p): p for p in fresh})  # fresh data wins on duplicates
    posts = sorted(merged.values(), key=lambda p: p.get("date") or "", reverse=True)[:MAX_POSTS]

    os.makedirs(os.path.dirname(POSTS_FILE), exist_ok=True)
    tmp = POSTS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, POSTS_FILE)

    counts = {}
    for p in fresh:
        counts[p["cat"]] = counts.get(p["cat"], 0) + 1
    pdf_count = sum(1 for p in posts if p.get("pdf_url"))
    big = sum(1 for p in posts if (p.get("vacancy") or 0) > 50)
    print(f"Fetched {len(fresh)} items {counts}; {new_count} new; "
          f"posts.json now has {len(posts)} posts "
          f"({pdf_count} with pdf_url, {big} circulars with vacancy > 50).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
