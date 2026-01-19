import requests
from bs4 import BeautifulSoup
import re

url = "https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid=39604984"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.encar.com/",
    "Cookie": "JSESSIONID=test"
}

print(f"Fetching {url}...")
resp = requests.get(url, headers=headers)

if resp.status_code == 200:
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    # Look for the visual inspection area
    # Based on previous knowledge, it might be in 'detail_inspection_view' or similar
    
    print("\n--- Searching for Visual Inspection Data ---")
    
    # Try to find the specific parts mentioned in the image
    keywords = ["후드", "프론트 휀더", "쿼터 패널", "인사이드 패널", "휠하우스"]
    
    for keyword in keywords:
        print(f"\nSearching for '{keyword}':")
        elements = soup.find_all(string=re.compile(keyword))
        for el in elements:
            parent = el.parent
            # Print parent and its parent to see context (classes, structure)
            print(f"  Found in: {parent.name} (class: {parent.get('class')})")
            print(f"  Parent: {parent.parent.name} (class: {parent.parent.get('class')})")
            print(f"  HTML snippet: {parent.parent.prettify()[:200]}...")

    # Dump Script 5 content
    print("\n--- Dumping Script 5 Content ---")
    scripts = soup.find_all('script')
    if len(scripts) > 5:
        script_content = scripts[5].string
        if script_content:
            with open('debug_script_content.js', 'w') as f:
                f.write(script_content)
            print("Saved Script 5 content to debug_script_content.js")
        else:
            print("Script 5 is empty.")
    else:
        print("Script 5 not found.")

