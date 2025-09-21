from woocommerce import API
from config import WC_API_URL, WC_API_KEY, WC_API_SECRET
import time

def get_wcapi():
    return API(
        url=WC_API_URL,
        consumer_key=WC_API_KEY,
        consumer_secret=WC_API_SECRET,
        version="wc/v3",
        timeout=30
    )
    
def fetch_all(endpoint, per_page=100):
    wcapi = get_wcapi()
    page = 1
    results = []
    
    while True:
        r = wcapi.get(endpoint, params={"per_page": per_page, "page": page})
        data = r.json()
        
        if not data or r.status_code != 200:
            break
        results.extend(data)
        
        if len(data) < per_page:
            break
        page += 1
        time.sleep(0.5)
        
    return results
        
def fetch_orders():
    return fetch_all("orders")

def fetch_products():
    return fetch_all("products")