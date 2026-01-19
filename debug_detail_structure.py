import requests
import re
import json

car_id = "40841427"
url = f"https://fem.encar.com/cars/detail/{car_id}"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Fetching {url}...")
resp = requests.get(url, headers=headers)

match = re.search(r'__PRELOADED_STATE__\s*=\s*(\{.*?\});?\s*</script>', resp.text, re.DOTALL)
if match:
    data = json.loads(match.group(1))
    cars = data.get('cars', {})
    base = cars.get('base', {})
    
    print("\n[Base Keys]:", list(base.keys()))
    if 'photos' in base:
        print(f"  - Photos found: {len(base['photos'])} items")
        print(f"  - Sample: {base['photos'][0]}")
        
    adv = base.get('advertisement', {})
    print("\n[Advertisement Keys]:", list(adv.keys()))
    if 'note' in adv:
        print(f"  - Note found (Length: {len(adv['note'])})")
    if 'description' in adv:
        print(f"  - Description found")

    # Check for dealer info
    print("\n[Dealer Info Search]")
    if 'seller' in base:
        print("  - Seller object found in base")
        print("  - Keys:", list(base['seller'].keys()))
else:
    print("No PRELOADED_STATE found")
