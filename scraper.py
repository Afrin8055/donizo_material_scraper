import requests
from bs4 import BeautifulSoup
import json
import os
import yaml
from urllib.parse import urljoin
from tenacity import retry, stop_after_attempt, wait_fixed


def load_config(path="config/scraper_config.yaml"):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def fetch(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/123.0 Safari/537.36"
    }
    return requests.get(url, headers=headers, timeout=15)


def scrape_category(category, url, selectors):
    items = []
    while url:
        resp = fetch(url)
        soup = BeautifulSoup(resp.text, "lxml")

        cards = soup.select(selectors["card"])
        if not cards:
            print(f"No product cards found at {url}")
            break

        for c in cards:
            name = c.select_one(selectors["name"])
            price = c.select_one(selectors["price"])
            brand = c.select_one(selectors.get("brand")) if selectors.get("brand") else None
            image = c.select_one(selectors.get("image")) if selectors.get("image") else None
            link = c.select_one(selectors["link"])
            unit = c.select_one(selectors.get("unit")) if selectors.get("unit") else None

            if name and price and link:
                items.append({
                    "name": name.get_text(strip=True),
                    "price": price.get_text(strip=True),
                    "brand": brand.get_text(strip=True) if brand else None,
                    "unit": unit.get_text(strip=True) if unit else None,
                    "image_url": image["src"] if (image and image.has_attr("src")) else None,
                    "url": urljoin("https://www.leroymerlin.fr", link["href"]),
                    "category": category
                })

        nxt = soup.select_one(selectors.get("next_page", "a[rel='next']"))
        url = urljoin("https://www.leroymerlin.fr", nxt["href"]) if nxt else None

    return items


def main():
    cfg = load_config()
    results = []

    for cat, url in cfg["categories"].items():
        print(f" Scraping: {cat}")
        items = scrape_category(cat, url, cfg["selectors"])
        results.extend(items)

    os.makedirs("data", exist_ok=True)
    with open("data/materials.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved {len(results)} items to data/materials.json")


if __name__ == "__main__":
    main()
