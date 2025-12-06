"""
Parser for Brain.com.ua product page using BS4.
Scrapes data and returns a dictionary.
Saving to DB is done separately via save_product().
"""

from modules.load_django import *
from parser_app.models import Product

from bs4 import BeautifulSoup
import pprint
import requests


# Fetching page
def fetch_page(url: str) -> str:
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    return response.text

# Formating price
def parse_price(text: str):
    if not text:
        return None

    clean = (
        text.replace("₴", "")
            .replace("грн", "")
            .replace("ГРН", "")
            .replace(" ", "")
            .strip()
    )
    try:
        return float(clean)
    except:
        return None


def parce_characteristics(text: str):
    parts = text.split()
    clean = " ".join(parts)
    return clean

def scrape_product(url: str) -> dict:
    html = fetch_page(url)
    soup = BeautifulSoup(html, "html.parser")

    # Name
    try:
        name_tag = soup.find("h1", class_="desktop-only-title")
        name = name_tag.get_text(strip=True)
    except AttributeError:
        name = None

    # Color and memory
    color = None
    memory = None

    if name:
        try:
            for part in name.split():
                if "gb" in part.lower():
                    memory = part.upper()
                if part.lower() in ["black", "white", "blue", "gold", "titanium", "green"]:
                    color = part.capitalize()
        except (AttributeError, TypeError):
            color = None
            memory = None

    # Discount + Regular price (primary logic)
    try:
        discount_el = soup.select_one("span.red-price")
        price_discount = parse_price(discount_el.get_text(strip=True))

        price_el = soup.select_one("div.price-wrapper span:not([class])")
        price_regular = parse_price(price_el.get_text(strip=True))
    except:
        price_discount = None
        price_regular = None

    # Regular price fallback
    if price_regular is None:
        try:
            price_regular_el = soup.select_one(
                "div.br-pr-price.main-price-block div.price-wrapper"
            )
            price_regular = parse_price(price_regular_el.get_text(strip=True))

        except AttributeError:
            price_regular = None

    # Product code
    try:
        code_tag = soup.select_one("div.br-body.br-body-product div span.br-pr-code-val")
        product_code = code_tag.get_text(strip=True)
    except:
        product_code = None

    # Reviews
    try:
        reviews_el = soup.select_one("a.scroll-to-element span")
        reviews_text = reviews_el.get_text(strip=True)
        reviews_count = int(
            reviews_text.replace("Відгуки (", "").replace(")", "").strip()
        )
    except:
        reviews_count = 0

    # Characteristics in dictionary
    characteristics = {}
    sections = soup.select("div.br-pr-chr-item")

    for section in sections:
        items = section.select("span")
        for i in range(0, len(items), 2):
            field_name = items[i].get_text(strip=True)
            field_value = parce_characteristics(items[i + 1].get_text(strip=True))
            if field_name and field_value:
                characteristics[field_name] = field_value

    screen_diagonal = characteristics.get("Діагональ екрану")
    screen_resolution = characteristics.get("Роздільна здатність екрану")
    manufacturer = characteristics.get("Виробник")

    # List with urls of photos
    photos = []

    def normalize(src: str):
        if src.startswith("//"):
            return "https:" + src
        if src.startswith("/"):
            return "https://brain.com.ua" + src
        return src

    for img in soup.find_all("img", class_="br-main-img"):
        src = img.get("src")
        if src:
            photos.append(normalize(src))

    for img in soup.find_all("img", class_="br-pr-img"):
        src = img.get("src")
        if src:
            photos.append(normalize(src))

    # Dict with collected data
    product_data = {
        "url": url,
        "name": name,
        "color": color,
        "memory": memory,
        "manufacturer": manufacturer,
        "price_regular": price_regular,
        "price_discount": price_discount,
        "product_code": product_code,
        "reviews_count": reviews_count,
        "screen_diagonal": screen_diagonal,
        "screen_resolution": screen_resolution,
        "photos": photos,
        "characteristics": characteristics,
    }

    return product_data


    # Updating or creating a new product
def save_product(data: dict):
    if not data.get("product_code"):
        print("Cannot save product without product_code")
        return None

    product, created = Product.objects.get_or_create(
        url=data["url"],
        name=data["name"],
        color=data["color"],
        memory=data["memory"],
        manufacturer=data["manufacturer"],
        price_regular=data["price_regular"],
        price_discount=data["price_discount"],
        product_code=data["product_code"],
        reviews_count=data["reviews_count"],
        screen_diagonal=data["screen_diagonal"],
        screen_resolution=data["screen_resolution"],
        photos=data["photos"],
        characteristics=data["characteristics"],
    )

    if created:
        print(f"Product created: {product.name}")
        pprint.pprint(data)
    else:
        print(f"Product updated: {product.name}")
        pprint.pprint(data)

    return product


if __name__ == "__main__":
    test_url = "https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_16_Pro_Max_256GB_Black_Titanium-p1145443.html"

    data = scrape_product(test_url)
    save_product(data)
