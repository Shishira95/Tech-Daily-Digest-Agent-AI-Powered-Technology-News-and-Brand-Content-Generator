import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from email.utils import parsedate_to_datetime

import feedparser
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "output"
MAX_ITEMS_PER_FEED = 8
LOOKBACK_HOURS = 48

def parse_date(entry):
    for key in ("published", "updated", "created"):
        value = entry.get(key)
        if value:
            try:
                dt = parsedate_to_datetime(value)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass
    return None

def clean_text(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", value or "")).strip()

def collect_articles():
    feeds = json.loads((ROOT / "feeds.json").read_text(encoding="utf-8"))
    cutoff = datetime.now(timezone.utc) - timedelta(hours=LOOKBACK_HOURS)
    articles, seen = [], set()

    for feed in feeds:
        parsed = feedparser.parse(feed["url"])
        if parsed.bozo and not parsed.entries:
            print(f"Warning: could not read {feed['name']}: {parsed.bozo_exception}")
            continue

        count = 0
        for entry in parsed.entries:
            url = entry.get("link", "").strip()
            title = clean_text(entry.get("title"))
            if not url or not title or url in seen:
                continue

            published = parse_date(entry)
            if published and published < cutoff:
                continue

            summary = clean_text(entry.get("summary") or entry.get("description"))
            articles.append({
                "source": feed["name"],
                "title": title,
                "url": url,
                "published": published.isoformat() if published else "Date not provided",
                "summary": summary[:900],
            })
            seen.add(url)
            count += 1
            if count >= MAX_ITEMS_PER_FEED:
                break

    return articles

def create_digest(articles):
    if len(articles) < 5:
        raise RuntimeError(
            f"Only {len(articles)} recent articles were collected. "
            "Check your internet connection or RSS feed availability and try again."
        )

    client = OpenAI()
    article_data = json.dumps(articles, ensure_ascii=False, indent=2)

    prompt = f"""
You are a technology-industry content strategist preparing a daily digest for a
brand's social-media team.

Use ONLY the article information supplied below. Select the five most useful,
distinct, timely stories for a general technology brand. Do not invent facts,
quotes, statistics, or links. If details are limited, keep the summary cautious.

Return exactly five numbered bullets. For EACH bullet include:
- **News:** a concise 1-2 sentence summary of what happened.
- **Why it matters:** one short sentence about the industry or audience relevance.
- **Brand post idea:** a specific social post concept, with a suggested hook or
  question. Do not imply the brand was involved in the news.
- **Source:** the original article title as a clickable Markdown link using the
  exact URL supplied.

Keep the complete digest concise and useful. Start with a title and today's date.
Do not add an introduction or a conclusion. Do not repeat the same story.

Articles:
{article_data}
"""
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5.6"),
        input=prompt,
    )
    digest = response.output_text.strip()
    if not digest:
        raise RuntimeError("The AI returned an empty digest.")
    return digest

def main():
    load_dotenv(override=True)
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit(
            "OPENAI_API_KEY is missing. Create a .env file using .env.example."
        )

    print("Reading five technology RSS feeds...")
    articles = collect_articles()
    print(f"Collected {len(articles)} recent articles.")

    print("Generating the five-bullet digest...")
    digest = create_digest(articles)

    OUTPUT_DIR.mkdir(exist_ok=True)
    today = datetime.now().astimezone().strftime("%Y-%m-%d")
    output_file = OUTPUT_DIR / f"digest-{today}.md"
    output_file.write_text(digest + "\n", encoding="utf-8")
    print(f"\nDigest saved to: {output_file}")
    print("\n" + digest)

if __name__ == "__main__":
    main()
