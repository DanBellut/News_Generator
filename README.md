# News Generator

An automated Python pipeline that collects the latest news about Turkey from Turkish media outlets and uses OpenAI to rewrite them into a short, fact-based German news brief in the style of dpa (Deutsche Presse-Agentur), stored in a local database.

> **Status:** Early prototype.

## Features

- **Multi-source aggregation:** Fetches the latest English-language updates from Anadolu Agency, TRT World, Hürriyet Daily News, Gazete Duvar English and Daily Sabah via RSS, and skips feeds that are unreachable.
- **dpa journalistic style:** Uses `gpt-4o-mini` in JSON mode to merge overlapping stories into one neutral brief following the inverted pyramid, with who, what, when, where and why in the lead sentence.
- **German output:** Translates the English source material into a German news brief.
- **Source attribution:** Names the outlet behind each claim in the text, which matters because several sources are state-run or government-aligned.
- **Fact guardrail:** The model may only use facts, names, numbers and quotes from the source items.
- **Source tracking:** Saves each brief with timestamp and the title and link of every source item in a local SQLite database (`automated_news.db`).

## Usage

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="your-key"      # Windows PowerShell: $env:OPENAI_API_KEY="your-key"
python news_generator.py
```

## Important note

The generated briefs are AI rewrites of third-party journalism. They should not be published without editorial review and clear AI labeling.

## Roadmap

Turkish-language sources · international outlets (BBC, DW) for more balance · scheduled runs · more countries (US, EU, China, India, Russia)
