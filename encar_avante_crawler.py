import requests
import json
import pandas as pd
import time
import urllib.parse
from datetime import datetime

def crawl_avante(max_pages=5):
    """
    Crawls Encar.com specifically for Hyundai Avante listings.
    """
    base_url = "https://api.encar.com/search/car/list/general"
    
    # Headers
    headers = {
        "Referer": "https://www.encar.com/dc/dc_carsearchlist.do?carType=kor",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Connection": "keep-alive"
    }
    
    # Hardcoded Query for Hyundai Avante
    # (And.Hidden.N._.CarType.Y._.Manufacturer.현대._.Model.아반떼.)
    query = "(And.Hidden.N._.CarType.Y._.Manufacturer.현대._.Model.아반떼.)"
    
    print(f"Starting Avante crawl at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Query: {query}")
    
    all_cars = []
    limit = 20
    
    for page in range(max_pages):
        offset = page * limit
        sr_param = f"|ModifiedDate|{offset}|{limit}"
        
        params = {
            "count": "true",
            "q": query,
            "sr": sr_param
        }
        
        try:
            print(f"Fetching page {page + 1} (Offset: {offset})...")
            response = requests.get(base_url, headers=headers, params=params)
            
            if response.status_code != 200:
                print(f"Error: Received status code {response.status_code}")
                break
                
            data = response.json()
            
            if "SearchResults" not in data:
                print("No SearchResults found.")
                break
                
            results = data["SearchResults"]
            
            if not results:
                print("No more results found.")
                break
                
            for car in results:
                car_info = {
                    "Id": car.get("Id"),
                    "Manufacturer": car.get("Manufacturer"),
                    "Model": car.get("Model"),
                    "Badge": car.get("Badge"),
                    "BadgeDetail": car.get("BadgeDetail"),
                    "Year": car.get("Year"),
                    "FormYear": car.get("FormYear"),
                    "Mileage": car.get("Mileage"),
                    "Price": car.get("Price"),
                    "FuelType": car.get("FuelType"),
                    "Transmission": car.get("Transmission"),
                    "Color": car.get("Color"),
                    "OfficeCityState": car.get("OfficeCityState"),
                    "DetailUrl": f"http://www.encar.com/dc/dc_cardetailview.do?carid={car.get('Id')}"
                }
                all_cars.append(car_info)
            
            print(f"  - Found {len(results)} cars.")
            time.sleep(1)
            
        except Exception as e:
            print(f"An error occurred: {e}")
            break
            
    # Save to specific CSV
    if all_cars:
        df = pd.DataFrame(all_cars)
        filename = "encar_avante_results.csv"
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        print(f"\nCrawl completed. Saved {len(df)} cars to {filename}")
    else:
        print("\nNo data collected.")

if __name__ == "__main__":
    crawl_avante(max_pages=5)
