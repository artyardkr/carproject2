"""
엔카(Encar) 차량 정보 크롤러 v2
- HTML 구조 분석 기능 추가
- 옵션/성능기록부/보험이력 파싱 개선
- 타임아웃 증가

사용법: python encar_crawler_v2.py <car_id>
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import sys

class EncarCrawlerV2:
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
            "Connection": "keep-alive",
        }
        self.session.headers.update(self.headers)
        self.timeout = 30  # 타임아웃 증가

    def get_car_detail(self, car_id: str):
        """차량 상세 정보"""
        url = f"https://fem.encar.com/cars/detail/{car_id}"
        print(f"\n[차량 상세] {url}")
        
        try:
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # Next.js 데이터 확인
            next_data = soup.find('script', id='__NEXT_DATA__')
            if next_data:
                data = json.loads(next_data.string)
                props = data.get('props', {}).get('pageProps', {})
                print(f"  ✅ Next.js 데이터 발견")
                print(f"  📦 pageProps 키: {list(props.keys())}")
                return props
            
            # 일반 파싱
            title = soup.find('title')
            if title:
                print(f"  ✅ Title: {title.get_text(strip=True)}")
            
            return {'title': title.get_text(strip=True) if title else None}
            
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_option_info(self, car_id: str):
        """옵션 정보 가져오기"""
        url = f"https://fem.encar.com/cars/option/{car_id}"
        print(f"\n[옵션 정보] {url}")
        
        try:
            self.session.headers["Referer"] = f"https://fem.encar.com/cars/detail/{car_id}"
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 1. Next.js 데이터 확인
            next_data = soup.find('script', id='__NEXT_DATA__')
            if next_data:
                data = json.loads(next_data.string)
                props = data.get('props', {}).get('pageProps', {})
                print(f"  ✅ Next.js 데이터 발견")
                print(f"  📦 pageProps 키: {list(props.keys())}")
                return props
            
            # 2. HTML 구조 분석 (디버깅)
            print("\n  === HTML 구조 분석 ===")
            
            # 모든 class 속성 수집
            all_classes = set()
            for tag in soup.find_all(class_=True):
                for cls in tag.get('class', []):
                    all_classes.add(cls)
            
            # 옵션 관련 클래스 필터링
            option_classes = [c for c in all_classes if any(kw in c.lower() for kw in ['option', 'spec', 'item', 'list', 'info', 'detail'])]
            print(f"  🏷️ 관련 클래스: {option_classes[:20]}")
            
            # 다양한 선택자 시도
            result = {}
            selectors_to_try = [
                ('ul li', 'ul li'),
                ('div[class*=option]', 'div[class*="option"]'),
                ('div[class*=spec]', 'div[class*="spec"]'),
                ('span[class*=option]', 'span[class*="option"]'),
                ('.smlist li', '.smlist li'),
            ]
            
            for name, selector in selectors_to_try:
                items = soup.select(selector)
                if items and len(items) < 100:
                    texts = [item.get_text(strip=True) for item in items if item.get_text(strip=True)]
                    if texts:
                        result[name] = texts[:30]
                        print(f"  ✅ {name}: {len(texts)}개 항목")
            
            # script 태그에서 JSON 데이터 찾기
            for script in soup.find_all('script'):
                if script.string:
                    if '__INITIAL_STATE__' in script.string or 'window.' in script.string:
                        json_match = re.search(r'window\.__\w+__\s*=\s*(\{.+?\});', script.string, re.DOTALL)
                        if json_match:
                            try:
                                result['script_data'] = json.loads(json_match.group(1))
                                print(f"  ✅ Script JSON 데이터 발견")
                            except:
                                pass
            
            if result:
                return result
            
            # 마지막: raw HTML 일부 반환 (디버깅용)
            print("  ⚠️ 파싱 실패 - HTML 미리보기 저장됨")
            return {'raw_html_preview': resp.text[:3000], 'all_classes': list(all_classes)[:50]}
                
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_inspection_record(self, car_id: str):
        """성능기록부 가져오기"""
        url = f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={car_id}"
        print(f"\n[성능기록부] {url}")
        
        try:
            self.session.headers["Referer"] = "https://www.encar.com/"
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            result = {}
            
            # 제목 확인
            title = soup.find('title')
            if title:
                print(f"  📄 Title: {title.get_text(strip=True)}")
            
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
                    result[f'table_{i}'] = table_data
                    if i < 3:
                        print(f"  📋 Table {i}: {len(table_data)}행")
                        for row in table_data[:3]:
                            print(f"      {row}")
            
            # 주요 정보 정규식 추출
            text = soup.get_text()
            
            patterns = {
                '차량번호': r'(\d{2,3}[가-힣]\s*\d{4})',
                '주행거리': r'주행거리[:\s]*([0-9,]+)\s*(?:km|㎞|Km)',
                '배기량': r'(\d{1,4})\s*(?:cc|CC|㏄)',
            }
            
            for key, pattern in patterns.items():
                match = re.search(pattern, text)
                if match:
                    result[key] = match.group(1)
                    print(f"  ✅ {key}: {result[key]}")
            
            # 사고이력
            if '무사고' in text:
                result['사고이력'] = '무사고'
                print(f"  ✅ 사고이력: 무사고")
            
            return result
            
        except requests.exceptions.Timeout:
            print(f"  ❌ 타임아웃 - 다시 시도해주세요")
            return None
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_insurance_history(self, car_id: str):
        """보험이력 가져오기"""
        url = f"https://car.encar.com/history?carId={car_id}"
        print(f"\n[보험이력] {url}")
        
        try:
            self.session.headers["Referer"] = f"https://fem.encar.com/cars/detail/{car_id}"
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # Next.js 데이터 확인
            next_data = soup.find('script', id='__NEXT_DATA__')
            if next_data:
                data = json.loads(next_data.string)
                props = data.get('props', {}).get('pageProps', {})
                print(f"  ✅ Next.js 데이터 발견")
                print(f"  📦 pageProps 키: {list(props.keys())}")
                
                # 주요 데이터 출력
                if 'car' in props:
                    car = props['car']
                    print(f"  🚗 차량: {car.get('name', 'N/A')}")
                
                if 'history' in props:
                    history = props['history']
                    print(f"  📜 이력 데이터: {type(history)}")
                    if isinstance(history, dict):
                        print(f"      키: {list(history.keys())}")
                
                if 'accident' in props:
                    print(f"  💥 사고이력: {props['accident']}")
                
                if 'inspection' in props:
                    print(f"  🔍 점검이력: {type(props['inspection'])}")
                
                return props
            
            return {'error': 'No Next.js data found'}
            
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_all_info(self, car_id: str):
        """모든 정보 수집"""
        print("=" * 60)
        print(f"엔카 차량 정보 수집 v2: {car_id}")
        print("=" * 60)
        
        result = {
            'car_id': car_id,
            'detail': self.get_car_detail(car_id),
            'options': self.get_option_info(car_id),
            'inspection': self.get_inspection_record(car_id),
            'insurance': self.get_insurance_history(car_id),
        }
        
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
    
    crawler = EncarCrawlerV2()
    result = crawler.get_all_info(car_id)
    
    # JSON으로 저장
    output_file = f"encar_{car_id}_v2.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n📁 결과 저장: {output_file}")
    
    return result


if __name__ == "__main__":
    main()