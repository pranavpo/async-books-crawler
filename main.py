import asyncio
import httpx
import random
import json
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin

BASE_URL = "https://books.toscrape.com/catalogue/page-1.html"

# Rotate User Agents
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Mozilla/5.0 (X11; Linux x86_64)",
]

# Rotate proxies (example placeholders)
PROXIES = [
    None,  # no proxy (fallback)
    # "http://user:pass@proxy1:port",
    # "http://user:pass@proxy2:port",
]


# Async HTTP fetch with retry
async def fetch(client, url, retries=3):
    for attempt in range(retries):
        try:
            headers = {
                "User-Agent": random.choice(USER_AGENTS)
            }
            proxy = random.choice(PROXIES)

            res = await client.get(
                url,
                headers=headers,
                timeout=10,
                # proxies=proxy
            )
            res.raise_for_status()
            return res.text

        except Exception as e:
            print(f"Error fetching {url}: {e}")
            print(f"Retry {attempt+1} failed for {url}: {e}")
            await asyncio.sleep(1)

    return None


# Safe text helper
def safe_text(el):
    return el.text.strip() if el else None


# Parse detail page
async def parse_detail(client, url):
    html = await fetch(client, url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    def get_table_value(label):
        th = soup.find("th", string=label)
        return th.find_next_sibling("td").text.strip() if th else None

    return {
        "name": safe_text(soup.select_one("h1")),
        "url": url,
        "scrape_date": datetime.now().strftime("%Y-%m-%d"),
        "description": (
            safe_text(
                soup.select_one("#product_description").find_next("p")
            ) if soup.select_one("#product_description") else None
        ),
        "price": safe_text(soup.select_one(".price_color")),
        "tax": get_table_value("Tax"),
        "availability": get_table_value("Availability"),
        "upc": get_table_value("UPC"),
        "rating": soup.select_one("p.star-rating")["class"][1]
    }


# Parse listing page
async def parse_list(client, url, file, first_flag):
    html = await fetch(client, url)
    if not html:
        return first_flag

    soup = BeautifulSoup(html, "html.parser")

    books = soup.select("article.product_pod")

    urls = [
        urljoin(url, book.select_one("h3 a")["href"])
        for book in books
    ]

    # concurrency using asyncio
    tasks = [parse_detail(client, u) for u in urls]
    results = await asyncio.gather(*tasks)

    for data in results:
        if data:
            if not first_flag:
                file.write(",\n")
            json.dump(data, file, ensure_ascii=False)
            first_flag = False

    # next page
    next_page = soup.select_one("li.next a")
    if next_page:
        next_url = urljoin(url, next_page["href"])
        print(f"➡ Next page: {next_url}")
        return await parse_list(client, next_url, file, first_flag)

    return first_flag


# MAIN
async def main():
    async with httpx.AsyncClient() as client:
        with open("books_async.json", "w", encoding="utf-8") as f:
            f.write("[\n")

            await parse_list(client, BASE_URL, f, True)

            f.write("\n]")

    print("Scraping complete!")


if __name__ == "__main__":
    asyncio.run(main())