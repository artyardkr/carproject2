"""
[V3 변경 사항]
1. 실시간 저장 (Incremental Saving) 추가
   - V2의 병렬 크롤링 기능에 더해, 데이터를 수집하는 즉시 CSV 파일에 저장합니다.
   - 크롤링 중단 시에도 데이터 유실을 방지할 수 있습니다.

2. 중간부터 재개 기능 (Resume Support)
   - 완료된 페이지를 progress 파일에 기록합니다.
   - 중단 후 재실행 시 이미 완료된 페이지는 건너뜁니다.

3. 사용 방법
   - crawl_encar(max_pages=-1, workers=10) 호출 시 전체 데이터를 병렬로 수집하며 실시간으로 저장합니다.
"""

import requests
import json
import pandas as pd
import time
import urllib.parse
from datetime import datetime
import concurrent.futures
import random
import os

def fetch_page(page, limit, base_url, headers, params):
    """
    Helper function to fetch a single page.
    """
    offset = page * limit
    # Construct the 'sr' parameter: |ModifiedDate|offset|limit
    sr_param = f"|ModifiedDate|{offset}|{limit}"
    
    # Update params with specific sr for this page
    page_params = params.copy()
    page_params["sr"] = sr_param
    
    try:
        # Random sleep to avoid aggressive blocking (2 to 4 seconds, avg 3)
        time.sleep(random.uniform(2.0, 4.0))

        response = requests.get(base_url, headers=headers, params=page_params, timeout=10)

        if response.status_code == 407:
            # Proxy authentication required - being rate limited
            print(f"Rate limited on page {page}, waiting 10 seconds...")
            time.sleep(10)
            return []

        if response.status_code != 200:
            print(f"Error on page {page}: Status {response.status_code}")
            return []
            
        data = response.json()
        
        if "SearchResults" not in data:
            return []
            
        results = data["SearchResults"]
        if not results:
            return []
            
        cars = []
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
            cars.append(car_info)
            
        print(f"  - Page {page} fetched ({len(cars)} cars)")
        return cars
        
    except Exception as e:
        print(f"Exception on page {page}: {e}")
        return []

def crawl_encar(max_pages=100, workers=10):
    """
    Crawls Encar.com car listings using parallel requests and incremental saving.

    Args:
        max_pages (int): Maximum number of pages to crawl. Set to -1 to crawl ALL pages.
        workers (int): Number of parallel threads.
    """
    base_url = "https://api.encar.com/search/car/list/general"

    headers = {
        "Referer": "https://www.encar.com/dc/dc_carsearchlist.do?carType=kor",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Connection": "keep-alive"
    }

    base_query = "(And.Hidden.N._.CarType.Y.)"
    limit = 20

    filename = "encar_results_v3.csv"
    progress_file = "encar_progress.txt"

    print(f"Starting parallel crawl (V3) at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 1. Load completed pages from progress file
    completed_pages = set()
    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            completed_pages = set(int(line.strip()) for line in f if line.strip())
        print(f"Resuming: {len(completed_pages)} pages already completed")

    # 2. Determine total pages
    total_count = 0
    if max_pages == -1:
        print("Fetching total count...")
        try:
            params = {
                "count": "true",
                "q": base_query,
                "sr": f"|ModifiedDate|0|1"
            }
            response = requests.get(base_url, headers=headers, params=params)
            data = response.json()
            total_count = data.get("Count", 0)
            print(f"Total cars found: {total_count}")

            import math
            max_pages = math.ceil(total_count / limit)
            print(f"Will crawl {max_pages} pages using {workers} workers.")

        except Exception as e:
            print(f"Error fetching total count: {e}")
            return

    # 3. Base params for workers
    base_params = {
        "count": "true",
        "q": base_query
    }

    total_saved = 0
    # Check if CSV already exists (resume mode)
    first_batch = not os.path.exists(filename)

    # 4. Filter out completed pages
    pages_to_crawl = [page for page in range(max_pages) if page not in completed_pages]
    remaining = len(pages_to_crawl)

    if remaining == 0:
        print("All pages already completed!")
        return filename

    print(f"Remaining pages to crawl: {remaining}/{max_pages}")

    # 5. Parallel Execution
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        # Submit only remaining tasks
        future_to_page = {
            executor.submit(fetch_page, page, limit, base_url, headers, base_params): page
            for page in pages_to_crawl
        }

        # Process results as they complete
        completed = 0
        for future in concurrent.futures.as_completed(future_to_page):
            page = future_to_page[future]
            try:
                cars = future.result()
                if cars:
                    df_chunk = pd.DataFrame(cars)

                    # Save incrementally
                    if first_batch:
                        # First batch: Write with BOM (utf-8-sig) and Header
                        df_chunk.to_csv(filename, index=False, encoding="utf-8-sig", mode='w')
                        first_batch = False
                    else:
                        # Subsequent batches: Append (mode='a'), No Header, Normal UTF-8 (BOM already exists)
                        df_chunk.to_csv(filename, index=False, encoding="utf-8", mode='a', header=False)

                    total_saved += len(cars)

                    # Record completed page ONLY if data was saved
                    with open(progress_file, 'a') as f:
                        f.write(f"{page}\n")

                    completed += 1
                    if completed % 10 == 0:
                        print(f"Progress: {completed}/{remaining} pages completed. ({total_saved} cars saved)")
                else:
                    # No data retrieved (error or empty page)
                    print(f"Page {page} skipped (no data) - will retry next run")

            except Exception as exc:
                print(f"Page {page} generated an exception: {exc} - will retry next run")

    print(f"\nCrawl completed. Saved {total_saved} cars to {filename}")
    return filename

if __name__ == "__main__":
    # Set max_pages to -1 to crawl ALL data
    # Set workers to control speed (e.g., 3 or 5)
    crawl_encar(max_pages=-1, workers=5) 
