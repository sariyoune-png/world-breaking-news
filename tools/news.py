#!/usr/bin/env python3
"""Collect the latest world news from free RSS feeds (no key needed).

Usage:  python3 tools/news.py            -> writes news.json (not committed)
Each item: {id, source, topic, title, summary, url, published}
write_episode.py reads this file. One broken feed is skipped; the script stops only if there is too little news.
"""
import sys, re, json, html, pathlib, datetime as dt, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAX_AGE_H = 48        # keep stories from the last 48 hours
PER_FEED = 12
FEEDS = [
    ("BBC", "world", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("BBC", "economy", "https://feeds.bbci.co.uk/news/business/rss.xml"),
    ("BBC", "science", "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml"),
    ("BBC", "technology", "https://feeds.bbci.co.uk/news/technology/rss.xml"),
    ("BBC", "culture", "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml"),
    ("BBC", "sport", "https://feeds.bbci.co.uk/sport/rss.xml"),
    ("The Guardian", "world", "https://www.theguardian.com/world/rss"),
    ("The Guardian", "economy", "https://www.theguardian.com/business/rss"),
    ("The Guardian", "science", "https://www.theguardian.com/science/rss"),
    ("The Guardian", "culture", "https://www.theguardian.com/culture/rss"),
    ("The Guardian", "sport", "https://www.theguardian.com/sport/rss"),
    ("Al Jazeera", "world", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("NPR", "world", "https://feeds.npr.org/1004/rss.xml"),
    ("NPR", "economy", "https://feeds.npr.org/1006/rss.xml"),
    ("NPR", "science", "https://feeds.npr.org/1007/rss.xml"),
]


def clean(s, limit):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    s = re.sub(r"\s+", " ", html.unescape(s)).strip()
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + " ..."


def parse(raw, source, topic, now):
    if b"<!ENTITY" in raw:
        raise ValueError("unexpected XML entities")
    items = []
    for it in ET.fromstring(raw).iter("item"):
        title = clean(it.findtext("title"), 200)
        url = (it.findtext("link") or "").strip()
        if not title or not url.startswith("https://") and not url.startswith("http://"):
            continue
        try:
            when = parsedate_to_datetime(it.findtext("pubDate") or "")
            when = when if when.tzinfo else when.replace(tzinfo=dt.timezone.utc)
        except (TypeError, ValueError):
            continue
        if now - when > dt.timedelta(hours=MAX_AGE_H):
            continue
        items.append({"source": source, "topic": topic, "title": title,
                      "summary": clean(it.findtext("description"), 1200),
                      "url": url.split("?")[0], "published": when.astimezone(dt.timezone.utc).isoformat(timespec="minutes")})
    items.sort(key=lambda x: x["published"], reverse=True)
    return items[:PER_FEED]


def main():
    now, out, seen, ok = dt.datetime.now(dt.timezone.utc), [], set(), set()
    for source, topic, url in FEEDS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (WorldBreakingNews; RSS reader)"})
            with urllib.request.urlopen(req, timeout=25) as r:
                got = parse(r.read(), source, topic, now)
        except Exception as e:                       # one broken feed must not stop the robot
            print(f"::warning::feed skipped: {source} {topic}: {e}")
            continue
        for x in got:
            if x["url"] not in seen:
                seen.add(x["url"]); out.append(x); ok.add(source)
        print(f"{source:13s} {topic:11s} {len(got)} stories")
    if len(out) < 20 or len(ok) < 2:
        sys.exit(f"ERROR: not enough news ({len(out)} stories from {len(ok)} sources). Try again later.")
    for i, x in enumerate(out, 1):
        x["id"] = i
    (ROOT / "news.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"news.json: {len(out)} stories from {len(ok)} sources")


if __name__ == "__main__":
    main()
