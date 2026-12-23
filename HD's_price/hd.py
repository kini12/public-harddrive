"""
This script will capture the evolution of the price of HD seagate ironwolf and wd red 

13.02.2022

v.0.3 - Improved version with better error handling and updated selectors

"""

from lxml import html
import requests
import time
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import os

def get_price_from_page(url, product_name, capacity):
    """
    Extract price from a digitec.ch page for a specific product.
    
    Args:
        url (str): The URL of the product page
        product_name (str): Name of the product (IronWolf or Red Plus)
        capacity (str): Capacity of the drive
    
    Returns:
        tuple: (capacity, product_name, price, timestamp) or (None, None, None, None) if failed
    """
    try:
        # Add headers to mimic a real browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        print(f"Fetching data for {product_name} {capacity}TB...")
        page = requests.get(url, headers=headers, timeout=15)
        page.raise_for_status()  # Raise an exception for bad status codes
        
        tree = html.fromstring(page.content)
        
        # Updated XPath selectors - these may need adjustment based on current digitec.ch structure
        price_xpath_selectors = [
            '//span[@class="price"]//strong/text()',  # Common selector for price
            '//div[@class="product-price"]//span/text()',  # Alternative selector
            '//span[contains(@class, "price")]//strong/text()',  # Another common pattern
            '//div[@data-testid="product-price"]//span/text()'  # Modern selector
        ]
        
        price = None
        
        # Try multiple XPath selectors in order of preference
        for xpath in price_xpath_selectors:
            try:
                price_elements = tree.xpath(xpath)
                if price_elements:
                    price = ''.join(price_elements).strip()
                    print(f"Found price using {xpath}: {price}")
                    break
            except Exception as e:
                print(f"XPath {xpath} failed: {e}")
                continue
        
        # If we still don't have a price, try to get any text that looks like a price
        if not price:
            # Try to find any element containing numbers and currency symbols
            all_text = tree.xpath('//text()')
            for text in all_text:
                if ('CHF' in text or 'Fr.' in text) and any(char.isdigit() for char in text):
                    price = text.strip()
                    print(f"Found price by pattern matching: {price}")
                    break
        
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
    Main function to scrape prices from digitec.ch for Seagate IronWolf and WD Red Plus drives.
    """
    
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
    
    # List to store all scraped data
    scraped_data = []
    
    print("Starting price scraping...")
    print(f"Attempting to scrape {len(products)} products...")
    
    # Scrape each product with progress indication
    for i, (url, product_name, capacity) in enumerate(products):
        print(f"\n[{i+1}/{len(products)}] Processing: {product_name} {capacity}TB")
        result = get_price_from_page(url, product_name, capacity)
        if result[0] is not None:  # Only add if we got valid data
            scraped_data.append(result)
    
    print("\nScraping completed.")
    
    # Prepare data for CSV
    csv_lines = []
    for capacity, product_name, price, timestamp in scraped_data:
        line = f"{timestamp},{capacity},{price},{product_name}"
        csv_lines.append(line)
    
    print("Concatenation done...")
    
    # Write to CSV file
    try:
        with open("HD.csv", "a") as text_file:
            for line in csv_lines:
                text_file.write(line + "\n")
        print("Data copied to the file...")
    except Exception as e:
        print(f"Error writing to CSV file: {e}")
    
    # Email reporting - get credentials from environment variables
    print("Attempting email report...")
    
    # Get email credentials from environment variables (better security)
    gmail_user = os.environ.get('GMAIL_USER')
    gmail_password = os.environ.get('GMAIL_PASSWORD') 
    recipient = os.environ.get('EMAIL_RECIPIENT')
    
    if not all([gmail_user, gmail_password, recipient]):
        print("Email credentials not found in environment variables. Skipping email report.")
        print("To enable email reporting, set these environment variables:")
        print("  GMAIL_USER: Your Gmail address")
        print("  GMAIL_PASSWORD: Your Gmail password or app-specific password")
        print("  EMAIL_RECIPIENT: Recipient email address")
        return
    
    # Prepare email content
    message_content = "Today's script results:\n\n"
    for capacity, product_name, price, timestamp in scraped_data:
        message_content += f"{timestamp} - {product_name} {capacity}TB: {price} CHF\n"
    
    msg = MIMEMultipart()
    msg['From'] = gmail_user
    msg['To'] = recipient
    msg['Subject'] = "HD's Price Report"
    msg.attach(MIMEText(message_content, 'plain'))
    
    try:
        mailServer = smtplib.SMTP('smtp.gmail.com', 587)
        mailServer.ehlo()
        mailServer.starttls()
        mailServer.ehlo()
        mailServer.login(gmail_user, gmail_password)
        mailServer.sendmail(gmail_user, recipient, msg.as_string())
        mailServer.close()
        print('Email sent successfully!')
    except Exception as e:
        print(f'Something went wrong with email: {e}')

if __name__ == "__main__":
    main()  

  