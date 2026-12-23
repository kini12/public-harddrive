
#!/usr/bin/env python3
"""
Simple version of the HD price scraper to test connectivity and basic functionality.
"""

import requests
from lxml import html
import time
import csv
import os

def get_simple_price(url, product_name, capacity):
    """
    Simple function to extract price from a digitec.ch page.
    
    Args:
        url (str): The URL of the product page
        product_name (str): Name of the product (IronWolf or Red Plus)
        capacity (str): Capacity of the drive
    
    Returns:
        tuple: (capacity, product_name, price, timestamp) or (None, None, None, None) if failed
    """
    try:
        print(f"Fetching data for {product_name} {capacity}TB from {url[:50]}...")
        
        # Add headers to mimic a real browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Set a reasonable timeout
        page = requests.get(url, headers=headers, timeout=15)
        page.raise_for_status()
        
        tree = html.fromstring(page.content)
        
        # Try to find price in various ways
        price = None
        
        # Method 1: Look for elements containing currency symbols and numbers
        all_text = tree.xpath('//text()')
        for text in all_text:
            if ('CHF' in text or 'Fr.' in text) and any(char.isdigit() for char in text):
                price = text.strip()
                print(f"Found price by pattern matching: {price}")
                break
        
        # Method 2: Try common price selectors
        if not price:
            price_selectors = [
                '//span[@class="price"]//strong/text()',
                '//div[@class="product-price"]//span/text()',
                '//span[contains(@class, "price")]//strong/text()',
                '//div[@data-testid="product-price"]//span/text()',
                '//span[@class="price"]//text()',
                '//div[contains(@class, "price")]//text()'
            ]
            
            for selector in price_selectors:
                try:
                    elements = tree.xpath(selector)
                    if elements:
                        price = ''.join(elements).strip()
                        print(f"Found price using {selector}: {price}")
                        break
                except Exception as e:
                    print(f"XPath {selector} failed: {e}")
                    continue
        
        # Clean up the price string
        if price:
            price = price.replace('CHF', '').replace('Fr.', '').replace(',', '.').strip()
            # Remove any non-numeric characters except decimal point and minus sign
            import re
            price = re.sub(r'[^\d.-]', '', price)
            # Convert to float, handling potential empty strings
            try:
                price = float(price) if price else 0.0
            except ValueError:
                price = 0.0
        else:
            price = 0.0
            
        timestamp = time.strftime("%d.%m.%Y")
        print(f"Successfully scraped {product_name} {capacity}TB: {price} CHF")
        
        return (capacity, product_name, str(price), timestamp)
        
    except requests.RequestException as e:
        print(f"Error fetching data for {product_name} {capacity}TB: {e}")
        return (capacity, product_name, "0.0", time.strftime("%d.%m.%Y"))
    except Exception as e:
        print(f"Unexpected error scraping {product_name} {capacity}TB: {e}")
        return (capacity, product_name, "0.0", time.strftime("%d.%m.%Y"))

def main():
    """
    Main function to test the scraper with a few products.
    """
    
    # Test with just a couple of products first
    products = [
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-4-to-35-cmr-disques-durs-5961176?supplier=406802", "IronWolf", "4"),
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-4-to-35-cmr-disques-durs-14726161", "Red Plus", "4")
    ]
    
    print("Starting simple price scraping test...")
    
    # List to store all scraped data
    scraped_data = []
    
    # Scrape each product
    for url, product_name, capacity in products:
        result = get_simple_price(url, product_name, capacity)
        if result[0] is not None:  # Only add if we got valid data
            scraped_data.append(result)
    
    print("Scraping test completed.")
    
    # Prepare data for CSV
    csv_lines = []
    for capacity, product_name, price, timestamp in scraped_data:
        line = f"{timestamp},{capacity},{price},{product_name}"
        csv_lines.append(line)
    
    print("Data ready to write to CSV...")
    
    # Write to CSV file
    try:
        with open("HD_simple.csv", "a") as text_file:
            for line in csv_lines:
                text_file.write(line + "\n")
        print("Data written to HD_simple.csv successfully!")
    except Exception as e:
        print(f"Error writing to CSV file: {e}")
    
    # Print results
    print("\nResults:")
    for capacity, product_name, price, timestamp in scraped_data:
        print(f"{timestamp} - {product_name} {capacity}TB: {price} CHF")

if __name__ == "__main__":
    main()
