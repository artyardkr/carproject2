"""
[V6 변경 사항]
1. 성능기록부 상세 정보 추가 수집 (Requests 사용)
   - 점검자 (Inspector)
   - 고지자 (Notifier)
   - 점검일자 (Date)
   - 각 항목별 실제 상태 (Bold/Selected items - class='on')
2. 안정성 개선
   - 502 Bad Gateway 에러 해결을 위해 쿠키 추가 및 대기 시간 적용
   - **중요**: 성능기록부는 carId가 아닌 vehicleId로 조회해야 함 (Detail에서 추출)

사용법: python encar_crawler_v6.py <car_id>
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import sys
import time

class EncarCrawlerV6:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive",
        }
        self.session.headers.update(self.headers)
        self.timeout = 30
        
        self.option_codes = {
            "001": "에어백(운전석)", "004": "에어백(조수석)", "005": "에어백(사이드)",
            "006": "ABS", "007": "자동변속기", "008": "파워스티어링",
            "022": "네비게이션", "023": "후방카메라", "027": "스마트키",
            "014": "선루프", "015": "가죽시트", "017": "열선시트(앞)",
        }

    def get_car_detail_with_options(self, car_id: str):
        url = f"https://fem.encar.com/cars/detail/{car_id}"
        print(f"\n[차량 상세 + 옵션] {url}")
        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code != 200: return None
            
            match = re.search(r'__PRELOADED_STATE__\s*=\s*(\{.*?\});?\s*</script>', resp.text, re.DOTALL)
            if not match: return None
            
            data = json.loads(match.group(1))
            cars = data.get('cars', {})
            base = cars.get('base', {})
            if not base: return None
            
            category = base.get('category', {})
            spec = base.get('spec', {})
            advertisement = base.get('advertisement', {})
            
            result = {
                'carId': base.get('vehicleId'), # 이것이 실제 vehicleId
                'manufacturer': category.get('manufacturerName'),
                'model': category.get('modelName'),
                'grade': category.get('gradeName'),
                'gradeDetail': category.get('gradeDetailName'),
                'yearMonth': category.get('yearMonth'),
                'formYear': category.get('formYear'),
                'price': advertisement.get('price'),
                'mileage': spec.get('mileage'),
                'fuel': spec.get('fuelName'),
                'transmission': spec.get('transmissionName'),
            }
            
            options_data = base.get('options', {})
            option_codes = options_data.get('standard', [])
            result['optionCodes'] = option_codes
            
            print(f"  ✅ 차량정보: {result['manufacturer']} {result['model']} {result['grade']}")
            print(f"  🔑 Vehicle ID: {result['carId']}")
            return result
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_insurance_history(self, car_id: str):
        url = f"https://car.encar.com/history?carId={car_id}"
        print(f"\n[보험이력] {url}")
        try:
            resp = self.session.get(url, timeout=self.timeout)
            if resp.status_code != 200: return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            next_data = soup.find('script', id='__NEXT_DATA__')
            if not next_data: return None
            
            data = json.loads(next_data.string)
            props = data.get('props', {}).get('pageProps', {})
            ui_data = props.get('uiData', {})
            intro = ui_data.get('intro', {})
            
            result = {
                'carNum': intro.get('carNum'),
                'summary': ui_data.get('summary'),
                'total': ui_data.get('total'),
            }
            print(f"  ✅ 보험이력: {result['summary']}")
            return result
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_inspection_record(self, vehicle_id: str):
        # car_id가 아니라 vehicle_id를 사용해야 함
        url = f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={vehicle_id}"
        print(f"\n[성능기록부] {url}")
        
        time.sleep(2)
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.encar.com/",
            "Cookie": "JSESSIONID=test"
        }
        
        retry_count = 0
        max_retries = 3
        
        while retry_count < max_retries:
            try:
                resp = requests.get(url, headers=headers, timeout=self.timeout)
                
                if resp.status_code == 200:
                    break
                
                print(f"  ⚠️ Status: {resp.status_code} (재시도 {retry_count+1}/{max_retries})")
                time.sleep(2)
                retry_count += 1
                
            except Exception as e:
                print(f"  ⚠️ 에러: {e} (재시도 {retry_count+1}/{max_retries})")
                time.sleep(2)
                retry_count += 1
        
        if retry_count == max_retries:
            print("  ❌ 최대 재시도 횟수 초과")
            return None
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        result = {}
        
        # 1. 점검자/고지자/날짜 추출
        boxst = soup.find('div', class_='boxst')
        if boxst:
            signs = boxst.find_all('p', class_='sign')
            for sign in signs:
                label = sign.find('em', class_='txt_left')
                value = sign.find('span')
                if label and value:
                    key = label.get_text(strip=True)
                    val = value.get_text(strip=True)
                    if "점검자" in key:
                        result['inspector'] = val
                    elif "고지자" in key:
                        result['notifier'] = val
            
            date_p = boxst.find('p', class_='date')
            if date_p:
                result['inspectionDate'] = date_p.get_text(strip=True)
        
        print(f"  ✅ 점검자: {result.get('inspector', 'N/A')}")
        print(f"  ✅ 고지자: {result.get('notifier', 'N/A')}")
        print(f"  ✅ 점검일: {result.get('inspectionDate', 'N/A')}")
        
        # 2. 테이블 데이터 및 선택된 항목(Bold/On) 추출
        tables = soup.find_all('table')
        result['tables'] = []
        
        for i, table in enumerate(tables):
            table_data = []
            rows = table.find_all('tr')
            for row in rows:
                row_info = {}
                
                # 헤더/라벨
                th = row.find('th')
                if th:
                    row_info['label'] = th.get_text(strip=True)
                
                # 값 (선택된 항목 찾기)
                tds = row.find_all('td')
                values = []
                for td in tds:
                    # 1) class="on" 인 span 찾기 (이게 Bold/Selected)
                    on_spans = td.find_all('span', class_='on')
                    if on_spans:
                        selected = [s.get_text(strip=True) for s in on_spans]
                        values.append(f"Selected: {', '.join(selected)}")
                    else:
                        # 2) 텍스트만 있는 경우
                        text = td.get_text(strip=True)
                        if text:
                            values.append(text)
                
                if values:
                    row_info['value'] = values
                    table_data.append(row_info)
            
            if table_data:
                result['tables'].append(table_data)
        
        # 3. 주요 상태 요약 (class="txt_state on")
        states = soup.find_all('span', class_='txt_state on')
        result['summaryStates'] = [s.get_text(strip=True) for s in states]
        
        # 4. 사고/수리 부위 (그림 영역)
        repair_area = soup.find('div', class_='detail_inspection_view')
        if repair_area:
            repairs = []
            for li in repair_area.find_all('li'):
                part = li.find('strong', class_='tit_part')
                status = li.find('span')
                if part and status:
                    repairs.append(f"{part.get_text(strip=True)}: {status.get_text(strip=True)}")
            result['repairs'] = repairs
            if repairs:
                print(f"  ⚠️ 수리내역: {repairs}")

        return result

    def get_all_info(self, car_id: str):
        print("=" * 60)
        print(f"엔카 차량 정보 수집 v6: {car_id}")
        print("=" * 60)
        
        # 1. 상세 정보에서 vehicleId 추출
        detail = self.get_car_detail_with_options(car_id)
        if not detail:
            print("❌ 상세 정보를 가져오지 못해 중단합니다.")
            return None
            
        vehicle_id = str(detail.get('carId'))
        
        # 2. 보험이력 (car_id 사용 - Next.js 페이지는 carId 사용 가능)
        # 하지만 내부적으로 vehicleId를 쓸 수도 있으니 확인 필요. 보통 carId(광고ID)로 됨.
        insurance = self.get_insurance_history(vehicle_id) # vehicleId로 시도 (보통 둘 다 됨)
        
        # 3. 성능기록부 (vehicle_id 필수)
        inspection = self.get_inspection_record(vehicle_id)
        
        result = {
            'car_id': car_id,
            'vehicle_id': vehicle_id,
            'detail': detail,
            'insurance': insurance,
            'inspection': inspection,
        }
        
        print("\n" + "=" * 60)
        print("수집 완료!")
        print("=" * 60)
        return result

def main():
    if len(sys.argv) < 2:
        car_id = "40566987"
    else:
        car_id = sys.argv[1]
    
    crawler = EncarCrawlerV6()
    result = crawler.get_all_info(car_id)
    
    output_file = f"encar_{car_id}_v6.json"
    if result:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2, default=str)
        print(f"\n📁 결과 저장: {output_file}")

if __name__ == "__main__":
    main()
