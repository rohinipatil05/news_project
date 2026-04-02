import time
import logging
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from database import get_connection, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        end_time = time.time()
        total_time = round((end_time - start_time) * 1000, 2)
        response.headers["X-Total-Time-Taken"] = str(total_time)
        logger.info(f"{request.method} {request.url.path} - {total_time}ms")
        return response


app = FastAPI()
app.add_middleware(TimingMiddleware)


@app.on_event("startup")
def startup():
    logger.info("Starting up FastAPI application")
    init_db()


@app.get("/news")
def get_news(date: str = Query(..., description="Date in YYYY-MM-DD format")):
    logger.info(f"Fetching news for date: {date}")
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM news_articles WHERE DATE(published_at) = %s ORDER BY published_at DESC",
            (date,),
        )
        articles = cursor.fetchall()
        conn.close()

        for article in articles:
            if article.get("published_at"):
                article["published_at"] = article["published_at"].strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            if article.get("fetched_at"):
                article["fetched_at"] = article["fetched_at"].strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

        total_time = 0
        logger.info(f"Found {len(articles)} articles for date {date}")
        return {"date": date, "total_articles": len(articles), "articles": articles}

    except Exception as e:
        logger.error(f"Error fetching news: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to fetch news from database"},
        )
