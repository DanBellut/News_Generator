import json
import os
import re
import sqlite3

import feedparser
from openai import OpenAI

MODEL = "gpt-4o-mini"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "automated_news.db")
ENTRIES_PER_SOURCE = 5
COUNTRY = "Türkei"

# Turkish news sources in English (RSS feeds)
SOURCES_TURKEY = {
    "Anadolu Agency": "https://www.aa.com.tr/en/rss/v1/turkey",  # State news agency
    "TRT World": "https://www.trtworld.com/rss/turkey.xml",  # Public broadcaster
    "Hürriyet Daily News": "https://www.hurriyetdailynews.com/rss",
    "Gazete Duvar English": "https://www.duvarenglish.com/rss",  # Independent
    "Daily Sabah": "https://www.dailysabah.com/rss/turkey",
}

# The prompt is in German because the output is a German news brief
SYSTEM_PROMPT = f"""
Du bist ein erfahrener Nachrichtenredakteur bei einer Presseagentur (wie dpa).
Erstelle aus den Meldungen des Nutzers über das Land {COUNTRY} genau eine sachliche, prägnante Kurzmeldung auf Deutsch.

Regeln:
1. Aufbau nach der umgekehrten Pyramide: das Wichtigste (wer, was, wann, wo, warum) in den ersten Satz.
2. Sachlich, neutral, frei von Meinung oder Wertung.
3. Führe Meldungen zusammen, wenn sie dasselbe Thema behandeln.
4. Nenne im Text, welche Quelle eine Angabe macht (z. B. "berichtete die staatliche Nachrichtenagentur Anadolu").
5. Verwende nur Fakten, Namen, Zahlen und Zitate aus den Meldungen. Erfinde nichts.

Antworte ausschließlich im folgenden JSON-Format:
{{"title": "Prägnante Überschrift", "body": "Der Nachrichtentext im dpa-Stil..."}}
""".strip()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                country TEXT,
                title TEXT,
                content TEXT,
                sources TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def strip_html(text):
    return re.sub(r"<[^>]+>", "", text).strip()


def fetch_raw_news(sources):
    """Returns the latest entries of each feed. Unreachable feeds are skipped."""
    raw_articles = []
    for name, url in sources.items():
        feed = feedparser.parse(url)
        if not feed.entries:
            print(f"⚠️  No entries from {name} ({feed.get('bozo_exception', 'empty feed')})")
            continue
        for entry in feed.entries[:ENTRIES_PER_SOURCE]:
            raw_articles.append({
                "source": name,
                "title": entry.get("title", ""),
                "summary": strip_html(entry.get("summary", "")),
                "link": entry.get("link", ""),
            })
    return raw_articles


def generate_dpa_news(client, raw_articles):
    """Has the LLM write one German dpa-style news brief from all news items."""
    news_items = [{k: a[k] for k in ("source", "title", "summary")} for a in raw_articles]
    response = client.chat.completions.create(
        model=MODEL,
        # The news items are sent as their own message, so they cannot override the instructions
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(news_items, ensure_ascii=False, indent=2)},
        ],
        response_format={"type": "json_object"},  # Enforces valid JSON
        temperature=0,  # Factual, consistent wording
    )
    result = json.loads(response.choices[0].message.content)

    # Validate the response instead of trusting it blindly
    if not result.get("title") or not result.get("body"):
        raise ValueError("The model response is missing a title or body.")
    return {"title": str(result["title"]), "body": str(result["body"])}


def save_article(country, article, sources):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO articles (country, title, content, sources) VALUES (?, ?, ?, ?)",
            (country, article["title"], article["body"], json.dumps(sources, ensure_ascii=False)),
        )


def main():
    init_db()
    print("Fetching news...")
    raw_news = fetch_raw_news(SOURCES_TURKEY)
    if not raw_news:
        print("No news found in the RSS feeds.")
        return

    print(f"Generating dpa-style brief from {len(raw_news)} news items...")
    # Reads the API key from the OPENAI_API_KEY environment variable
    article = generate_dpa_news(OpenAI(), raw_news)

    sources = [{"source": a["source"], "title": a["title"], "link": a["link"]} for a in raw_news]
    save_article(COUNTRY, article, sources)
    print(f"\nSuccessfully saved!\nTitle: {article['title']}")


if __name__ == "__main__":
    main()
  
       





