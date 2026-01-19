import requests
from bs4 import BeautifulSoup

url = "https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid=39604984"

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.encar.com/",
    "Cookie": "JSESSIONID=test"
}

print(f"Requesting: {url}")
print("Headers:", headers)

try:
    resp = requests.get(url, headers=headers, timeout=10)
    print(f"\nResponse Status: {resp.status_code}")
    print("Response Headers:", resp.headers)
    
    if resp.status_code == 200:
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Check for "침수" text in the raw HTML
        print("\n--- Searching for '침수' in HTML ---")
        if '침수' in resp.text:
            print("'침수' text found in response.")
            # Find context
            indices = [i for i in range(len(resp.text)) if resp.text.startswith('침수', i)]
            for i in indices:
                start = max(0, i - 50)
                end = min(len(resp.text), i + 50)
                print(f"Context: ...{resp.text[start:end]}...")
        else:
            print("'침수' text NOT found in response.")

        # Check the specific table row for flood history
        print("\n--- Inspecting '특별이력' Table Row ---")
        tables = soup.find_all('table')
        found = False
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                if '특별이력' in row.get_text():
                    print("Found '특별이력' row:")
                    print(row.prettify())
                    found = True
                    
                    # Check for selected class
                    on_spans = row.find_all('span', class_='on')
                    if on_spans:
                        print("Selected items (class='on'):", [s.get_text(strip=True) for s in on_spans])
                    else:
                        print("No items selected (class='on').")
        
        if not found:
            print("'특별이력' row not found in any table.")

except Exception as e:
    print(f"Error: {e}")
