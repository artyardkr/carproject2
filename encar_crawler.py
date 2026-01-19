import requests
import json
import pandas as pd
import time
import urllib.parse
from datetime import datetime

def crawl_encar(max_pages=5):
    """
    Crawls Encar.com car listings using the internal API.
    
    Args:
        max_pages (int): Maximum number of pages to crawl. Set to -1 to crawl ALL pages.
    """
    base_url = "https://api.encar.com/search/car/list/general"
    
    # Headers are critical for the request to succeed
    headers = {
        "Referer": "https://www.encar.com/dc/dc_carsearchlist.do?carType=kor",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Connection": "keep-alive"
    }
    
    # Base query for all Korean cars: (And.Hidden.N._.CarType.Y.)
    base_query = "(And.Hidden.N._.CarType.Y.)"
    
    all_cars = []
    limit = 20
    
    print(f"Starting crawl at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # First request to get total count if max_pages is -1
    total_count = 0
    if max_pages == -1:
        print("Fetching total count...")
        try:
            # Fetch just 1 item to get the Count
            params = {
                "count": "true",
                "q": base_query,
                "sr": f"|ModifiedDate|0|1"
            }
            response = requests.get(base_url, headers=headers, params=params)
            data = response.json()
            total_count = data.get("Count", 0)
            print(f"Total cars found: {total_count}")
            
            # Calculate required pages
            import math
            max_pages = math.ceil(total_count / limit)
            print(f"Will crawl {max_pages} pages to get all data.")
            
        except Exception as e:
            print(f"Error fetching total count: {e}")
            return

    for page in range(max_pages):
        offset = page * limit
        
        # Construct the 'sr' parameter: |ModifiedDate|offset|limit
        # It needs to be URL encoded. | becomes %7C
        sr_param = f"|ModifiedDate|{offset}|{limit}"
        
        params = {
            "count": "true",
            "q": base_query,
            "sr": sr_param
        }
        
        try:
            print(f"Fetching page {page + 1}/{max_pages} (Offset: {offset})...")
            response = requests.get(base_url, headers=headers, params=params)
            
            if response.status_code != 200:
                print(f"Error: Received status code {response.status_code}")
                print(response.text)
                break
                
            data = response.json()
            
            # Check if we have search results
            if "SearchResults" not in data:
                print("No SearchResults found in response.")
                break
                
            results = data["SearchResults"]
            
            if not results:
                print("No more results found.")
                break
                
            for car in results:
                # Extract relevant fields
                car_info = {
                    "Id": car.get("Id"),
                    "Manufacturer": car.get("Manufacturer"),
                    "Model": car.get("Model"),
                    "Badge": car.get("Badge"),
                    "BadgeDetail": car.get("BadgeDetail"),
                    "Year": car.get("Year"), # Registration YYYYMM
                    "FormYear": car.get("FormYear"), # Model Year
                    "Mileage": car.get("Mileage"),
                    "Price": car.get("Price"), # In 10,000 KRW
                    "FuelType": car.get("FuelType"),
                    "Transmission": car.get("Transmission"),
                    "Color": car.get("Color"),
                    "OfficeCityState": car.get("OfficeCityState"),
                    "DetailUrl": f"http://www.encar.com/dc/dc_cardetailview.do?carid={car.get('Id')}"
                }
                all_cars.append(car_info)
            
            # print(f"  - Found {len(results)} cars.")
            
            # Respectful delay
            time.sleep(1)
            
        except Exception as e:
            print(f"An error occurred: {e}")
            break
            
    # Save to CSV
    if all_cars:
        df = pd.DataFrame(all_cars)
        filename = "encar_results.csv"
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        print(f"\nCrawl completed. Saved {len(df)} cars to {filename}")
        return filename
    else:
        print("\nNo data collected.")
        return None

if __name__ == "__main__":
    # Set max_pages to -1 to crawl ALL data (Warning: Takes a long time)
    # Set to a number (e.g., 5) for testing
    crawl_encar(max_pages=3)
