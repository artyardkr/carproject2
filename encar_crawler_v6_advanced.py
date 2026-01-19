"""
[V6 변경 사항]
1. Anti-Bot 기능 강화
   - 3단계 레벨 (low/medium/high) 지원
   - User-Agent 로테이션
   - 랜덤 지연 (Random Delay)
   - Rate Limiting (요청 제한)
   - 자동 에러 처리 및 재시도 (Exponential Backoff)
2. 성능기록부 상세 정보 수집
   - 점검자, 고지자, 점검일자
   - 각 항목별 실제 상태 (Bold/Selected items)
3. 안정성 개선
   - 502 Bad Gateway 등 에러 상황 대응

사용법:
    crawler = EncarCrawlerV6(anti_bot_level='medium')
    result = crawler.get_all_info(car_id)
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import sys
import time
import random
from datetime import datetime, timedelta

class EncarCrawlerV6:
    # User-Agent 목록 (최신 브라우저 위주)
    USER_AGENTS = [
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0"
    ]

    # 레벨별 설정
    CONFIG = {
        'low': {
            'delay_min': 1.0,
            'delay_max': 2.0,
            'max_retries': 2,
            'requests_per_minute': 60
        },
        'medium': {
            'delay_min': 2.0,
            'delay_max': 5.0,
            'max_retries': 3,
            'requests_per_minute': 20
        },
        'high': {
            'delay_min': 5.0,
            'delay_max': 10.0,
            'max_retries': 5,
            'requests_per_minute': 10
        }
    }

    def __init__(self, anti_bot_level='medium'):
        """
        Args:
            anti_bot_level (str): 'low', 'medium', 'high' 중 선택
        """
        if anti_bot_level not in self.CONFIG:
            print(f"⚠️ Unknown level '{anti_bot_level}', defaulting to 'medium'")
            anti_bot_level = 'medium'
            
        self.level = anti_bot_level
        self.config = self.CONFIG[anti_bot_level]
        self.session = requests.Session()
        self.last_request_time = datetime.min
        self.request_count = 0
        self.start_time = datetime.now()
        
        print(f"🛡️ EncarCrawlerV6 Initialized (Level: {self.level.upper()})")
        print(f"   - Delay: {self.config['delay_min']}~{self.config['delay_max']} sec")
        print(f"   - Rate Limit: {self.config['requests_per_minute']} req/min")

    def _get_random_user_agent(self):
        return random.choice(self.USER_AGENTS)

    def _random_sleep(self):
        """설정된 범위 내에서 랜덤하게 대기"""
        sleep_time = random.uniform(self.config['delay_min'], self.config['delay_max'])
        print(f"   💤 Sleeping {sleep_time:.2f}s...", end='\r')
        time.sleep(sleep_time)
        print(" " * 20, end='\r') # Clear line

    def _check_rate_limit(self):
        """분당 요청 수 제한 확인"""
        now = datetime.now()
        elapsed = (now - self.start_time).total_seconds()
        
        # 1분이 지났으면 카운터 리셋
        if elapsed > 60:
            self.start_time = now
            self.request_count = 0
            
        if self.request_count >= self.config['requests_per_minute']:
            wait_time = 60 - elapsed + 1
            if wait_time > 0:
                print(f"\n   ⏳ Rate limit reached. Waiting {wait_time:.1f}s...")
                time.sleep(wait_time)
                self.start_time = datetime.now()
                self.request_count = 0

    def _request(self, method, url, **kwargs):
        """안전한 요청 래퍼 (재시도, 헤더 로테이션, 지연 포함)"""
        self._check_rate_limit()
        self._random_sleep()
        
        # 헤더 설정 (User-Agent 로테이션)
        headers = kwargs.get('headers', {})
        if 'User-Agent' not in headers:
            headers['User-Agent'] = self._get_random_user_agent()
        
        # 기본 헤더 추가
        default_headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive",
        }
        headers.update(default_headers)
        kwargs['headers'] = headers
        
        retry_count = 0
        max_retries = self.config['max_retries']
        
        while retry_count <= max_retries:
            try:
                response = self.session.request(method, url, timeout=30, **kwargs)
                self.request_count += 1
                
                # 차단 의심 상태 코드 확인
                if response.status_code == 429:
                    print(f"\n   ⚠️ 429 Too Many Requests! Cooling down for 60s...")
                    time.sleep(60)
                    retry_count += 1
                    continue
                    
                if response.status_code == 403:
                    print(f"\n   ⚠️ 403 Forbidden! Changing User-Agent and retrying...")
                    kwargs['headers']['User-Agent'] = self._get_random_user_agent()
                    time.sleep(5)
                    retry_count += 1
                    continue
                
                if response.status_code >= 500:
                    print(f"\n   ⚠️ Server Error {response.status_code}. Retrying...")
                    time.sleep(2)
                    retry_count += 1
                    continue
                    
                return response
                
            except Exception as e:
                print(f"\n   ❌ Request Error: {e}")
                retry_count += 1
                time.sleep(2 * retry_count) # Exponential backoff
        
        print(f"\n   ❌ Failed after {max_retries} retries.")
        return None

    def get_car_detail_with_options(self, car_id: str):
        url = f"https://fem.encar.com/cars/detail/{car_id}"
        print(f"\n[차량 상세 + 옵션] {url}")
        
        resp = self._request('GET', url)
        if not resp or resp.status_code != 200: return None
        
        try:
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
        
        resp = self._request('GET', url)
        if not resp or resp.status_code != 200: return None
        
        try:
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
        url = f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={vehicle_id}"
        print(f"\n[성능기록부] {url}")
        
        headers = {
            "Referer": "https://www.encar.com/",
            "Cookie": "JSESSIONID=test" # 기본 쿠키 필요
        }
        
        resp = self._request('GET', url, headers=headers)
        if not resp or resp.status_code != 200: return None
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        result = {}
        
        try:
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
        except Exception as e:
            print(f"  ❌ 파싱 에러: {e}")
            return None

    def get_all_info(self, car_id: str):
        print("=" * 60)
        print(f"엔카 차량 정보 수집 v6 (Level: {self.level.upper()})")
        print(f"Target: {car_id}")
        print("=" * 60)
        
        # 1. 상세 정보에서 vehicleId 추출
        detail = self.get_car_detail_with_options(car_id)
        if not detail:
            print("❌ 상세 정보를 가져오지 못해 중단합니다.")
            return None
            
        vehicle_id = str(detail.get('carId'))
        
        # 2. 보험이력
        insurance = self.get_insurance_history(vehicle_id)
        
        # 3. 성능기록부
        inspection = self.get_inspection_record(vehicle_id)
        
        result = {
            'car_id': car_id,
            'vehicle_id': vehicle_id,
            'crawled_at': datetime.now().isoformat(),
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
    
    # 레벨 설정: low, medium, high
    # 테스트를 위해 'low'로 설정 (빠른 응답)
    # 실제 사용 시 'medium' 권장
    crawler = EncarCrawlerV6(anti_bot_level='low')
    
    result = crawler.get_all_info(car_id)
    
    output_file = f"encar_{car_id}_v6.json"
    if result:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2, default=str)
        print(f"\n📁 결과 저장: {output_file}")

if __name__ == "__main__":
    main()
