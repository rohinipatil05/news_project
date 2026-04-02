import requests
import logging
from datetime import datetime
from celery_app import celery
from database import get_connection

logger = logging.getLogger(__name__)

NEWS_API_KEY = "7bc5b918acaa432a8130e33752b67336"
NEWS_API_URL = "https://newsapi.org/v2/top-headlines"


@celery.task
def fetch_news():
    logger.info("Starting news fetch task")
    try:
        params = {
            "country": "us",
            "apiKey": NEWS_API_KEY,
        }
        response = requests.get(NEWS_API_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data.get("status") != "ok":
            logger.error(f"News API returned error: {data}")
            return

        articles = data.get("articles", [])
        logger.info(f"Fetched {len(articles)} articles from News API")

        conn = get_connection()
        cursor = conn.cursor()

        for article in articles:
            published_at = None
            if article.get("publishedAt"):
                published_at = datetime.strptime(
                    article["publishedAt"], "%Y-%m-%dT%H:%M:%SZ"
                )

            cursor.execute(
                "SELECT COUNT(*) as cnt FROM news_articles WHERE url = %s",
                (article.get("url"),),
            )
            if cursor.fetchone()["cnt"] == 0:
                cursor.execute(
                    """
                    INSERT INTO news_articles (author, title, description, url, published_at, content, source_name)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        article.get("author"),
                        article.get("title"),
                        article.get("description"),
                        article.get("url"),
                        published_at,
                        article.get("content"),
                        article.get("source", {}).get("name"),
                    ),
                )

        conn.commit()
        conn.close()
        logger.info(f"Stored {len(articles)} articles in database")

    except requests.exceptions.RequestException as e:
        logger.error(f"News API request failed: {e}")
    except Exception as e:
        logger.error(f"Error in fetch_news task: {e}")
