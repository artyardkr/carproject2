"""
[V6 Enhanced]
1. Anti-Bot 기능 (V6 Advanced 기반)
   - User-Agent 로테이션, 랜덤 지연, 재시도
2. 데이터 상세도 (V5 기반)
   - 보험이력 상세 (타임라인 포함)
   - 옵션명 매핑
3. 파싱 정확도 (V6 기반)
   - 성능기록부 테이블 구조화
   - 선택된 항목(Selected) 정확한 추출
4. 개선 사항
   - 침수 이력 오탐지 해결 (테이블 기반 체크)
   - 데이터 검증 (주행거리 불일치 경고)

사용법: python encar_crawler_v6_enhanced.py <car_id>
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import sys
import time
import random
from datetime import datetime

class EncarCrawlerV6Enhanced:
    # User-Agent 목록
    USER_AGENTS = [
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"
    ]

    CONFIG = {
        'low': {'delay_min': 1.0, 'delay_max': 2.0, 'max_retries': 2, 'requests_per_minute': 60},
        'medium': {'delay_min': 2.0, 'delay_max': 5.0, 'max_retries': 3, 'requests_per_minute': 20},
        'high': {'delay_min': 5.0, 'delay_max': 10.0, 'max_retries': 5, 'requests_per_minute': 10}
    }

    def __init__(self, anti_bot_level='medium'):
        if anti_bot_level not in self.CONFIG:
            anti_bot_level = 'medium'
        self.level = anti_bot_level
        self.config = self.CONFIG[anti_bot_level]
        self.session = requests.Session()
        self.start_time = datetime.now()
        self.request_count = 0
        
        # V5에서 가져온 옵션 코드 매핑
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

        print(f"🛡️ EncarCrawlerV6 Enhanced Initialized (Level: {self.level.upper()})")

    def _get_random_user_agent(self):
        return random.choice(self.USER_AGENTS)

    def _random_sleep(self):
        sleep_time = random.uniform(self.config['delay_min'], self.config['delay_max'])
        print(f"   💤 Sleeping {sleep_time:.2f}s...", end='\r')
        time.sleep(sleep_time)
        print(" " * 20, end='\r')

    def _check_rate_limit(self):
        now = datetime.now()
        elapsed = (now - self.start_time).total_seconds()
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
        self._check_rate_limit()
        self._random_sleep()
        
        headers = kwargs.get('headers', {})
        if 'User-Agent' not in headers:
            headers['User-Agent'] = self._get_random_user_agent()
        kwargs['headers'] = headers
        
        retry_count = 0
        max_retries = self.config['max_retries']
        
        while retry_count <= max_retries:
            try:
                response = self.session.request(method, url, timeout=30, **kwargs)
                self.request_count += 1
                
                if response.status_code == 429:
                    print(f"\n   ⚠️ 429 Too Many Requests! Cooling down...")
                    time.sleep(60)
                    retry_count += 1
                    continue
                if response.status_code == 403:
                    print(f"\n   ⚠️ 403 Forbidden! Changing UA...")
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
                time.sleep(2 * retry_count)
        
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
                'carId': base.get('vehicleId'),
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
            
            # 옵션 매핑 추가 (V5 기능)
            options_data = base.get('options', {})
            option_codes = options_data.get('standard', [])
            result['optionCodes'] = option_codes
            result['options'] = [
                {'code': code, 'name': self.option_codes.get(code, f"옵션_{code}")}
                for code in option_codes
            ]
            
            print(f"  ✅ 차량정보: {result['manufacturer']} {result['model']} {result['grade']}")
            print(f"  📦 옵션: {len(option_codes)}개")
            return result
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_insurance_history(self, car_id: str):
        # V5의 상세 로직 사용 (타임라인 포함)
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
                'total': ui_data.get('total'),
                'summary': ui_data.get('summary'),
                'timeline': ui_data.get('timeline', []), # 타임라인 추가
                'insurance': ui_data.get('item', {}).get('insurance', []), # 상세 내역 추가
            }
            print(f"  ✅ 보험이력: {result['summary']}")
            print(f"  📊 타임라인: {len(result['timeline'])}건")
            return result
        except Exception as e:
            print(f"  ❌ 에러: {e}")
            return None

    def get_inspection_record(self, vehicle_id: str):
        # V6의 파싱 로직 사용 (정확도 높음) + 침수 로직 개선
        url = f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={vehicle_id}"
        print(f"\n[성능기록부] {url}")
        
        headers = {
            "Referer": "https://www.encar.com/",
            "Cookie": "JSESSIONID=test"
        }
        
        resp = self._request('GET', url, headers=headers)
        if not resp or resp.status_code != 200: return None
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        result = {}
        
        try:
            # 1. 점검자/고지자/날짜
            boxst = soup.find('div', class_='boxst')
            if boxst:
                signs = boxst.find_all('p', class_='sign')
                for sign in signs:
                    label = sign.find('em', class_='txt_left')
                    value = sign.find('span')
                    if label and value:
                        key = label.get_text(strip=True)
                        val = value.get_text(strip=True)
                        if "점검자" in key: result['inspector'] = val
                        elif "고지자" in key: result['notifier'] = val
                
                date_p = boxst.find('p', class_='date')
                if date_p: result['inspectionDate'] = date_p.get_text(strip=True)
            
            print(f"  ✅ 점검일: {result.get('inspectionDate', 'N/A')}")
            
            # 2. 테이블 파싱
            tables = soup.find_all('table')
            result['tables'] = []
            
            flood_detected = False # 침수 감지 플래그
            
            for i, table in enumerate(tables):
                table_data = []
                rows = table.find_all('tr')
                for row in rows:
                    row_info = {}
                    th = row.find('th')
                    if th: row_info['label'] = th.get_text(strip=True)
                    
                    tds = row.find_all('td')
                    values = []
                    for td in tds:
                        on_spans = td.find_all('span', class_='on')
                        if on_spans:
                            selected = [s.get_text(strip=True) for s in on_spans]
                            val_str = f"Selected: {', '.join(selected)}"
                            values.append(val_str)
                            
                            # 침수 감지 로직 개선: "특별이력" 라벨이 있고, 값이 "침수"를 포함할 때만
                            if row_info.get('label') == '특별이력' and '침수' in val_str and '없음' not in val_str:
                                flood_detected = True
                                print(f"  ⚠️ 침수 이력 발견! ({val_str})")
                        else:
                            text = td.get_text(strip=True)
                            if text: values.append(text)
                    
                    if values:
                        row_info['value'] = values
                        table_data.append(row_info)
                        
                        # 주행거리 추출 (검증용)
                        if '주행거리' in row_info.get('label', '') and '계기상태' not in row_info.get('label', ''):
                            for v in values:
                                if 'km' in v:
                                    result['inspectionMileage'] = v
                
                if table_data: result['tables'].append(table_data)
            
            # 침수 결과 저장
            result['flood'] = flood_detected
            if not flood_detected:
                print("  ✅ 침수 이력 없음 (검증됨)")

            # 3. 주요 상태 요약
            states = soup.find_all('span', class_='txt_state on')
            result['summaryStates'] = [s.get_text(strip=True) for s in states]
            
            # 4. 수리 내역 (기존 텍스트 파싱)
            repair_area = soup.find('div', class_='detail_inspection_view')
            if repair_area:
                repairs = []
                for li in repair_area.find_all('li'):
                    part = li.find('strong', class_='tit_part')
                    status = li.find('span')
                    if part and status:
                        repairs.append(f"{part.get_text(strip=True)}: {status.get_text(strip=True)}")
                result['repairs'] = repairs

            # 5. [New] 시각적 성능점검 데이터 (스크립트 파싱)
            # performanceCheck.init({ data: { ... } }) 추출
            scripts = soup.find_all('script')
            visual_data = {}
            
            # 매핑 데이터 (JS dataGroup 기반)
            PART_MAPPING = {
                "hood": {"name": "후드", "rank": "1"},
                "frontFenderLeft": {"name": "프론트 휀더(좌)", "rank": "1"},
                "frontFenderRight": {"name": "프론트 휀더(우)", "rank": "1"},
                "frontDoorLeft": {"name": "프론트 도어(좌)", "rank": "1"},
                "frontDoorRight": {"name": "프론트 도어(우)", "rank": "1"},
                "rearDoorLeft": {"name": "리어 도어(좌)", "rank": "1"},
                "rearDoorRight": {"name": "리어 도어(우)", "rank": "1"},
                "trunkLead": {"name": "트렁크 리드", "rank": "1"},
                "radiatorSupport": {"name": "라디에이터 서포트(볼트체결부품)", "rank": "1"},
                "roofPanel": {"name": "루프 패널", "rank": "2"},
                "quarterPanelLeft": {"name": "쿼터 패널(리어펜더)(좌)", "rank": "2"},
                "quarterPanelRight": {"name": "쿼터 패널(리어펜더)(우)", "rank": "2"},
                "sideSillPanelLeft": {"name": "사이드실 패널(좌)", "rank": "2"},
                "sideSillPanelRight": {"name": "사이드실 패널(우)", "rank": "2"},
                "frontPanel": {"name": "프론트 패널", "rank": "A"},
                "crossMember": {"name": "크로스 멤버", "rank": "A"},
                "insidePanelLeft": {"name": "인사이드 패널(좌)", "rank": "A"},
                "insidePanelRight": {"name": "인사이드 패널(우)", "rank": "A"},
                "rearPanel": {"name": "리어 패널", "rank": "A"},
                "trunkFloor": {"name": "트렁크 플로어", "rank": "A"},
                "frontSideMemberLeft": {"name": "프론트 사이드 멤버(좌)", "rank": "B"},
                "frontSideMemberRight": {"name": "프론트 사이드 멤버(우)", "rank": "B"},
                "rearSideMemberLeft": {"name": "리어 사이드 멤버(좌)", "rank": "B"},
                "rearSideMemberRight": {"name": "리어 사이드 멤버(우)", "rank": "B"},
                "frontWheelHouseLeft": {"name": "프론트 휠하우스(좌)", "rank": "B"},
                "frontWheelHouseRight": {"name": "프론트 휠하우스(우)", "rank": "B"},
                "rearWheelHouseLeft": {"name": "리어 휠하우스(좌)", "rank": "B"},
                "rearWheelHouseRight": {"name": "리어 휠하우스(우)", "rank": "B"},
                "pillarPanelFrontLeft": {"name": "필러 패널 A(좌)", "rank": "B"},
                "pillarPanelMiddleLeft": {"name": "필러 패널 B(좌)", "rank": "B"},
                "pillarPanelRearLeft": {"name": "필러 패널 C(좌)", "rank": "B"},
                "pillarPanelFrontRight": {"name": "필러 패널 A(우)", "rank": "B"},
                "pillarPanelMiddleRight": {"name": "필러 패널 B(우)", "rank": "B"},
                "pillarPanelRearRight": {"name": "필러 패널 C(우)", "rank": "B"},
                "packageTray": {"name": "패키지 트레이", "rank": "C"},
                "dashPanel": {"name": "대쉬 패널", "rank": "C"},
                "floorPanel": {"name": "플로어 패널", "rank": "C"},
            }
            
            STATUS_MAPPING = {
                "CHANGE": "교환(X)",
                "METAL": "판금/용접(W)",
                "CORROSION": "부식(C)",
                "SCRATCH": "흠집(A)",
                "HILLS": "요철(U)",
                "DAMAGE": "손상(T)"
            }

            for script in scripts:
                if script.string and "performanceCheck.init" in script.string:
                    try:
                        # JSON 데이터 추출
                        match = re.search(r'performanceCheck\.init\(\s*\{\s*data\s*:\s*(\{.*?\})\s*\}\s*\);', script.string, re.DOTALL)
                        if match:
                            raw_json = match.group(1)
                            # JS 객체 키에 따옴표가 없을 수 있으므로 처리 필요할 수 있음.
                            # 하지만 여기서는 간단히 json.loads 시도해보고 안되면 정규식으로 처리
                            # Encar 데이터는 보통 따옴표가 잘 되어 있음.
                            try:
                                data = json.loads(raw_json)
                            except:
                                # 키에 따옴표가 없는 경우 등 단순 파싱 실패 시, 간단한 정규식으로 값 추출 시도
                                # 예: "hood":["CHANGE"]
                                data = {}
                                for key, info in PART_MAPPING.items():
                                    # "key":[ "VALUE" ] 패턴 찾기
                                    val_match = re.search(f'"{key}"\s*:\s*\["(.*?)"\]', raw_json)
                                    if val_match:
                                        data[key] = [val_match.group(1)]
                            
                            # 데이터 구조화
                            exterior = {} # 외판 (Rank 1, 2)
                            skeleton = {} # 주요골격 (Rank A, B, C)
                            
                            for key, status_list in data.items():
                                if not status_list: continue
                                if key not in PART_MAPPING: continue
                                
                                info = PART_MAPPING[key]
                                status_korean = [STATUS_MAPPING.get(s, s) for s in status_list]
                                status_str = ", ".join(status_korean)
                                
                                item = {
                                    "name": info['name'],
                                    "status": status_str
                                }
                                
                                rank = info['rank']
                                if rank in ['1', '2']:
                                    if rank not in exterior: exterior[rank] = []
                                    exterior[rank].append(item)
                                elif rank in ['A', 'B', 'C']:
                                    if rank not in skeleton: skeleton[rank] = []
                                    skeleton[rank].append(item)
                            
                            result['visual_inspection'] = {
                                "exterior": exterior,
                                "skeleton": skeleton
                            }
                            
                            # 디버그 출력
                            if exterior or skeleton:
                                print(f"  🚗 시각적 손상 발견:")
                                for r, items in exterior.items():
                                    for item in items: print(f"    [외판 {r}랭크] {item['name']}: {item['status']}")
                                for r, items in skeleton.items():
                                    for item in items: print(f"    [골격 {r}랭크] {item['name']}: {item['status']}")
                                    
                    except Exception as e:
                        print(f"  ⚠️ 시각적 데이터 파싱 실패: {e}")
                    break

            return result
        except Exception as e:
            print(f"  ❌ 파싱 에러: {e}")
            return None

    def get_all_info(self, car_id: str):
        print("=" * 60)
        print(f"엔카 차량 정보 수집 Enhanced (Level: {self.level.upper()})")
        print(f"Target: {car_id}")
        print("=" * 60)
        
        detail = self.get_car_detail_with_options(car_id)
        if not detail: return None
            
        vehicle_id = str(detail.get('carId'))
        insurance = self.get_insurance_history(vehicle_id)
        inspection = self.get_inspection_record(vehicle_id)
        
        # 데이터 검증
        if detail and inspection:
            mileage_detail = str(detail.get('mileage', ''))
            mileage_insp = inspection.get('inspectionMileage', '').replace(',', '').replace('km', '').strip()
            
            try:
                m1 = int(mileage_detail)
                m2 = int(mileage_insp)
                diff = abs(m1 - m2)
                if diff > 1000:
                    print(f"\n⚠️ 주행거리 불일치 경고: 상세({m1}) vs 성능({m2}) - 차이: {diff}km")
                else:
                    print(f"\n✅ 주행거리 일치 확인 (차이: {diff}km)")
            except:
                pass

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
        car_id = "40856144" # 테스트용 차량
    else:
        car_id = sys.argv[1]
    
    crawler = EncarCrawlerV6Enhanced(anti_bot_level='low')
    result = crawler.get_all_info(car_id)
    
    output_file = f"encar_{car_id}_v6_enhanced.json"
    if result:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2, default=str)
        print(f"\n📁 결과 저장: {output_file}")

if __name__ == "__main__":
    main()
