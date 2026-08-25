# News_Generator
An automated Python project that collects real-time news about Turkey from major media outlets and rewrites them into short, fact-based news briefs in the classic dpa (Deutsche Presse-Agentur) journalistic style using OpenAI.

Instead of reading through dozens of different websites, this tool automatically pulls raw articles, cleans up duplicate coverage, translates foreign text, and outputs ready-to-publish summary reports directly into a database.

Features
Multi-Source Aggregation: Automatically fetches real-time updates from top Turkish and international news outlets (Anadolu Agency, TRT World, Gazete Duvar, BBC, DW).

AI Synthesis: Uses OpenAI (gpt-4o-mini) to merge overlapping stories from multiple outlets into a single, cohesive report.

dpa Journalistic Style: Applies the inverted pyramid rule—putting the most important facts (who, what, when, where, why) right in the lead sentence.

Auto-Translation: Reads native Turkish and English sources and outputs clean German news summaries.

Database Storage: Saves processed articles, timestamps, and source links into a local SQLite database (automated_news.db).

Built for Scaling: Cleanly structured code, making it easy to add more countries (US, EU, China, India, Russia) in the future.

Tech Stack
Language: Python 3.10+

Parsing: feedparser

AI Processing: OpenAI API (gpt-4o-mini)

Database: SQLite3
