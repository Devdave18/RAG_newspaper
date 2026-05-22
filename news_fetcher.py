from newsapi import NewsApiClient
from dotenv import load_dotenv
import os, random

load_dotenv()

# ── Country → trusted sources mapping ────────────────────────────────────────
COUNTRY_SOURCES = {
    "in": [
        "the-times-of-india", "the-hindu", "ndtv", "india-today",
        "the-indian-express", "hindustan-times", "news18", "firstpost",
    ],
    "us": [
        "the-new-york-times", "the-washington-post", "cnn", "fox-news",
        "the-wall-street-journal", "usa-today", "npr", "abc-news",
        "cbs-news", "nbc-news", "associated-press", "bloomberg",
    ],
    "gb": [
        "bbc-news", "the-guardian-uk", "the-telegraph", "independent",
        "daily-mail", "the-times", "mirror", "metro",
    ],
    "au": [
        "abc-news-au", "australian-financial-review",
        "news-com-au", "the-sydney-morning-herald",
    ],
    "ca": [
        "cbc-news", "the-globe-and-mail", "national-post",
    ],
    "de": [
        "bild", "der-tagesspiegel", "die-zeit", "spiegel-online",
    ],
    "sg": [
        "the-straits-times",
    ],
}


def fetch_news(query: str = "technology", page_size: int = 20, country: str = ""):
    newsapi = NewsApiClient(api_key=os.getenv("NEWS_API_KEY"))
    page    = random.randint(1, 3)
    raw     = []

    if country and country in COUNTRY_SOURCES:
        sources_str = ",".join(COUNTRY_SOURCES[country])

        # Strategy 1: keyword search within country sources
        try:
            r = newsapi.get_everything(
                q=query,
                sources=sources_str,
                language="en",
                sort_by="publishedAt",
                page_size=page_size,
                page=1,
            )
            raw.extend(r.get("articles", []))
        except Exception:
            pass

        # Strategy 2: top headlines from country
        try:
            r2 = newsapi.get_top_headlines(
                q=query or None,
                country=country,
                page_size=min(page_size, 20),
            )
            raw.extend(r2.get("articles", []))
        except Exception:
            pass

    else:
        # All countries — broad keyword search
        try:
            r = newsapi.get_everything(
                q=query,
                language="en",
                sort_by="publishedAt",
                page_size=page_size,
                page=page,
            )
            raw.extend(r.get("articles", []))
        except Exception:
            pass

        try:
            r2 = newsapi.get_top_headlines(
                q=query or None,
                language="en",
                page_size=min(page_size, 20),
            )
            raw.extend(r2.get("articles", []))
        except Exception:
            pass

    # ── Deduplicate + clean ───────────────────────────────────────────────────
    seen, articles = set(), []
    for a in raw:
        url   = a.get("url", "")
        title = a.get("title") or ""
        if not url or url in seen or title in ("[Removed]", "", None):
            continue
        content = a.get("content") or a.get("description") or title
        if not isinstance(content, str) or not content.strip():
            continue
        seen.add(url)
        articles.append({
            "title":        title,
            "content":      content.strip(),
            "url":          url,
            "published_at": a.get("publishedAt", ""),
            "source":       a.get("source", {}).get("name", "Unknown"),
        })

    return articles
