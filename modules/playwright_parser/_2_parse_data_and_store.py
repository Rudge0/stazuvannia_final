from playwright.async_api import Page
from asgiref.sync import sync_to_async

from modules.load_django import *
from parser_app.models import Product

import pprint


'''
This function parses info about the product using Playwright.
It returns a dict, which then goes into save_product(data).
'''


# Format price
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


# Format characteristics' values
def parse_characteristics_value(text: str):
    parts = text.split()
    return " ".join(parts)

# Scrape product
async def scrape_product(page: Page):

    # Wait for page to load
    await page.wait_for_selector("//h1[@class='desktop-only-title']")


    # Name
    try:
        name_el = page.locator("//h1[@class='main-title']")
        name = (await name_el.inner_text()).strip()
    except (AttributeError):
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
    except (AttributeError):
        color = None
        memory = None


    # Discount price and regular price, if discount exists
    try:
        discount_el = page.locator("//span[@class='red-price']")
        if await discount_el.count() > 0:
            price_discount = parse_price(await discount_el.inner_text())
            price_el = page.locator("//div[@class='price-wrapper']//span[not(@class)]")
            price_regular = parse_price(await price_el.inner_text())
        else:
            price_discount = None
            price_regular = None
    except:
        price_discount = None
        price_regular = None


    # Regular price
    if price_regular is None:
        try:
            price_el = page.locator(
                "//div[@class='br-pr-price main-price-block']//div[@class='price-wrapper']"
            )
            price_regular = parse_price(await price_el.inner_text())
        except (AttributeError):
            price_regular = None


    # Product code
    try:
        code_el = page.locator(
            "//div[@class='br-body br-body-product']//div//span[@class='br-pr-code-val']"
        )
        if await code_el.count() > 0:
            product_code = (await code_el.inner_text()).strip()
        else:
            product_code = None
    except AttributeError:
        product_code = None

    # Reviews
    try:
        reviews_el = page.locator("//a[@class='scroll-to-element']//span")
        if await reviews_el.count() > 0:
            text = (await reviews_el.inner_text()).strip()
            reviews_count = int(text.replace("Відгуки (", "").replace(")", "").strip())
        else:
            reviews_count = 0
    except AttributeError:
        reviews_count = 0

    # Characteristics block
    chr_button = page.locator("//div[@class='br-pr-tblock br-pr-chr-wrap']//button")
    await chr_button.click()
    if await chr_button.count() > 0:
        await chr_button.click()

    # Characteristics
    characteristics = {}
    try:
        items = page.locator("(//div//div//div[@class='br-pr-chr-item']//div//span)")
        total = await items.count()
        for i in range(0, total, 2):
            try:
                key = (await items.nth(i).inner_text()).strip()
                value = parse_characteristics_value(await items.nth(i + 1).inner_text())
                if key and value:
                    characteristics[key] = value
            except (TimeoutError, AttributeError):
                continue
    except AttributeError:
        characteristics = None

    # Screen_diagonal, screen resolution, manufacturer
    try:
        screen_diagonal = characteristics.get("Діагональ екрану")
        screen_resolution = characteristics.get("Роздільна здатність екрану")
        manufacturer = characteristics.get("Виробник")
    except AttributeError:
        screen_diagonal = None
        screen_resolution = None
        manufacturer = None


    # Photos
    photos = []
    try:
        imgs = page.locator("//div[contains(@class,'slick-slide')]//img[contains(@class,'br-main-img')]")
        total_imgs = await imgs.count()

        for i in range(total_imgs):
            try:
                src = await imgs.nth(i).get_attribute("src")
                if not src:
                    continue
                if src.startswith("//"):
                    src = "https:" + src
                elif src.startswith("/"):
                    src = "https://brain.com.ua" + src

                photos.append(src)
            except (TimeoutError, AttributeError):
                continue
    except TimeoutError:
        pass

    # Create dictionary
    data = {
        "url": page.url,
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

    return await save_product(data)


# Save product
@sync_to_async
def save_product(data: dict):
    # get_or_create тільки шукає або створює пустий об'єкт
    product, created = Product.objects.get_or_create(
        product_code=data["product_code"]
    )

    # тепер ми ОНОВЛЮЄМО всі поля вручну
    product.url = data["url"]
    product.name = data["name"]
    product.color = data["color"]
    product.memory = data["memory"]
    product.manufacturer = data["manufacturer"]
    product.price_regular = data["price_regular"]
    product.price_discount = data["price_discount"]
    product.reviews_count = data["reviews_count"]
    product.screen_diagonal = data["screen_diagonal"]
    product.screen_resolution = data["screen_resolution"]
    product.photos = data["photos"]
    product.characteristics = data["characteristics"]

    product.save()

    if created:
        print(f"Created new product: {product.name}")
    else:
        print(f"Updated existing product: {product.name}")

    return product
