"""
엔카(Encar) 차량 정보 크롤러 v3 - 최종 버전
- __PRELOADED_STATE__에서 데이터 추출
- 옵션, 차량정보, 보험이력 모두 수집

사용법: python encar_crawler_v3.py <car_id>
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import sys

class EncarCrawlerV3:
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
        
        # 엔카 옵션 코드 매핑 (일반적인 옵션들)
        self.option_codes = {
            "001": "에어백(운전석)",
            "004": "에어백(조수석)", 
            "005": "에어백(사이드)",
            "006": "ABS",
            "007": "자동변속기",
            "008": "파워스티어링",
            "014": "선루프",
            "015": "가죽시트",
            "017": "열선시트(앞)",
            "019": "통풍시트(앞)",
            "020": "전동시트(운전석)",
            "021": "전동시트(조수석)",
            "022": "네비게이션",
            "023": "후방카메라",
            "024": "후방감지센서",
            "026": "크루즈컨트롤",
            "027": "스마트키",
            "030": "HID헤드램프",
            "031": "LED헤드램프",
            "032": "자동에어컨",
            "033": "전자식주차브레이크",
            "034": "열선핸들",
            "035": "ECM룸미러",
            "051": "차선이탈경보",
            "055": "전방충돌경고",
            "056": "자동긴급제동",
            "057": "어라운드뷰",
            "058": "헤드업디스플레이",
            "059": "스마트크루즈컨트롤",
            "063": "통합주행모드",
            "072": "무선충전",
            "074": "애플카플레이",
            "075": "안드로이드오토",
            "077": "빌트인캠",
            "079": "전동트렁크",
            "081": "원격시동",
            "082": "버튼시동",
            "084": "열선시트(뒤)",
            "085": "통풍시트(뒤)",
            "086": "2열파워시트",
            "087": "전동접이식미러",
            "088": "메모리시트",
            "094": "디지털계기판",
            "096": "패들시프트",
            "097": "전동식파킹브레이크",
        }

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
            partnership = base.get('partnership', {})
            
            result = {
                'carId': base.get('vehicleId'),
                'dummyCarId': car_id,
                'manufacturer': category.get('manufacturerName'),
                'model': category.get('modelName'),
                'modelGroup': category.get('modelGroupName'),
                'grade': category.get('gradeName'),
                'gradeDetail': category.get('gradeDetailName'),
                'yearMonth': category.get('yearMonth'),
                'formYear': category.get('formYear'),
                'originPrice': category.get('originPrice'),  # 신차가 (만원)
                'price': advertisement.get('price'),  # 판매가 (만원)
                'mileage': spec.get('mileage'),
                'fuel': spec.get('fuelName'),
                'color': spec.get('colorName'),
                'transmission': spec.get('transmissionName'),
                'displacement': spec.get('displacement'),
                'seatCount': spec.get('seatCount'),
                'bodyType': spec.get('bodyName'),
            }
            
            # 딜러 정보
            dealer = partnership.get('dealer', {})
            result['dealer'] = {
                'name': dealer.get('name'),
                'firm': dealer.get('firm', {}).get('name'),
                'contact': base.get('contact', {}).get('no'),
                'address': base.get('contact', {}).get('address'),
            }
            
            # 옵션 정보 추출
            options_data = base.get('options', {})
            option_codes = options_data.get('standard', [])
            
            result['optionCodes'] = option_codes
            result['options'] = []
            
            for code in option_codes:
                name = self.option_codes.get(code, f"옵션코드_{code}")
                result['options'].append({'code': code, 'name': name})
            
            print(f"  ✅ 차량정보 추출 완료")
            print(f"  📦 옵션 {len(option_codes)}개 발견")
            
            # 주요 정보 출력
            print(f"\n  === 차량 정보 ===")
            print(f"  차량: {result['manufacturer']} {result['model']} {result['grade']} {result['gradeDetail']}")
            print(f"  연식: {result['formYear']}년 ({result['yearMonth']})")
            print(f"  가격: {result['price']}만원 (신차가: {result['originPrice']}만원)")
            print(f"  주행거리: {result['mileage']:,}km")
            print(f"  연료: {result['fuel']} / 변속기: {result['transmission']}")
            
            print(f"\n  === 옵션 목록 ({len(result['options'])}개) ===")
            for i, opt in enumerate(result['options'][:20], 1):
                print(f"  {i:2}. {opt['name']} ({opt['code']})")
            if len(result['options']) > 20:
                print(f"  ... 외 {len(result['options'])-20}개")
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"  ❌ JSON 파싱 에러: {e}")
            return None
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_insurance_history(self, car_id: str):
        """보험이력 (from Next.js pageProps)"""
        url = f"https://car.encar.com/history?carId={car_id}"
        print(f"\n[보험이력] {url}")
        
        try:
            self.session.headers["Referer"] = f"https://fem.encar.com/cars/detail/{car_id}"
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            next_data = soup.find('script', id='__NEXT_DATA__')
            
            if not next_data:
                print("  ❌ __NEXT_DATA__ 찾지 못함")
                return None
            
            data = json.loads(next_data.string)
            props = data.get('props', {}).get('pageProps', {})
            
            print("  ✅ Next.js 데이터 파싱 성공")
            
            ui_data = props.get('uiData', {})
            intro = ui_data.get('intro', {})
            
            result = {
                'carNum': intro.get('carNum'),
                'manufacturer': intro.get('manufacturer'),
                'model': intro.get('carModel'),
                'grade': intro.get('carGrade'),
                'yearMonth': intro.get('carYearMonth'),
                'mileage': intro.get('mileage'),
                'total': ui_data.get('total'),
                'summary': ui_data.get('summary'),
                'timeline': ui_data.get('timeline', []),
                'insurance': ui_data.get('item', {}).get('insurance', []),
                'drive': ui_data.get('item', {}).get('drive', {}),
            }
            
            # 요약 출력
            print(f"\n  === 보험이력 요약 ===")
            print(f"  차량번호: {result['carNum']}")
            print(f"  이력: {result['total']}")
            print(f"  상태: {result['summary']}")
            
            # 보험 처리 내역
            if result['insurance']:
                print(f"\n  === 보험 처리 내역 ({len(result['insurance'])}건) ===")
                for ins in result['insurance']:
                    date = ins.get('date', '')
                    for content in ins.get('contents', []):
                        name = content.get('name', '')
                        ins_info = content.get('insurance', {})
                        total = f"{ins_info.get('partPrice', '0')} + {ins_info.get('laborPrice', '0')} + {ins_info.get('paintingPrice', '0')}"
                        print(f"  - {date}: {name} ({total})")
            
            return result
            
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_inspection_record(self, car_id: str):
        """성능기록부"""
        url = f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={car_id}"
        print(f"\n[성능기록부] {url}")
        
        try:
            self.session.headers["Referer"] = "https://www.encar.com/"
            resp = self.session.get(url, timeout=self.timeout)
            print(f"  Status: {resp.status_code}")
            
            if resp.status_code != 200:
                print(f"  ⚠️ 서버 응답 에러 (502/503일 경우 나중에 재시도)")
                return None
            
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 테이블 데이터 추출
            tables = soup.find_all('table')
            print(f"  📊 테이블 {len(tables)}개 발견")
            
            result = {'tables': []}
            
            for i, table in enumerate(tables):
                rows = table.find_all('tr')
                table_data = []
                for row in rows:
                    cells = row.find_all(['th', 'td'])
                    row_data = [cell.get_text(strip=True) for cell in cells]
                    if any(row_data):
                        table_data.append(row_data)
                if table_data:
                    result['tables'].append(table_data)
            
            # 주요 정보 추출
            text = soup.get_text()
            
            patterns = {
                '차량번호': r'(\d{2,3}[가-힣]\s*\d{4})',
                '주행거리': r'(\d{1,3}(?:,\d{3})*)\s*(?:km|㎞)',
            }
            
            for key, pattern in patterns.items():
                match = re.search(pattern, text)
                if match:
                    result[key] = match.group(1)
                    print(f"  ✅ {key}: {result[key]}")
            
            if '무사고' in text:
                result['사고이력'] = '무사고'
                print(f"  ✅ 사고이력: 무사고")
            
            return result
            
        except requests.exceptions.Timeout:
            print(f"  ❌ 타임아웃")
            return None
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_all_info(self, car_id: str):
        """모든 정보 수집"""
        print("=" * 60)
        print(f"엔카 차량 정보 수집 v3: {car_id}")
        print("=" * 60)
        
        result = {
            'car_id': car_id,
            'detail': self.get_car_detail_with_options(car_id),
            'insurance': self.get_insurance_history(car_id),
            'inspection': self.get_inspection_record(car_id),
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
    
    crawler = EncarCrawlerV3()
    result = crawler.get_all_info(car_id)
    
    # JSON으로 저장
    output_file = f"encar_{car_id}_v3.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2, default=str)
    print(f"\n📁 결과 저장: {output_file}")
    
    return result


if __name__ == "__main__":
    main()