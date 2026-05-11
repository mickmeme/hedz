import json
import re
import time
import urllib.request
import urllib.parse
from datetime import datetime

CONTRACT   = '0xefed2a58cc6a5b81f9158b231847f005cf086c01'
API_KEY    = 'YOUR_SIMPLEHASH_KEY_HERE'  # free key at simplehash.com → Dashboard → API Keys
HTML_FILE  = 'index.html'
BASE_URL   = 'https://api.simplehash.com/api/v0'

def fetch_listings():
    listings = {}
    url = f"{BASE_URL}/nfts/listings/ethereum/{CONTRACT}?limit=50&order_by=price_asc"
    page = 0

    while url:
        req = urllib.request.Request(url, headers={
            'accept':    'application/json',
            'X-API-KEY': API_KEY,
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.load(resp)

        for item in data.get('listings', []):
            token_id = str(item.get('token_id', ''))
            if not token_id:
                continue
            price_raw = int(item.get('price', 0) or 0)
            decimals  = int(item.get('payment_token', {}).get('decimals', 18))
            symbol    = item.get('payment_token', {}).get('symbol', 'ETH')
            price     = price_raw / (10 ** decimals)

            if token_id not in listings or price < listings[token_id]['price']:
                listings[token_id] = {
                    'price':   round(price, 6),
                    'symbol':  symbol,
                    'mktName': item.get('marketplace_name', ''),
                    'mktIcon': item.get('marketplace_logo_url', ''),
                }

        url = data.get('next')  # SimpleHash returns full next-page URL or null
        page += 1
        print(f'  page {page}: {len(listings)} listings so far')
        if url:
            time.sleep(0.2)

    return listings

def update_html(listings):
    with open(HTML_FILE, 'r', encoding='utf-8') as f:
        html = f.read()

    js = json.dumps(listings, separators=(',', ':'))
    html = re.sub(
        r'// Run update_listings\.py to refresh this data\n  const LISTINGS = \{.*?\};',
        f'// Last updated: {datetime.now().strftime("%Y-%m-%d %H:%M")}\n  const LISTINGS = {js};',
        html,
        flags=re.DOTALL,
    )

    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(html)

if __name__ == '__main__':
    if API_KEY == 'YOUR_SIMPLEHASH_KEY_HERE':
        print('ERROR: Add your SimpleHash API key to this script first.')
        print('Get a free key at: simplehash.com → Dashboard → API Keys')
        exit(1)
    print('Fetching listings from SimpleHash...')
    listings = fetch_listings()
    print(f'Total: {len(listings)} listed tokens')
    update_html(listings)
    print(f'index.html updated — refresh the browser to see listings.')
