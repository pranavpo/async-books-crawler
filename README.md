# 🚀 Async Books Scraper (httpx + asyncio)

A high-performance web scraper built using **Python async programming** with `httpx` and `asyncio`.

It scrapes book data from:

👉 https://books.toscrape.com/

---

# ⚡ Features

- ⚡ Fully asynchronous scraping (high speed)
- 🔁 Pagination support (auto page traversal)
- 🌍 User-Agent rotation
- 🛡️ Proxy support (optional)
- 🔄 Retry mechanism for failed requests
- 📦 Structured JSON output
- 🧠 Clean and production-style architecture

---

# 🏗️ Tech Stack

- Python 3.9+
- httpx (async HTTP client)
- asyncio (concurrency)
- BeautifulSoup (HTML parsing)

---

# 📦 Installation

## 1. Build Docker Image
```bash
docker build -t async-books-crawler .
```

## 2. RUN Docker Command
```bash
docker run -d -v $(pwd):/app async-books-crawler
```

## 3. Follow Logs
```bash
sudo docker logs container_id --follow
```

