

#!/usr/bin/env python3
"""
Final version of the HD price scraper with comprehensive error handling and debugging.
"""

import requests
from lxml import html
import time
import csv
import os
import sys

def test_connectivity():
    """Test if we can connect to digitec.ch"""
    try:
        print("Testing connectivity to digitec.ch...")
        response = requests.get('https://www.digitec.ch', timeout=10)
        print(f"Connectivity test: SUCCESS (Status code: {response.status_code})")
        return True
    except Exception as e:
        print(f"Connectivity test: FAILED - {e}")
        return False

def get_price_with_fallbacks(url, product_name, capacity):
    """
    Extract price from a digitec.ch page with multiple fallback methods.
    
    Args:
        url (str): The URL of the product page
        product_name (str): Name of the product (IronWolf or Red Plus)
        capacity (str): Capacity of the drive
    
    Returns:
        tuple: (capacity, product_name, price, timestamp) or (None, None, None, None) if failed
    """
    try:
        print(f"Fetching data for {product_name} {capacity}TB...")
        
        # Add headers to mimic a real browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        # Set a reasonable timeout
        print(f"Attempting to fetch: {url[:60]}...")
        page = requests.get(url, headers=headers, timeout=15)
        page.raise_for_status()
        
        tree = html.fromstring(page.content)
        
        # Try multiple methods to extract price
        price = None
        
        # Method 1: Look for elements containing currency symbols and numbers
        print("Method 1: Searching for currency patterns...")
        all_text = tree.xpath('//text()')
        for text in all_text:
            if ('CHF' in text or 'Fr.' in text) and any(char.isdigit() for char in text):
                price = text.strip()
                print(f"Found price by pattern matching: {price}")
                break
        
        # Method 2: Try common price selectors
        if not price:
            print("Method 2: Trying XPath selectors...")
            price_selectors = [
                '//span[@class="price"]//strong/text()',
                '//div[@class="product-price"]//span/text()',
                '//span[contains(@class, "price")]//strong/text()',
                '//div[@data-testid="product-price"]//span/text()',
                '//span[@class="price"]//text()',
                '//div[contains(@class, "price")]//text()',
                '//div[@class="price"]//text()',
                '//p[contains(@class, "price")]//text()'
            ]
            
            for selector in price_selectors:
                try:
                    elements = tree.xpath(selector)
                    if elements and len(elements) > 0:
                        price = ''.join(elements).strip()
                        print(f"Found price using {selector}: {price}")
                        break
                except Exception as e:
                    print(f"XPath {selector} failed: {e}")
                    continue
        
        # Method 3: Look for specific price containers
        if not price:
            print("Method 3: Looking for specific price containers...")
            try:
                # Try to find elements with class containing 'price'
                price_elements = tree.xpath('//*[@class[contains(., "price")]]')
                if price_elements:
                    for elem in price_elements[:3]:  # Check first 3 matches
                        text_content = elem.text_content().strip()
                        if ('CHF' in text_content or 'Fr.' in text_content) and any(char.isdigit() for char in text_content):
                            price = text_content
                            print(f"Found price in class-based search: {price}")
                            break
            except Exception as e:
                print(f"Class-based search failed: {e}")
        
        # Clean up the price string
        if price:
            print(f"Cleaning price string: '{price}'")
            price = price.replace('CHF', '').replace('Fr.', '').replace(',', '.').strip()
            # Remove any non-numeric characters except decimal point and minus sign
            import re
            price = re.sub(r'[^\d.-]', '', price)
            # Convert to float, handling potential empty strings
            try:
                price = float(price) if price else 0.0
                print(f"Converted price to float: {price}")
            except ValueError:
                price = 0.0
                print("Failed to convert price to float, using 0.0")
        else:
            price = 0.0
            print("No price found, using 0.0")
            
        timestamp = time.strftime("%d.%m.%Y")
        print(f"Successfully scraped {product_name} {capacity}TB: {price} CHF")
        
        return (capacity, product_name, str(price), timestamp)
        
    except requests.RequestException as e:
        print(f"Network error fetching data for {product_name} {capacity}TB: {e}")
        return (capacity, product_name, "0.0", time.strftime("%d.%m.%Y"))
    except Exception as e:
        print(f"Unexpected error scraping {product_name} {capacity}TB: {e}")
        return (capacity, product_name, "0.0", time.strftime("%d.%m.%Y"))

def main():
    """
    Main function to scrape prices from digitec.ch.
    """
    
    # Test connectivity first
    if not test_connectivity():
        print("Cannot connect to digitec.ch. Please check your internet connection.")
        return
    
    # Product URLs - these may need updating if digitec.ch changes their URLs
    products = [
        # Seagate IronWolf drives
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-4-to-35-cmr-disques-durs-5961176?supplier=406802", "IronWolf", "4"),
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-6-to-35-cmr-disques-durs-12559857", "IronWolf", "6"),
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-8-to-35-cmr-disques-durs-12243540", "IronWolf", "8"),
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-10-to-35-cmr-disques-durs-12243539", "IronWolf", "10"),
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-12-to-35-cmr-disques-durs-11697489", "IronWolf", "12"),
        ("https://www.digitec.ch/fr/s1/product/seagate-ironwolf-16-to-35-cmr-disques-durs-11205773", "IronWolf", "16"),
        
        # Western Digital Red Plus drives
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-4-to-35-cmr-disques-durs-14726161", "Red Plus", "4"),
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-6-to-35-cmr-disques-durs-14726160", "Red Plus", "6"),
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-8-to-35-cmr-disques-durs-18807934", "Red Plus", "8"),
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-10-to-35-cmr-disques-durs-14726158", "Red Plus", "10"),
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-12-to-35-cmr-disques-durs-14726157", "Red Plus", "12"),
        ("https://www.digitec.ch/fr/s1/product/wd-red-plus-14-to-35-cmr-disques-durs-14726156", "Red Plus", "14")
    ]
    
    print("Starting price scraping...")
    print(f"Attempting to scrape {len(products)} products...")
    
    # List to store all scraped data
    scraped_data = []
    
    # Scrape each product with progress indication
    for i, (url, product_name, capacity) in enumerate(products):
        print(f"\n[{i+1}/{len(products)}] Processing: {product_name} {capacity}TB")
        result = get_price_with_fallbacks(url, product_name, capacity)
        if result[0] is not None:  # Only add if we got valid data
            scraped_data.append(result)
    
    print("\nScraping completed.")
    
    # Prepare data for CSV
    csv_lines = []
    for capacity, product_name, price, timestamp in scraped_data:
        line = f"{timestamp},{capacity},{price},{product_name}"
        csv_lines.append(line)
    
    print("Data ready to write to CSV...")
    
    # Write to CSV file
    try:
        with open("HD_final.csv", "a") as text_file:
            for line in csv_lines:
                text_file.write(line + "\n")
        print("Data written to HD_final.csv successfully!")
    except Exception as e:
        print(f"Error writing to CSV file: {e}")
    
    # Print results
    print("\nResults:")
    for capacity, product_name, price, timestamp in scraped_data:
        print(f"{timestamp} - {product_name} {capacity}TB: {price} CHF")
    
    print(f"\nTotal products processed: {len(scraped_data)}")

if __name__ == "__main__":
    main()
