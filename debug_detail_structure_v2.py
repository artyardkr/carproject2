import requests
import re
import json

car_id = "40841427"
url = f"https://fem.encar.com/cars/detail/{car_id}"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

resp = requests.get(url, headers=headers)
match = re.search(r'__PRELOADED_STATE__\s*=\s*(\{.*?\});?\s*</script>', resp.text, re.DOTALL)

if match:
    data = json.loads(match.group(1))
    base = data.get('cars', {}).get('base', {})
    
    print("\n[Contact Info]:", base.get('contact'))
    
    # Check other potential fields for description
    print("\n[Manage]:", base.get('manage'))
    print("\n[Contents]:", base.get('contents'))
    print("\n[Condition]:", base.get('condition'))
    
    # Check if description is in advertisement under a different key
    print("\n[OneLineText]:", base.get('advertisement', {}).get('oneLineText'))
