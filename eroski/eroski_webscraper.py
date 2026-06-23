from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import datetime
import re
import time

def process_text(text):
    # Split the text on the comma
    product_name, text = text.split(',', 1)
    # Find all numbers in the string
    numbers = [float(n.replace(',', '.')) for n in re.findall(r'\d+,\d+|\d+', text)]
    # Find the unit in the string (g, Kg, L, ml, litro, litros, cl)
    unit = re.search(r'(g|kg|L|ml|litro|litros|cl)', text)
    unit = unit.group() if unit else ''
    # Check if there's a number inside parentheses
    number_in_parentheses = re.search(r'\((\d+,\d+|\d+)', text)
    if number_in_parentheses:
        numbers = [float(number_in_parentheses.group(1).replace(',', '.'))]
    # If there are two numbers, multiply them
    if len(numbers) == 2:
        result = float(numbers[0]) * float(numbers[1])
    elif numbers:
        result = float(numbers[0])
    else:
        result = 0
    # Convert g to kg, ml to L, cl to L, litro and litros to L
    if unit == 'g':
        result /= 1000
        unit = 'kg'
    elif unit in ['ml', 'cl', 'litro', 'litros']:
        if unit =='ml':
            result /= 1000
        if unit == 'cl':
            result /= 100
        unit = 'L'
    # Return the product name and the result along with the unit
    return (product_name, f'{result}{unit}') if len(unit) > 0 else ('','skip')

def process_ppu(text):
    # Find the first number in the string
    number = re.search(r'\d+,\d+', text)
    if number:
        # Replace the comma with a point and return the number
        return number.group().replace(',', '.')
    else:
        # If no number was found, return an empty string
        return ''

def compute_ppu(price, quantity):
    # Replace the comma with a point in the price and convert to float
    price = float(price.replace(',', '.'))
    # Extract the float from the quantity and convert to float
    quantity = float(re.search(r'\d+.\d+', quantity).group())
    # Compute the price per unit
    ppu = price / quantity if quantity else 0
    # Round the price per unit to two decimal places
    ppu = round(ppu, 2)
    # Return the price per unit as a string
    return str(ppu)

SCROLL_PAUSE_TIME = 0.5  # pause time could be adjusted based on your needs
SCROLL_INCREMENT = 200  # pixel increment for each scroll

##########################################################
today = datetime.date.today()
str_today = str(today)

with open('eroski/products_eroski_1_' + str_today + '.txt', 'w') as f:


    f.write(f"Today's date: {today}\n")

    iter = 0

    with open('eroski/eroski_urls.txt', 'r') as file:
        urls = file.read().splitlines()

    for url in urls:

        driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()))

        try:

            driver.get(url)

            # Wait up to 10 seconds for the content of the "content" div to load
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "supermarketProductZone")))

            # Get scroll height
            last_height = driver.execute_script("return document.body.scrollHeight")

            while True:
                # Scroll down by SCROLL_INCREMENT pixels
                driver.execute_script(f"window.scrollBy(0, {SCROLL_INCREMENT});")

                # Wait to load page
                time.sleep(SCROLL_PAUSE_TIME)

                soup = BeautifulSoup(driver.page_source, 'html.parser')

                category_parent = soup.find('div', class_='breadcrumbs-container')
                categories = category_parent.find_all('span')
                category = categories[0].text
                subcategory = categories[1].text if len(categories) > 1 else categories[0].text

                prod_cells = soup.find_all('div', class_='product-description')

                for prod_cell in prod_cells:

                    prod_desc = prod_cell.find('h2', class_='product-title').text

                    product_name, quantity = process_text(prod_desc)
                    product_name = product_name.replace('\n', '')

                    if quantity == 'skip':
                        continue

                    price = prod_cell.find('span', class_='price-offer-now').text
                    ppu = prod_cell.find('span', class_='price-product')
                    price_per_unit = process_ppu(ppu.text) if ppu else compute_ppu(price, quantity)

                    # Write to the file
                    f.write(f'Category: {category}, Subcategory: {subcategory}, Name: {product_name}, Price: {price}, Quantity: {quantity}, Price per unit: {price_per_unit}\n')

                # Calculate new scroll height and compare with last scroll height
                new_height = driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height

            driver.quit()

            f.write('\n')

        except Exception as e:
            print('An error occurred:', e)

        iter += 1
        print('Progress = ', (iter) / len(urls) * 100, '%' )

print('Finished')