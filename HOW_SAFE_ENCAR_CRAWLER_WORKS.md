# SafeEncarCrawler 크롤링 방식 완벽 가이드

## 목차
1. [개요](#개요)
2. [크롤러 초기화](#크롤러-초기화)
3. [4단계 크롤링 프로세스](#4단계-크롤링-프로세스)
4. [안티-캡챠 전략](#안티-캡챠-전략)
5. [데이터 저장 방식](#데이터-저장-방식)
6. [주요 기술적 특징](#주요-기술적-특징)

---

## 개요

**SafeEncarCrawler**는 엔카(encar.com) 중고차 플랫폼에서 차량 정보를 자동으로 수집하는 크롤러입니다.

### 핵심 특징
- **Playwright 기반**: 실제 브라우저를 제어하여 JavaScript 렌더링 페이지도 크롤링 가능
- **비동기 처리**: `async/await`를 사용한 효율적인 데이터 수집
- **안티-캡챠**: 리캡챠 감지 및 우회 기능
- **로그인 지원**: 쿠키 저장/복원을 통한 자동 로그인
- **다중 저장 방식**: JSON 파일, PostgreSQL DB, 또는 둘 다 저장 가능

### 크롤링 대상 데이터
1. **기본 정보**: 가격, 연식, 주행거리, 차량번호, 연료, 변속기 등
2. **옵션 정보**: 44개 카테고리의 설치된 옵션 (외장/내장, 안전, 편의, 시트 등)
3. **성능기록부**: 사고 이력, 정비 기록, 손상 부위, 교환 부품 등
4. **차량 이력**: 소유자 변경 이력, 보험 이력, 렌터카 이력 등

---

## 크롤러 초기화

### 1. 인스턴스 생성

```python
# 저장 모드 선택
crawler = SafeEncarCrawler(save_mode='both')  # 'json', 'db', 'both'
```

**저장 모드 옵션**:
- `'json'`: JSON 파일로만 저장
- `'db'`: PostgreSQL 데이터베이스에만 저장
- `'both'`: JSON + DB 둘 다 저장 (기본값, 권장)

### 2. 브라우저 초기화 (`init_browser`)

```python
async def init_browser(self):
    # 1. Playwright 엔진 시작
    self.playwright = await async_playwright().start()

    # 2. Chromium 브라우저 실행
    self.browser = await self.playwright.chromium.launch(headless=True)

    # 3. 브라우저 컨텍스트 생성 (쿠키, 세션 관리)
    self.context = await self.browser.new_context(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        viewport={'width': 1920, 'height': 1080},
        locale='ko-KR'
    )

    # 4. 새 페이지 생성
    self.page = await self.context.new_page()
```

**브라우저 설정 요소**:
- **User-Agent**: 실제 크롬 브라우저로 위장하여 차단 방지
- **Viewport**: 1920x1080 풀HD 해상도로 설정 (반응형 요소 대비)
- **Locale**: 한국어 설정 (날짜, 숫자 포맷)
- **Headless**: 화면에 보이지 않게 실행 (서버 환경 최적화)

---

## 4단계 크롤링 프로세스

SafeEncarCrawler는 총 **4단계**로 차량 정보를 수집합니다.

### 1단계: 기본 정보 크롤링 (`crawl_car_info`)

**접속 URL**: `https://fem.encar.com/cars/detail/{car_id}`

```python
# 1. URL에서 car_id 추출
car_id = self.extract_car_id(url)  # 정규식: r'carid=(\d+)' or r'/detail/(\d+)'

# 2. 메인 페이지 로딩
await self.page.goto(url, wait_until='domcontentloaded', timeout=30000)
await asyncio.sleep(5)  # 페이지 렌더링 대기

# 3. 리캡챠 감지
page_content = await self.page.content()
if 'captcha' in page_content.lower():
    print("리캡챠 감지됨 - 재시도")
    await asyncio.sleep(10)  # 10초 추가 대기
    await self.page.reload()

# 4. Body 텍스트 추출 및 파싱
body_text = await self.page.locator('body').text_content()
result = self.extract_all_info(body_text)
```

**추출 정보** (`extract_all_info`):
- **차량번호**: 정규식 `r'(\d{3}거\d{4})'` (예: 123거4567)
- **연식**: `r'(\d{2}/\d{2}식)'` (예: 16/02식)
- **주행거리**: `r'주행거리\s*([\d,]+\s*km)'` (예: 89,234 km)
- **배기량**: `r'(\d{1,2},?\d{3}\s*cc)'` (예: 1,998 cc)
- **연료**: 키워드 매칭 (디젤, 가솔린, 전기, LPG, 하이브리드)
- **변속기**: 키워드 매칭 (오토, 수동, CVT, DCT)
- **색상**: 키워드 매칭 (검정색, 흰색, 은색 등)
- **지역**: 키워드 매칭 (경기, 서울, 부산 등)

**데이터 구조**:
```json
{
  "car_id": "39310718",
  "crawl_time": "2025-01-29T10:30:00",
  "url": "https://fem.encar.com/cars/detail/39310718",
  "vehicle_details": {
    "car_number": "123거4567",
    "year": "16/02식",
    "mileage": "89,234 km",
    "displacement": "1,998 cc",
    "fuel": "디젤",
    "transmission": "오토",
    "color": "검정색",
    "region": "경기"
  }
}
```

---

### 2단계: 옵션 정보 크롤링 (`crawl_options_page`)

**접속 URL**: `https://fem.encar.com/cars/option/{car_id}`

```python
# 1. 옵션 페이지 이동
options_url = f"https://fem.encar.com/cars/option/{car_id}"
await self.page.goto(options_url, wait_until='domcontentloaded', timeout=30000)
await asyncio.sleep(3)

# 2. CSS 클래스 기반 옵션 추출
installed_options = await self.page.locator('li.PeerIntoCarOptions_on__a8ZQy').all()
```

**옵션 추출 전략** (`extract_accurate_options`):

#### 핵심 CSS 선택자
- **설치된 옵션**: `.PeerIntoCarOptions_on__a8ZQy` (켜진 옵션)
- **미설치 옵션**: `.PeerIntoCarOptions_hide__iP9HX` (꺼진 옵션)

#### 카테고리 자동 분류
```python
category_keywords = {
    'exterior_interior': ['헤드램프', 'LED', '선루프', '알루미늄 휠', ...],
    'safety': ['TCS', '에어백', 'ABS', 'ESP', '충돌감지', ...],
    'convenience_multimedia': ['에어컨', '스마트키', '내비게이션', ...],
    'seats': ['시트', '가죽', '열선', '통풍', '전동', ...]
}
```

#### 옵션 텍스트 추출 로직
```python
for option_element in installed_options:
    # 첫 번째 시도: span 요소에서 텍스트 추출
    option_text = await option_element.locator('.PeerIntoCarOptions_link_item__GydTO span').first.text_content()

    # 두 번째 시도: 전체 텍스트에서 가격 제거
    if not option_text:
        full_text = await option_element.text_content()
        price_match = re.search(r'(\d+(?:,\d+)*)\s*만원', full_text)
        if price_match:
            option_text = full_text.replace(price_match.group(0), '').strip()

    # 카테고리 분류
    for category, keywords in category_keywords.items():
        if any(keyword in option_text for keyword in keywords):
            result['options'][category].append(option_text)
```

#### 선택옵션 추출 (가격 정보 포함)
```python
price_options = await self.page.locator('.PeerIntoCarOptions_price_option__mhJt0').all()

for price_option in price_options:
    full_text = await price_option.text_content()
    # "LED 헤드램프 30만원" → {"name": "LED 헤드램프", "price": "30만원"}
    price_match = re.search(r'(\d+(?:,\d+)*)\s*만원', full_text)
    if price_match:
        option_name = full_text.replace(price_match.group(0), '').strip()
        result['selected_options'].append({
            'name': option_name,
            'price': price_match.group(0)
        })
```

**데이터 구조**:
```json
{
  "options": {
    "exterior_interior": ["LED 헤드램프", "파노라마 선루프", "알루미늄 휠"],
    "safety": ["전방충돌방지보조", "차선이탈경고", "후방카메라"],
    "convenience_multimedia": ["스마트키", "내비게이션", "열선스티어링휠"],
    "seats": ["가죽시트", "운전석 전동시트", "통풍시트"]
  },
  "selected_options": [
    {"name": "LED 헤드램프", "price": "30만원"},
    {"name": "파노라마 선루프", "price": "80만원"}
  ],
  "selected_options_summary": {
    "total_count": 2,
    "total_price": "110만원"
  }
}
```

---

### 3단계: 성능기록부 크롤링 (`crawl_performance_page`)

**접속 경로**: 메인 페이지 → "성능기록부 자세히보기" 버튼 클릭

#### Car ID 매핑 문제 해결

엔카는 **2개의 서로 다른 Car ID**를 사용합니다:
1. **Detail Page ID**: URL `/cars/detail/{car_id}`
2. **Performance Record ID**: 성능기록부 URL `/mdsl_regcar.do?carid={actual_car_id}`

SafeEncarCrawler는 버튼 클릭으로 실제 ID를 추출합니다:

```python
# 1. "성능기록부 자세히보기" 버튼 찾기
button_selector = 'a.PeerlntoCarDetail_btn__7rJIq[href*="mdsl_regcar.do"]'
button = await self.page.locator(button_selector).first

# 2. href 속성에서 실제 car_id 추출
href = await button.get_attribute('href')
actual_car_id = re.search(r'carid=(\d+)', href).group(1)

# 3. 성능기록부 페이지 이동
performance_url = f"http://www.encar.com/dc/dc_carsearchpopup.do?method=kidiFirstPop&carid={actual_car_id}"
await self.page.goto(performance_url)
```

#### 추출 정보 (`extract_performance_info`)

**1. 기본 정보**
```python
# 차대번호, 최초등록일, 용도, 소유자 변경 등
text = await self.page.locator('body').text_content()
info['차대번호'] = re.search(r'차대번호\s*([A-Z0-9]+)', text)
info['최초등록일'] = re.search(r'최초등록일\s*(\d{4}\.\d{2}\.\d{2})', text)
```

**2. 상세 정밀검사** (`_extract_complete_detailed_inspection`)
- 외관/골격/주요장치/기타 부위별 상태
- 손상 부위 감가액
- 교환/판금/부식 등급

```python
# 표 형식 데이터 파싱
rows = await self.page.locator('table.tbl_blue tbody tr').all()
for row in rows:
    cells = await row.locator('td').all()
    # [부위명, 교환, 판금, 부식, 손상, ...]
    part_data = {
        'part_name': await cells[0].text_content(),
        'exchange': await cells[1].text_content(),
        'sheet_metal': await cells[2].text_content(),
        'corrosion': await cells[3].text_content(),
        'damage': await cells[4].text_content()
    }
```

**3. 시각적 손상 마커** (`_extract_visual_damage_markers`)
- Canvas 기반 차량 이미지의 손상 부위 좌표
- 빨간 점/아이콘으로 표시된 위치 추출

```python
# Canvas 이미지 스크린샷
canvas_element = await self.page.locator('canvas#carImageCanvas').first
screenshot = await canvas_element.screenshot()

# 손상 마커 좌표 추출
damage_markers = await self.page.locator('.damage-marker').all()
for marker in damage_markers:
    box = await marker.bounding_box()
    markers.append({
        'x': box['x'],
        'y': box['y'],
        'type': await marker.get_attribute('data-damage-type')
    })
```

**4. 사고 이력 정보**
```python
# 사고 이력 테이블 파싱
accident_rows = await self.page.locator('.accident-history-table tr').all()
for row in accident_rows:
    history.append({
        '사고일자': await row.locator('td:nth-child(1)').text_content(),
        '사고내용': await row.locator('td:nth-child(2)').text_content(),
        '수리비용': await row.locator('td:nth-child(3)').text_content()
    })
```

**데이터 구조**:
```json
{
  "performance_record": {
    "actual_car_id": "38120137",
    "차대번호": "KMHSH81CBHU123456",
    "최초등록일": "2016.02.15",
    "detailed_inspection": {
      "외관": {
        "후드": {"교환": "X", "판금": "W", "부식": "X", "손상": "A"},
        "프론트휀더(좌)": {"교환": "X", "판금": "W1", "부식": "X", "손상": "A"}
      },
      "골격": {
        "프론트패널": {"교환": "X", "부식": "X", "손상": "C"}
      }
    },
    "damage_markers": [
      {"x": 150, "y": 80, "type": "sheet_metal"},
      {"x": 320, "y": 90, "type": "exchange"}
    ],
    "accident_history": [
      {
        "사고일자": "2018.05.10",
        "사고내용": "접촉사고",
        "수리비용": "120만원"
      }
    ]
  }
}
```

---

### 4단계: 차량 이력 크롤링 (`crawl_vehicle_history`)

**접속 조건**: 로그인 필요 (쿠키 인증)

#### 로그인 프로세스 (`perform_login`)

```python
# 1. 저장된 쿠키 로드 시도
if os.path.exists('encar_cookies.json'):
    cookies = json.load(open('encar_cookies.json'))
    await self.context.add_cookies(cookies)

# 2. 쿠키가 없으면 자동 로그인
else:
    await self.page.goto('https://www.encar.com/login.do')

    # 환경변수에서 계정 정보 로드
    username = os.getenv('ENCAR_USERNAME')
    password = os.getenv('ENCAR_PASSWORD')

    # 로그인 폼 작성
    await self.page.fill('#userId', username)
    await self.page.fill('#userPw', password)
    await self.page.click('#loginBtn')

    # 로그인 성공 대기
    await self.page.wait_for_url('**/mypage**', timeout=10000)

    # 쿠키 저장
    cookies = await self.context.cookies()
    with open('encar_cookies.json', 'w') as f:
        json.dump(cookies, f)
```

#### 차량 이력 추출 (`_extract_complete_vehicle_history`)

```python
# 1. 이력 페이지 이동
history_url = f"https://www.encar.com/dc/dc_cardetailview.do?carid={car_id}"
await self.page.goto(history_url)

# 2. 소유자 변경 이력
owner_changes = await self.page.locator('.owner-change-list tr').all()

# 3. 보험 이력 (My차량이력 서비스)
insurance_history = await self.page.locator('.insurance-history-table tr').all()

# 4. 렌터카 이력
rental_history = await self.page.locator('.rental-history').text_content()
```

**데이터 구조**:
```json
{
  "vehicle_history": {
    "owner_changes": [
      {"date": "2016.02.15", "type": "신규등록"},
      {"date": "2019.08.20", "type": "소유자변경"}
    ],
    "insurance_claims": [
      {
        "date": "2018.05.10",
        "type": "대물",
        "amount": "120만원",
        "status": "완료"
      }
    ],
    "rental_history": "렌터카 이력 없음",
    "total_owners": 2,
    "total_claims": 1
  }
}
```

---

## 안티-캡챠 전략

SafeEncarCrawler는 엔카의 리캡챠(reCAPTCHA) 차단을 우회하기 위해 여러 전략을 사용합니다.

### 1. User-Agent 스푸핑
```python
user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
```
- 최신 크롬 브라우저로 위장
- 봇이 아닌 일반 사용자처럼 보이게 설정

### 2. 리캡챠 감지 및 재시도
```python
page_content = await self.page.content()
if 'captcha' in page_content.lower() or 'recaptcha' in page_content.lower():
    print("⚠️ 리캡챠 감지됨 - 더 긴 대기 후 재시도")
    await asyncio.sleep(10)  # 10초 대기
    await self.page.reload()  # 페이지 새로고침
    await asyncio.sleep(5)    # 5초 추가 대기
```

### 3. 페이지 간 지연 시간 설정
```python
# 기본 대기: 3초
await asyncio.sleep(3)

# 페이지 이동 후: 5초
await self.page.goto(url)
await asyncio.sleep(5)

# 리캡챠 의심 시: 8-10초
await asyncio.sleep(8)
```

### 4. 쿠키 기반 세션 관리
```python
# 한 번 로그인하면 쿠키 저장
cookies = await self.context.cookies()
with open('encar_cookies.json', 'w') as f:
    json.dump(cookies, f)

# 다음 실행 시 쿠키 재사용 (로그인 불필요)
await self.context.add_cookies(cookies)
```

### 5. Headless 모드 선택
```python
# Headless=True: 빠르지만 감지 가능성 높음
self.browser = await self.playwright.chromium.launch(headless=True)

# Headless=False: 느리지만 감지 가능성 낮음 (실제 브라우저처럼 보임)
self.browser = await self.playwright.chromium.launch(headless=False)
```

---

## 데이터 저장 방식

SafeEncarCrawler는 **3가지 저장 모드**를 지원합니다.

### 저장 모드 설정
```python
# 환경변수로 설정
SAVE_MODE=both  # .env 파일

# 또는 코드에서 직접 설정
crawler = SafeEncarCrawler(save_mode='both')
```

### 1. JSON 저장 (`save_mode='json'`)

```python
if self.save_mode in ['json', 'both']:
    # 자동 파일명 생성
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"car_info_db_{car_id}_{timestamp}.json"

    # JSON 파일 저장
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ JSON 저장: {filename}")
```

**장점**:
- 빠른 저장/로드
- 사람이 읽기 쉬운 형식
- 버전 관리 (Git) 용이

**단점**:
- 대량 데이터 검색/필터링 어려움
- 중복 데이터 관리 어려움

### 2. PostgreSQL 저장 (`save_mode='db'`)

```python
if self.save_mode in ['db', 'both']:
    # DB 헬퍼 초기화
    if self.db_helper is None:
        self.db_helper = DatabaseHelper()
        self.db_helper.connect()

    # 데이터 저장
    self.db_helper.save_car_data(data)
    print(f"✅ DB 저장 완료")
```

**DB 스키마** (cars 테이블):
```sql
CREATE TABLE cars (
    id SERIAL PRIMARY KEY,
    car_id VARCHAR(50) UNIQUE,
    url TEXT,
    crawl_time TIMESTAMP,

    -- 기본 정보
    price INTEGER,
    year INTEGER,
    mileage INTEGER,
    fuel_type VARCHAR(50),
    transmission VARCHAR(50),
    displacement VARCHAR(50),
    color VARCHAR(50),
    region VARCHAR(50),

    -- 복잡한 데이터는 JSONB 컬럼에 저장
    options_data JSONB,
    performance_record_data JSONB,
    history_data JSONB,

    -- 메타데이터
    created_at TIMESTAMP DEFAULT NOW()
);

-- 인덱스
CREATE INDEX idx_car_id ON cars(car_id);
CREATE INDEX idx_price ON cars(price);
CREATE INDEX idx_year ON cars(year);
CREATE INDEX idx_mileage ON cars(mileage);
```

**장점**:
- 빠른 검색/필터링/정렬
- 중복 제거 (UNIQUE 제약조건)
- 관계형 데이터 관리
- JSONB로 복잡한 데이터 저장 가능

**단점**:
- 초기 설정 필요 (DB 설치, 테이블 생성)
- JSON보다 저장 속도 느림

### 3. 하이브리드 저장 (`save_mode='both'`, 권장)

```python
# JSON + DB 둘 다 저장
crawler = SafeEncarCrawler(save_mode='both')
```

**장점**:
- JSON: 백업 및 디버깅 용이
- DB: 프로덕션 검색/필터링 용이
- 데이터 손실 방지 (이중 저장)

**사용 사례**:
- JSON: 개발/디버깅 단계
- DB: 프로덕션 서비스
- Both: 중요 데이터 (백업 필요)

---

## 주요 기술적 특징

### 1. 비동기 처리 (Async/Await)

모든 I/O 작업은 비동기로 처리되어 효율적입니다:

```python
# ❌ 동기식 (느림)
page.goto(url)
page.click(button)
page.wait_for_selector(selector)

# ✅ 비동기식 (빠름)
await page.goto(url)
await page.click(button)
await page.wait_for_selector(selector)
```

### 2. 안전한 정규식 검색

`safe_search` 메서드는 정규식 오류를 방지합니다:

```python
def safe_search(self, pattern: str, text: str, group: int = 1):
    try:
        match = re.search(pattern, text)
        if match and len(match.groups()) >= group:
            return match.group(group)
        return None
    except Exception:
        return None  # 오류 발생 시 None 반환 (크롤러 중단 방지)
```

### 3. 요소 대기 전략

JavaScript 렌더링을 기다리는 3가지 방법:

```python
# 1. 고정 시간 대기 (가장 안전하지만 비효율적)
await asyncio.sleep(5)

# 2. DOM 로딩 대기 (중간)
await page.goto(url, wait_until='domcontentloaded')

# 3. 특정 요소 대기 (가장 효율적)
await page.wait_for_selector('.my-element', timeout=10000)
```

### 4. 오류 처리 (Graceful Degradation)

크롤링 중 일부 오류가 발생해도 전체 프로세스는 계속됩니다:

```python
try:
    options_info = await self.crawl_options_page(car_id)
    if options_info:
        result['options'] = options_info
except Exception as e:
    print(f"⚠️ 옵션 크롤링 실패: {e}")
    # 계속 진행 (성능기록부 크롤링)

try:
    performance_info = await self.crawl_performance_page(car_id)
    if performance_info:
        result['performance_record'] = performance_info
except Exception as e:
    print(f"⚠️ 성능기록부 크롤링 실패: {e}")
    # 계속 진행 (차량 이력 크롤링)
```

### 5. 메모리 효율적인 브라우저 관리

```python
async def __del__(self):
    """소멸자: 크롤러 종료 시 자동으로 브라우저 종료"""
    await self.close_browser()

    # DB 연결도 자동 종료
    if self.db_helper:
        self.db_helper.disconnect()
```

### 6. 환경변수 기반 설정

민감 정보는 `.env` 파일로 관리:

```bash
# .env 파일
DB_HOST=localhost
DB_PORT=5432
DB_NAME=encar_db
DB_USER=postgres
DB_PASSWORD=your_password

ENCAR_USERNAME=your_email@example.com
ENCAR_PASSWORD=your_password

SAVE_MODE=both
```

```python
# 코드에서 사용
from dotenv import load_dotenv
load_dotenv()

username = os.getenv('ENCAR_USERNAME')
password = os.getenv('ENCAR_PASSWORD')
```

---

## 사용 예시

### 기본 사용법

```python
import asyncio
from safe_encar_crawler_db import SafeEncarCrawler

async def main():
    # 크롤러 생성 (JSON + DB 저장)
    crawler = SafeEncarCrawler(save_mode='both')

    # 차량 URL
    url = "https://fem.encar.com/cars/detail/39310718"

    # 크롤링 실행
    result = await crawler.crawl_car_info(url)

    # 결과 저장
    crawler.save_data(result)

# 실행
asyncio.run(main())
```

### 명령줄 사용

```bash
# 기본 (both 모드)
python safe_encar_crawler_db.py https://fem.encar.com/cars/detail/39310718

# JSON만 저장
SAVE_MODE=json python safe_encar_crawler_db.py https://fem.encar.com/cars/detail/39310718

# DB만 저장
SAVE_MODE=db python safe_encar_crawler_db.py https://fem.encar.com/cars/detail/39310718
```

### Flask 앱에서 사용

```python
from flask import Flask, request, jsonify
from safe_encar_crawler_db import SafeEncarCrawler
import asyncio

app = Flask(__name__)

@app.route('/api/crawl', methods=['POST'])
async def crawl_car():
    url = request.json.get('url')

    # 크롤러 생성
    crawler = SafeEncarCrawler(save_mode='db')

    # 비동기 실행
    result = await crawler.crawl_car_info(url)
    crawler.save_data(result)

    return jsonify(result)

if __name__ == '__main__':
    app.run(port=5005)
```

---

## 크롤링 플로우 다이어그램

```
사용자 입력 (URL)
    ↓
SafeEncarCrawler 초기화
    ↓
브라우저 실행 (Playwright Chromium)
    ↓
┌─────────────────────────────────────┐
│ 1단계: 기본 정보 크롤링              │
│ - URL: /cars/detail/{car_id}         │
│ - 추출: 가격, 연식, 주행거리 등      │
│ - 리캡챠 감지 & 재시도              │
│ - 대기: 5초                          │
└─────────────────────────────────────┘
    ↓ (3초 대기)
┌─────────────────────────────────────┐
│ 2단계: 옵션 정보 크롤링              │
│ - URL: /cars/option/{car_id}         │
│ - CSS 선택자: .PeerIntoCarOptions_on │
│ - 카테고리 자동 분류 (44개)          │
│ - 대기: 3초                          │
└─────────────────────────────────────┘
    ↓ (8초 대기, 리캡챠 방지)
┌─────────────────────────────────────┐
│ 3단계: 성능기록부 크롤링              │
│ - 버튼 클릭으로 actual_car_id 추출   │
│ - URL: /mdsl_regcar.do?carid={id}    │
│ - 추출: 사고이력, 손상부위, 교환부품 │
│ - 대기: 3초                          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ 4단계: 차량 이력 크롤링 (로그인 필요)│
│ - 쿠키 로드 or 자동 로그인           │
│ - 추출: 소유자변경, 보험이력 등      │
│ - 대기: 3초                          │
└─────────────────────────────────────┘
    ↓
데이터 통합 (JSON 구조)
    ↓
저장 (save_mode에 따라)
    ├─ JSON 파일 (car_info_db_{car_id}_{timestamp}.json)
    ├─ PostgreSQL DB (cars 테이블)
    └─ 둘 다
    ↓
브라우저 종료
    ↓
완료!
```

---

## 트러블슈팅

### 문제 1: 리캡챠 차단

**증상**: "리캡챠 감지됨" 메시지 반복

**해결책**:
```python
# 1. Headless 모드 끄기
self.browser = await self.playwright.chromium.launch(headless=False)

# 2. 대기 시간 증가
await asyncio.sleep(15)  # 5초 → 15초

# 3. User-Agent 변경
user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ...'
```

### 문제 2: 로그인 실패

**증상**: 차량 이력 크롤링 실패

**해결책**:
```bash
# .env 파일 확인
ENCAR_USERNAME=your_email@example.com  # 정확한 이메일
ENCAR_PASSWORD=your_password           # 정확한 비밀번호

# 쿠키 삭제 후 재시도
rm encar_cookies.json
python safe_encar_crawler_db.py <url>
```

### 문제 3: DB 연결 실패

**증상**: "DB 연결 실패" 메시지

**해결책**:
```bash
# 1. PostgreSQL 실행 확인
psql -h localhost -U postgres -d encar_db

# 2. 테이블 생성
python create_tables.py

# 3. .env 파일 확인
DB_HOST=localhost
DB_PORT=5432
DB_NAME=encar_db
DB_USER=postgres
DB_PASSWORD=correct_password
```

### 문제 4: 느린 크롤링 속도

**증상**: 차량 1개 크롤링에 1분 이상 소요

**해결책**:
```python
# 1. 대기 시간 줄이기 (리캡챠 위험 증가)
await asyncio.sleep(2)  # 5초 → 2초

# 2. 불필요한 단계 생략
# 옵션만 필요한 경우
crawler = SafeEncarCrawler(save_mode='json')
result = await crawler.crawl_options_page(car_id)

# 3. 병렬 크롤링 (여러 차량 동시에)
tasks = [crawler.crawl_car_info(url) for url in urls]
results = await asyncio.gather(*tasks)
```

---

## 참고 파일

- **메인 크롤러**: `safe_encar_crawler_db.py`
- **DB 헬퍼**: `db_helper.py`
- **테이블 생성**: `create_tables.py`
- **웹 앱**: `app.py`, `run_app.py`
- **테스트**: `test_db_connection.py`, `test_db_save.py`, `view_db.py`

---

## 라이선스

이 프로젝트는 교육 및 개인 용도로만 사용하시기 바랍니다.
엔카의 이용약관을 준수하며, 상업적 크롤링은 엔카의 사전 동의가 필요합니다.
