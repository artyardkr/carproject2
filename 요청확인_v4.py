"""
엔카(Encar) 차량 정보 크롤러 v4
- requests: 차량상세, 옵션, 보험이력
- Selenium: 성능기록부 (봇 차단 우회)

사용법: python encar_crawler_v4.py <car_id>

필요 패키지:
  pip install requests beautifulsoup4 selenium webdriver-manager
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import sys
import time

# Selenium 관련 (성능기록부용)
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("⚠️ Selenium 미설치 - 성능기록부 수집 불가")
    print("   설치: pip install selenium webdriver-manager")


class EncarCrawlerV4:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive",
        }
        self.session.headers.update(self.headers)
        self.timeout = 30
        self.driver = None
        
        # 옵션 코드 매핑
        self.option_codes = {
            "001": "에어백(운전석)", "004": "에어백(조수석)", "005": "에어백(사이드)",
            "006": "ABS", "007": "자동변속기", "008": "파워스티어링",
            "014": "선루프", "015": "가죽시트", "017": "열선시트(앞)",
            "019": "통풍시트(앞)", "020": "전동시트(운전석)", "021": "전동시트(조수석)",
            "022": "네비게이션", "023": "후방카메라", "024": "후방감지센서",
            "026": "크루즈컨트롤", "027": "스마트키", "030": "HID헤드램프",
            "031": "LED헤드램프", "032": "자동에어컨", "033": "전자식주차브레이크",
            "034": "열선핸들", "035": "ECM룸미러", "051": "차선이탈경보",
            "055": "전방충돌경고", "056": "자동긴급제동", "057": "어라운드뷰",
            "058": "헤드업디스플레이", "059": "스마트크루즈컨트롤", "063": "통합주행모드",
            "072": "무선충전", "074": "애플카플레이", "075": "안드로이드오토",
            "077": "빌트인캠", "079": "전동트렁크", "081": "원격시동",
            "082": "버튼시동", "084": "열선시트(뒤)", "085": "통풍시트(뒤)",
            "086": "2열파워시트", "087": "전동접이식미러", "088": "메모리시트",
            "094": "디지털계기판", "096": "패들시프트", "097": "전동식파킹브레이크",
        }

    def _init_selenium(self):
        """Selenium WebDriver 초기화 (헤드리스, 최적화)"""
        if not SELENIUM_AVAILABLE:
            return None
        
        if self.driver:
            return self.driver
        
        print("  🌐 Selenium 브라우저 초기화 중...")
        
        options = Options()
        options.add_argument("--headless")  # 헤드리스 모드
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument(f"user-agent={self.headers['User-Agent']}")
        
        # 이미지, CSS 로딩 차단 (속도 향상)
        prefs = {
            "profile.managed_default_content_settings.images": 2,
            "profile.managed_default_content_settings.stylesheets": 2,
        }
        options.add_experimental_option("prefs", prefs)
        
        # 자동화 탐지 우회
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # 자동화 탐지 우회 스크립트
            self.driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3]});
                """
            })
            
            print("  ✅ Selenium 초기화 완료")
            return self.driver
        except Exception as e:
            print(f"  ❌ Selenium 초기화 실패: {e}")
            return None

    def _close_selenium(self):
        """Selenium WebDriver 종료"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def get_car_detail_with_options(self, car_id: str):
        """차량 상세 + 옵션 정보 (from __PRELOADED_STATE__)"""
        url = f"https://fem.encar.com/cars/detail/{car_id}"
        print(f"\n[차량 상세 + 옵션] {url}")
        
        try:
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            # __PRELOADED_STATE__ 추출
            match = re.search(r'__PRELOADED_STATE__\s*=\s*(\{.*?\});?\s*</script>', resp.text, re.DOTALL)
            if not match:
                print("  ❌ __PRELOADED_STATE__ 찾지 못함")
                return None
            
            data = json.loads(match.group(1))
            print("  ✅ __PRELOADED_STATE__ 파싱 성공")
            
            cars = data.get('cars', {})
            base = cars.get('base', {})
            
            if not base:
                print("  ❌ base 데이터 없음")
                return None
            
            # 차량 기본 정보 추출
            category = base.get('category', {})
            spec = base.get('spec', {})
            advertisement = base.get('advertisement', {})
            
            result = {
                'carId': base.get('vehicleId'),
                'dummyCarId': car_id,
                'manufacturer': category.get('manufacturerName'),
                'model': category.get('modelName'),
                'grade': category.get('gradeName'),
                'gradeDetail': category.get('gradeDetailName'),
                'yearMonth': category.get('yearMonth'),
                'formYear': category.get('formYear'),
                'originPrice': category.get('originPrice'),
                'price': advertisement.get('price'),
                'mileage': spec.get('mileage'),
                'fuel': spec.get('fuelName'),
                'color': spec.get('colorName'),
                'transmission': spec.get('transmissionName'),
            }
            
            # 옵션 정보
            options_data = base.get('options', {})
            option_codes = options_data.get('standard', [])
            result['optionCodes'] = option_codes
            result['options'] = [
                {'code': code, 'name': self.option_codes.get(code, f"옵션_{code}")}
                for code in option_codes
            ]
            
            print(f"  ✅ 차량정보 추출 완료")
            print(f"  🚗 {result['manufacturer']} {result['model']} {result['grade']}")
            print(f"  💰 {result['price']}만원 / {result['mileage']:,}km")
            print(f"  📦 옵션 {len(option_codes)}개")
            
            return result
            
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_insurance_history(self, car_id: str):
        """보험이력 (from Next.js)"""
        url = f"https://car.encar.com/history?carId={car_id}"
        print(f"\n[보험이력] {url}")
        
        try:
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            next_data = soup.find('script', id='__NEXT_DATA__')
            
            if not next_data:
                return None
            
            data = json.loads(next_data.string)
            props = data.get('props', {}).get('pageProps', {})
            ui_data = props.get('uiData', {})
            intro = ui_data.get('intro', {})
            
            result = {
                'carNum': intro.get('carNum'),
                'total': ui_data.get('total'),
                'summary': ui_data.get('summary'),
                'timeline': ui_data.get('timeline', []),
                'insurance': ui_data.get('item', {}).get('insurance', []),
            }
            
            print(f"  ✅ 보험이력 추출 완료")
            print(f"  🚗 차량번호: {result['carNum']}")
            print(f"  📋 {result['total']} - {result['summary']}")
            
            return result
            
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_inspection_record(self, car_id: str):
        """성능기록부 (Selenium 사용 - 봇 차단 우회)"""
        url = f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={car_id}"
        print(f"\n[성능기록부 - Selenium] {url}")
        
        if not SELENIUM_AVAILABLE:
            print("  ⚠️ Selenium 미설치로 스킵")
            return None
        
        driver = self._init_selenium()
        if not driver:
            return None
        
        try:
            print("  🔄 페이지 로딩 중...")
            driver.get(url)
            
            # 페이지 로딩 대기 (테이블이 나타날 때까지)
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "table"))
            )
            time.sleep(1)  # 추가 대기
            
            html = driver.page_source
            soup = BeautifulSoup(html, 'html.parser')
            
            print(f"  ✅ 페이지 로딩 완료 ({len(html):,} bytes)")
            
            result = {'tables': []}
            
            # 테이블 데이터 추출
            tables = soup.find_all('table')
            print(f"  📊 테이블 {len(tables)}개 발견")
            
            for i, table in enumerate(tables):
                rows = table.find_all('tr')
                table_data = []
                for row in rows:
                    cells = row.find_all(['th', 'td'])
                    row_data = [cell.get_text(strip=True) for cell in cells]
                    if any(row_data):
                        table_data.append(row_data)
                if table_data:
                    result['tables'].append({
                        'index': i,
                        'rows': len(table_data),
                        'data': table_data
                    })
            
            # 주요 정보 추출
            text = soup.get_text()
            
            # 차량번호
            car_num_match = re.search(r'(\d{2,3}[가-힣]\s*\d{4})', text)
            if car_num_match:
                result['carNum'] = car_num_match.group(1)
                print(f"  ✅ 차량번호: {result['carNum']}")
            
            # 주행거리
            mileage_match = re.search(r'주행거리[:\s]*([0-9,]+)\s*(?:km|㎞)', text)
            if mileage_match:
                result['mileage'] = mileage_match.group(1)
                print(f"  ✅ 주행거리: {result['mileage']}km")
            
            # 사고이력
            if '무사고' in text:
                result['accident'] = '무사고'
                print(f"  ✅ 사고이력: 무사고")
            elif '사고' in text:
                result['accident'] = '사고이력있음'
            
            # 특별이력 (침수, 전손 등)
            for keyword in ['침수', '전손', '도난', '불량']:
                if keyword in text:
                    result[f'special_{keyword}'] = True
                    print(f"  ⚠️ {keyword} 이력 발견")
            
            return result
            
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_all_info(self, car_id: str):
        """모든 정보 수집"""
        print("=" * 60)
        print(f"엔카 차량 정보 수집 v4: {car_id}")
        print("=" * 60)
        
        result = {
            'car_id': car_id,
            'detail': self.get_car_detail_with_options(car_id),
            'insurance': self.get_insurance_history(car_id),
            'inspection': self.get_inspection_record(car_id),
        }
        
        # Selenium 정리
        self._close_selenium()
        
        print("\n" + "=" * 60)
        print("수집 완료!")
        print("=" * 60)
        
        return result


def main():
    if len(sys.argv) < 2:
        car_id = "40566987"
        print(f"사용법: python {sys.argv[0]} <car_id>")
        print(f"기본값 사용: {car_id}")
    else:
        car_id = sys.argv[1]
    
    crawler = EncarCrawlerV4()
    result = crawler.get_all_info(car_id)
    
    # JSON 저장
    output_file = f"encar_{car_id}_v4.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n📁 결과 저장: {output_file}")
    
    return result


if __name__ == "__main__":
    main()