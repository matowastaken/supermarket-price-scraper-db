from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import datetime
import re

def process_text(text):
    # Find all numbers in the string
    numbers = [float(n.replace(',', '.')) for n in re.findall(r'\d+,\d+|\d+', text)]
    # Find the unit in the string (g, Kg, L, or ml)
    unit = re.search(r'(g|kg|L|ml)', text)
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
        # Convert g to kg and ml to L
    if unit == 'g':
        result /= 1000
        unit = 'kg'
    elif unit == 'ml':
        result /= 1000
        unit = 'L'
    # Return the result along with the unit
    return f'{result}{unit}'

##########################################################
today = datetime.date.today()
str_today = str(today)

with open('mercadona/products_mercadona_' + str_today + '.txt', 'w') as f:

    f.write(f"Today's date: {today}\n")

    cat_nums = [112, 115, 116, 117, 156, 163, 158, 159, 161, 162, 135, 133, 132, 118, 121, 120, 89, 95, 92, 97, 90, 164, 181, 174, 168, 170, 173, 171, 169, 86, 81, 83, 84, 88, 46, 38, 47, 37, 42, 43, 44, 40, 45, 78, 80, 79, 48, 52, 49, 51, 50, 58, 54, 56, 53, 147, 148, 154, 155, 150, 149, 151, 884, 152, 145, 122, 123, 127, 130, 129, 126, 27, 28, 29, 77, 72, 75, 32, 34, 31, 36, 789, 65, 66, 69, 59, 60, 62, 64, 68, 897, 138, 140, 142, 105, 110, 111, 106, 103, 109, 108, 104, 107, 99, 100, 143, 98]
    iter = 0
    for i in cat_nums:
        iter += 1
        print('Progress = ', (iter) / len(cat_nums) * 100, '%' )
        driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()))

        try:
            url = "https://tienda.mercadona.es/categories/" + str(i)


            driver.get(url)

            # Wait up to 10 seconds for the content of the "content" div to load
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "content")))

            soup = BeautifulSoup(driver.page_source, 'html.parser')

            root_div = soup.find('div', id='root')
            category_parent = root_div.find('li', class_='category-menu__item open')
            category = category_parent.find('label', class_='subhead1-r').text
            subcategory = root_div.find('h1', class_='category-detail__title title1-b').text
            product = root_div.find_all('h4', class_='subhead1-r product-cell__description-name')
            price = root_div.find_all('p', class_=['product-price__unit-price subhead1-b', 'product-price__unit-price subhead1-b product-price__unit-price--discount'])
            quantity = root_div.find_all('span', class_='footnote1-r')

            # Process the text of the quantity tags
            prev_parent = None
            current_text = ''
            parent_texts = []
            for tag in quantity:
                if tag.parent is prev_parent:
                    current_text += tag.text
                else:
                    if current_text:  # if current_text is not empty
                        parent_texts.append(process_text(current_text))
                    current_text = tag.text
                prev_parent = tag.parent
            # append the last string
            if current_text:
                parent_texts.append(process_text(current_text))


            for product, price_text, quantity_text in zip(product, price, parent_texts):
                # Extract the numeric part from the price and quantity text
                price_number = float(re.search(r'\d+\,\d+|\d+', price_text.text.strip()).group().replace(',', '.'))
                quantity_number = float(re.search(r'\d+\.\d+|\d+', quantity_text).group())
                # Calculate the price per kg or L
                price_normalized = round(price_number / quantity_number, 2)
                # Write to the file
                f.write(f'Category: {category}, Subcategory: {subcategory}, Name: {product.text.strip()}, Price: {price_text.text.strip()[:-1]}, Quantity: {quantity_text}, Price per unit: {price_normalized}\n')

            f.write('\n')

            driver.quit()

        except Exception as e:
            print('An error occurred:', e)

print('Finished')