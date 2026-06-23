from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import datetime
import time
import re

def extract_quantity(text):
    pattern1 = r'(\d+(?:,\d+)?)\s*(x)?\s*(\d+(?:,\d+)?)?\s*(g|gr|kg|l|cl|ml|ud)\b'
    pattern2 = r'(\d+)\s*unidades\s*(?:de)?\s*(\d+)\s*(g|gr|kg|l|cl|ml|ud)'
    pattern3 = r'(\d+)\s*latas\s*(?:de)?\s*(\d+)\s*(g|gr|kg|l|cl|ml|ud)'
    pattern4 = r'(\d+)\s*botellas\s*(?:de)?\s*(\d+)\s*(g|gr|kg|l|cl|ml|ud)'
    match1 = re.search(pattern1, text, re.IGNORECASE)
    match2 = re.search(pattern2, text, re.IGNORECASE)
    match3 = re.search(pattern3, text, re.IGNORECASE)
    match4 = re.search(pattern4, text, re.IGNORECASE)
    if match2:
        quantity = match2.groups()
        units = int(quantity[0])
        quantity_per_unit = int(quantity[1])
        total_quantity = units * quantity_per_unit
        return f"{total_quantity}{quantity[2]}".lower()
    elif match3:
        quantity = match3.groups()
        units = int(quantity[0])
        quantity_per_unit = int(quantity[1])
        total_quantity = units * quantity_per_unit
        return f"{total_quantity}{quantity[2]}".lower()
    elif match4:
        quantity = match4.groups()
        units = int(quantity[0])
        quantity_per_unit = int(quantity[1])
        total_quantity = units * quantity_per_unit
        return f"{total_quantity}{quantity[2]}".lower()
    elif match1:
        quantity = match1.groups()
        if quantity[1] == 'x':  # Check if quantity is in the format '2x450 g'
            total_quantity = float(quantity[0]) * float(quantity[2])
            total_quantity_str = f"{total_quantity:.0f}" if total_quantity.is_integer() else f"{total_quantity}"
            return f"{total_quantity_str}{quantity[3]}".lower()
        else:
            return f"{quantity[0]}{quantity[3]}".lower()

    else:
        return None

def remove_extra(product_prices_x_unit):
    pattern = r'\d+(?:,\d+)?\s*€/\d+\s*uds'
    product_prices_x_unit_filtered = [item for item in product_prices_x_unit if not re.match(pattern, item, re.IGNORECASE | re.UNICODE)]
    return product_prices_x_unit_filtered

today = datetime.date.today()

# open .txt file with all urls to read them
file_urls = "carrefour/carrefour_urls.txt"
with open(file_urls, "r") as f:
    urls = f.readlines()

iter = 0

# open .txt file to write products
file_products = "carrefour/products_carrefour_1_"  + str(today) + ".txt"
with open(file_products, 'w') as f:
    f.write(f"Today's date: {today}\n")
    for url in urls:
        url = url.strip()
        print('Starting iteration ' + str(url) + '\n')
        iter += 1
        print('Progress = ', (iter) / len(urls) * 100, '%' )

        try:
            driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()))
            driver.get(url)

            # Scroll to the bottom of the page, as contents load as you scroll down. Add a 5 seconds delay to wait for the content to load.
            SCROLL_PAUSE_TIME = 3  # pause time could be adjusted based on your needs
            SCROLL_INCREMENT = 0  # pixel increment for each scroll

            # Get scroll height
            last_height = driver.execute_script("return document.body.scrollHeight")

            while True:
                SCROLL_INCREMENT += 0.5 * last_height
                # Scroll down by SCROLL_INCREMENT pixels
                driver.execute_script(f"window.scrollBy(0, {SCROLL_INCREMENT});")

                # Wait to load page
                time.sleep(SCROLL_PAUSE_TIME)

                # Calculate new scroll height and compare with last scroll height
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height

            # read html
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            # select root div, and check it exists
            root_div = soup.find('div', id='app')
            if root_div is None:
                print("This URL is not valid!")
                continue

            # case where page gets error message
            error = root_div.find('h1', class_='generic-message')
            if error is not None:
                print("This URL gave an error message!")
                continue

            # get category
            category = root_div.find_all('a', class_='breadcrumb__link')[-1]
            # get subcategory
            subcategory = root_div.find('span', class_='breadcrumb__current')
            # select div that includes only products related to category, and check it exists
            product_div = root_div.find('div', class_='plp')
            if product_div is None:
                print("This URL has no products. It was probably redirected!")
                continue
            # get names of all products
            product_names = product_div.find_all('a', class_='product-card__title-link track-click')
            # get prices of all products
            product_prices = product_div.find_all('span', class_=['product-card__price', 'product-card__price--current'])
            # get prices per unit of all products
            product_prices_x_unit = product_div.find_all('span', class_='product-card__price-per-unit')

            # simple check that it parsed all main products
            print(len(product_names), len(product_prices), len(product_prices_x_unit))

            # there is a scenario where we can get double price x unit (second value is in the form 11,34€/6 uds), so we need to remove it
            product_prices_x_unit = [item.text.strip() for item in product_prices_x_unit]
            if len(product_prices_x_unit) != len(product_names):
                product_prices_x_unit = remove_extra(product_prices_x_unit)

            # write products info
            for product, price, price_x_unit in zip(product_names, product_prices, product_prices_x_unit):
                # price_number = float(price.text.strip()[:-2].replace(",", "."))
                # price_x_unit_number = float(price_x_unit.text.strip()[:-4].replace(",", "."))
                quantity = extract_quantity(product.text.strip())
                f.write(f'Category: {category.text.strip()}; Subcategory: {subcategory.text.strip()}; Name: {product.text.strip()}; Price: {price.text.strip()}; Quantity: {quantity}; Price x Unit: {price_x_unit.strip()}\n')

            driver.quit()

        except Exception as e:
            print('An error occurred:', e)

print('Finished')