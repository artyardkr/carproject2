import requests
from bs4 import BeautifulSoup

url = "https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid=40566987"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.encar.com/",
    "Cookie": "JSESSIONID=test" # Sometimes needed
}

try:
    resp = requests.get(url, headers=headers, timeout=10)
    print(f"Status: {resp.status_code}")
    
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    # Check for Inspector
    signs = soup.find_all('p', class_='sign')
    print(f"Signs found: {len(signs)}")
    for sign in signs:
        print(sign.get_text(strip=True))
        
    # Check for 'on' classes
    ons = soup.find_all('span', class_='on')
    print(f"'on' classes found: {len(ons)}")
    for on in ons[:5]:
        print(f" - {on.get_text(strip=True)}")
        
except Exception as e:
    print(f"Error: {e}")
