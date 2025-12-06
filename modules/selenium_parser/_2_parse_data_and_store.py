from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


from modules.load_django import *
from parser_app.models import Product

import pprint

'''
This functions parse info about the product, and create a new product, or 
update, if the current exits
'''

# Formats prices
def parse_price(text: str) -> float:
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


# Formats the characteristics` values
def parce_characteristics(text: str):
    parts = text.split()
    clean = " ".join(parts)
    return clean


# Scrape product
def scrape_product(driver):
    wait = WebDriverWait(driver, 10)
    url = driver.current_url

    # Name
    try:
        name_el = wait.until(
            EC.presence_of_element_located((
                By.XPATH,
                "//h1[@class='main-title']"
            ))
        )
        name = name_el.text.strip()
    except AttributeError:
        name = None

    # Color and memory
    color = None
    memory = None

    try:
        if name:
            for p in name.split():
                if "gb" in p.lower():
                    memory = p.upper()
                if p.lower() in ["black", "white", "blue", "gold", "titanium", "green"]:
                    color = p.capitalize()
    except (AttributeError, TypeError):
        color = None
        memory = None

    # Discount price
    try:
        discount_el = driver.find_element(By.XPATH, "//span[@class='red-price']")
        price_discount = parse_price(discount_el.text)
        price_el = driver.find_element(By.XPATH, "//div[@class='price-wrapper']//span[not(@class)]")
        price_regular = parse_price(price_el.text)
    except:
        price_discount = None
        price_regular = None


    # Regular price
    if price_regular is None:
        try:
            price_regular_el = driver.find_element(
                By.XPATH,
                "//div[@class='br-pr-price main-price-block']//div[@class='price-wrapper']"
            )
            price_regular = parse_price(price_regular_el.text)
        except AttributeError:
            price_regular = None


    # Product code
    try:
        code_el = driver.find_element(
            By.XPATH, "//div[@class='br-body br-body-product']//div//span[@class='br-pr-code-val']"
        )
        product_code = code_el.text.strip()
    except:
        product_code = None

    # Reviews
    try:
        reviews_el = driver.find_element(
            By.XPATH,
            "//a[@class='scroll-to-element']//span"
        )
        reviews_count = int(
            reviews_el.text.replace("Відгуки (", "").replace(")", "").strip()
        )
    except:
        reviews_count = 0

    # Characteristics — open block
    try:
        characteristics_button = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//div[@class='br-pr-tblock br-pr-chr-wrap']//button"
            ))
        )
        characteristics_button.click()
    except:
        pass

    # Parse characteristics
    characteristics = {}
    blocks = driver.find_elements(By.XPATH, "(//div//div//div[@class='br-pr-chr-item']//div//span)")

    for i in range(0, len(blocks), 2):
        field_name = blocks[i].text.strip()
        field_value = parce_characteristics(blocks[i + 1].text.strip())
        if field_name and field_value:
            characteristics[field_name] = field_value

    screen_diagonal = characteristics.get("Діагональ екрану")
    screen_resolution = characteristics.get("Роздільна здатність екрану")
    manufacturer = characteristics.get("Виробник")

    # Photos
    photos = []

    all_imgs = (
        driver.find_elements(By.CSS_SELECTOR, "img.br-main-img") +
        driver.find_elements(By.CSS_SELECTOR, "img.br-pr-img")
    )

    for img in all_imgs:
        src = img.get_attribute("src")
        if not src:
            continue

        if src.startswith("//"):
            src = "https:" + src
        elif src.startswith("/"):
            src = "https://brain.com.ua" + src

        photos.append(src)


    data = {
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

    return save_product(data)


# Save product
def save_product(data: dict):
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
        print(f"Created new product: {product.name}")
        pprint.pprint(data)
    else:
        print(f"Updated product: {product.name}")
        pprint.pprint(data)
    return product
