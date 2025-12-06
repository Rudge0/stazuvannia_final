from modules.load_django import *
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from modules.selenium_parser._2_parse_data_and_store import scrape_product
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


'''
This func open`s main page of brain.com, search by text the product, opens product`s
and call`s scraper from the next file, to parse all the data about the product
'''


def main():
    print("Launch Selenium…")

    options = Options()
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)

    driver.get("https://brain.com.ua")

    # Searching
    search_input = wait.until(
        EC.presence_of_element_located((
            By.XPATH,
            "//div[contains(@class,'header-search-form')]//input[@class='quick-search-input']"
        ))
    )
    search_input.send_keys("Apple iPhone 15 128GB Black")

    search_button = wait.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//div[contains(@class,'header-search-form')]//input[@type='submit']"
        ))
    )
    search_button.click()

    # First product click
    first_product = wait.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "(//div[contains(@class,'product-wrapper')]//a)[1]"
        ))
    )
    first_product.click()


    wait.until(EC.presence_of_element_located((
        By.XPATH, "//h1[contains(@class,'desktop-only-title')]"
    )))

    # Substituting driver to the scraper
    scrape_product(driver)
    driver.quit()

if __name__ == "__main__":
    main()
