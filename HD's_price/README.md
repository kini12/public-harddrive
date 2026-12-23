
# HD Price Scraper

This script scrapes pricing information for Seagate IronWolf and WD Red Plus hard drives from digitec.ch and saves the data to a CSV file.

## Features

- Scrapes prices for various drive capacities (4TB, 6TB, 8TB, 10TB, 12TB, 14TB, 16TB)
- Saves data to CSV format with date, capacity, price, and product type
- Optional email reporting functionality
- Error handling for network issues and parsing failures
- Comprehensive debugging information

## Requirements

Install the required dependencies:

```bash
pip install lxml requests beautifulsoup4 matplotlib
```

## Usage

Run the script:

```bash
python hd.py
```

The script will:
1. Scrape prices from digitec.ch for all specified drives
2. Save data to HD.csv
3. Optionally send an email report (if environment variables are set)

## Email Configuration

To enable email reporting, set these environment variables:
- `GMAIL_USER`: Your Gmail address
- `GMAIL_PASSWORD`: Your Gmail password or app-specific password  
- `EMAIL_RECIPIENT`: Recipient email address

## Troubleshooting

If the script hangs or fails to connect:

1. **Network Issues**: The script may be unable to connect to digitec.ch due to:
   - Network restrictions in your environment
   - Firewall/proxy blocking requests
   - Website anti-scraping measures

2. **Website Changes**: digitec.ch may have changed their website structure, requiring updated XPath selectors.

3. **Debugging**: The script includes detailed logging to help identify where issues occur.

## Note

The script uses multiple XPath selectors to handle potential changes in digitec.ch's website structure. If the script stops working, the XPath selectors may need updating.

## Testing

If you're having trouble running the script, try:
1. Running a simple connectivity test: `curl -I https://www.digitec.ch`
2. Testing with a minimal script that doesn't connect to digitec.ch
3. Checking if your environment allows outbound HTTP requests
