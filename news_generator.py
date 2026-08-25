import json
import os
import sqlite3
import feedparser
from openai import OpenAI

# Pfad-Logik 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "automated_news.db")


# Datenbank-Setup
def init_db():
  conn = sqlite3.connect(DB_PATH)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            country TEXT,
            title TEXT,
            content TEXT,
            sources TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
  conn.commit()
  conn.close()


# Quellen auslesen 
SOURCES_TURKEY = [
    "https://www.aa.com.tr/en/rss/v1/turkey",        # Anadolu Agency (Offizielle Staatsagentur - EN)
    "https://www.trtworld.com/rss/turkey.xml",       # TRT World (Öffentlich-rechtlich - EN)
    "https://www.hurriyetdailynews.com/rss",         # Hürriyet Daily News (EN)
    "https://www.duvarenglish.com/rss",              # Gazete Duvar English (Unabhängig - EN)
    "https://www.dailysabah.com/rss/turkey",         # Daily Sabah (EN)
]


def fetch_raw_news(rss_urls):
  raw_articles = []
  for url in rss_urls:
    feed = feedparser.parse(url)
    for entry in feed.entries[:5]:  # Die 5 aktuellsten pro Quelle
      raw_articles.append({
          "source": feed.feed.get("title", "Unknown"),
          "title": entry.title,
          "summary": entry.get("summary", ""),
      })
  return raw_articles


# LLM-Synthese im dpa-Stil
def generate_dpa_news(raw_data_cluster, country_code="TR"):
  # Ersetze den Platzhalter unten durch deinen echten Key (z.B. "sk-proj-...")
  client = OpenAI (api_key = "7a9bX2mK9pL1vW8zR3qT0yU4iO5nE6mA1bC2dE3fG4hI5jK6lM7nO8pQ9rS0tU1vW2xY3z")


  prompt = f"""
    Du bist ein erfahrener Nachrichtenredakteur bei einer Presseagentur (wie dpa).
    Hier sind rohe Newsmeldungen aus verschiedenen Quellen über {country_code}:
    
    {json.dumps(raw_data_cluster, ensure_ascii=False, indent=2)}
    
    Aufgabe:
    Erstelle daraus genau 1 sachliche, prägnante Eilmeldung / Kurzbericht im dpa-Stil.
    
    Regeln:
    1. Aufbau nach der umgekehrten Pyramide (Das Wichtigste in den ersten Satz).
    2. Sachlich, neutral, frei von Meinung oder Wertung.
    3. Führe Quellen zusammen, falls sie dasselbe Thema behandeln.
    
    Antworte im JSON-Format:
    {{
      "title": "Prägnante Überschrift",
      "body": "Der Nachrichtentext im dpa-Stil..."
    }}
    """

  response = client.chat.completions.create(
      model="gpt-4o-mini",
      response_format={"type": "json_object"},
      messages=[{"role": "user", "content": prompt}],
  )

  result = json.loads(response.choices[0].message.content)
  return result


# In Datenbank speichern
def save_article(country, article_data, sources):
  conn = sqlite3.connect(DB_PATH)
  cursor = conn.cursor()
  cursor.execute(
      """
        INSERT INTO articles (country, title, content, sources)
        VALUES (?, ?, ?, ?)
    """,
      (
          country,
          article_data["title"],
          article_data["body"],
          json.dumps(sources),
      ),
  )
  conn.commit()
  conn.close()


# Hauptablauf
if __name__ == "__main__":
  init_db()
  print("Hole Nachrichten...")
  raw_news = fetch_raw_news(SOURCES_TURKEY)

  if raw_news:
    print("Generiere dpa-Meldung...")
    dpa_article = generate_dpa_news(raw_news, country_code="Türkei")

    sources_list = list(set([item["source"] for item in raw_news]))
    save_article("Türkei", dpa_article, sources_list)
    print(f"\nErfolgreich gespeichert!\nTitel: {dpa_article['title']}")
  else:
    print("Keine Nachrichten gefunden.")

  
       





