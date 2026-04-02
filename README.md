# CeleryNews

A FastAPI + Celery application that fetches news from the NewsAPI every minute, stores it in MySQL, and exposes REST endpoints to query articles by date. Includes logging, error handling, and custom middleware for request timing.

## Tech Stack

- **FastAPI** — REST API framework
- **Celery** — Background task queue (fetches news every 60 seconds)
- **Redis** — Message broker for Celery
- **MySQL** — Database for storing articles
- **NewsAPI** — External news source (top US headlines)

## Architecture

```
NewsAPI ──► Celery Worker (every 60s) ──► MySQL
                                            │
                                  FastAPI ◄──┘
                                    │
                              GET /news?date=YYYY-MM-DD
```

- **Celery Beat** schedules a task every minute
- **Celery Worker** fetches top headlines from NewsAPI and stores them in MySQL (skips duplicates by URL)
- **FastAPI** serves a `/news` endpoint to query stored articles by date

## Prerequisites

### Linux (Ubuntu/Debian)

```bash
# Python 3.8+
sudo apt update
sudo apt install python3 python3-pip python3-venv -y

# MySQL
sudo apt install mysql-server -y
sudo systemctl start mysql

# Redis
sudo apt install redis-server -y
sudo systemctl start redis
```

### Windows

1. **Python 3.8+** — Download from [python.org](https://www.python.org/downloads/) (tick "Add Python to PATH")

2. **MySQL** — Download from [dev.mysql.com/downloads/installer](https://dev.mysql.com/downloads/installer/)
   - During setup, set root password (or leave blank for no password)
   - Make sure MySQL service is running

3. **Redis** — Download from [github.com/microsoftarchive/redis/releases](https://github.com/microsoftarchive/redis/releases)
   - Or use WSL: `wsl --install` then `sudo apt install redis-server`
   - Or use Docker: `docker run -d -p 6379:6379 redis`

### macOS

```bash
brew install python3 mysql redis
brew services start mysql
brew services start redis
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/rohinipatil05/news_project.git
cd news_project
```

### 2. Create virtual environment (recommended)

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup MySQL database

The database and table are created automatically when FastAPI starts. Just make sure MySQL is running:

**Linux:**
```bash
sudo systemctl start mysql
```

**Windows:**
```bash
net start MySQL
```

If your MySQL has a password, update `database.py`:
```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password",   # <-- set your MySQL password here
    "database": "news_db",
    "cursorclass": pymysql.cursors.DictCursor,
}
```

### 5. Get a NewsAPI key (optional)

A default API key is included in `tasks.py`. To use your own:
1. Go to [newsapi.org](https://newsapi.org/) and sign up (free)
2. Copy your API key
3. Update `NEWS_API_KEY` in `tasks.py`

## Running the Application

You need **3 terminals** (or 3 CMD/PowerShell windows on Windows):

### Terminal 1 — Start Redis (if not already running)

**Linux/Mac:**
```bash
redis-server
```

**Windows (if using standalone Redis):**
```bash
redis-server.exe
```

### Terminal 2 — Start Celery Worker + Beat

**Linux/Mac:**
```bash
cd news_project
source venv/bin/activate
celery -A celery_app worker --beat --loglevel=info
```

**Windows:**
```bash
cd news_project
venv\Scripts\activate
celery -A celery_app worker --beat --loglevel=info --pool=solo
```

> **Note:** Windows requires `--pool=solo` because Celery's default prefork pool doesn't work on Windows.

You should see logs like:
```
[INFO] Starting news fetch task
[INFO] Fetched 20 articles from News API
[INFO] Stored 20 articles in database
```

### Terminal 3 — Start FastAPI server

**Linux/Mac:**
```bash
cd news_project
source venv/bin/activate
uvicorn main:app --reload
```

**Windows:**
```bash
cd news_project
venv\Scripts\activate
uvicorn main:app --reload
```

Server starts at: **http://127.0.0.1:8000**

## API Endpoints

### GET /news

Fetch news articles by date.

**Request:**
```
GET http://127.0.0.1:8000/news?date=2026-04-02
```

**Response:**
```json
{
  "date": "2026-04-02",
  "total_articles": 15,
  "articles": [
    {
      "id": 1,
      "author": "John Doe",
      "title": "Breaking News headline",
      "description": "Short description of the article",
      "url": "https://example.com/article",
      "published_at": "2026-04-02 14:30:00",
      "content": "Full article content...",
      "source_name": "CNN",
      "fetched_at": "2026-04-02 14:31:00"
    }
  ]
}
```

**Response Headers:**
- `X-Total-Time-Taken` — Request processing time in milliseconds

### Interactive API Docs

FastAPI auto-generates interactive docs:
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## Project Structure

```
news_project/
├── main.py            # FastAPI app, /news endpoint, timing middleware
├── celery_app.py      # Celery config, beat schedule (every 60s)
├── tasks.py           # fetch_news task — calls NewsAPI, stores in MySQL
├── database.py        # MySQL connection, DB/table initialization
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

## How It Works

1. **Celery Beat** triggers `fetch_news` task every 60 seconds
2. **fetch_news** calls NewsAPI `/v2/top-headlines` for US news
3. Each article is checked by URL — duplicates are skipped
4. New articles are inserted into `news_articles` table in MySQL
5. **FastAPI** `/news?date=YYYY-MM-DD` queries the database and returns articles
6. **TimingMiddleware** adds response time to every API response header

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `redis.exceptions.ConnectionError` | Make sure Redis is running: `redis-server` |
| `pymysql.err.OperationalError` | Make sure MySQL is running and password in `database.py` is correct |
| `Celery worker not picking tasks` | Check Redis is running, restart worker |
| `NewsAPI returns 401` | API key is invalid or expired, get a new one from newsapi.org |
| Windows: `celery not working` | Add `--pool=solo` flag when starting worker |

## Technologies Used

- Python 3.8+
- FastAPI
- Celery
- Redis
- MySQL (PyMySQL)
- NewsAPI
