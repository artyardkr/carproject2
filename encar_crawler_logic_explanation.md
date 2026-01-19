# 엔카 크롤러 V6 상세 기술 분석 보고서

이 문서는 `encar_crawler_v6.py`의 내부 작동 원리를 **코드 레벨**에서 상세하게 분석하여 설명합니다. 단순한 흐름을 넘어, **어떤 코드가 어떤 데이터를 어떻게 추출하는지** 구체적으로 다룹니다.

---

## 1. 핵심 기술 스택 (Tech Stack)

*   **Python 3.12**: 전체 스크립트 실행 언어.
*   **Requests**: 웹 브라우저 없이 HTTP 요청을 보내 데이터를 받아오는 라이브러리. (속도 최적화의 핵심)
*   **BeautifulSoup4**: 받아온 HTML 문서에서 특정 태그나 클래스를 찾아내는 파싱 라이브러리.
*   **JSON**: 엔카의 최신 웹페이지들이 데이터를 자바스크립트 객체(JSON) 형태로 숨겨두는 것을 파싱하기 위해 사용.
*   **Regular Expression (re)**: HTML 텍스트 속에 숨어 있는 JSON 문자열을 정교하게 발라내기 위해 사용.

---

## 2. 상세 로직 분석 (Step-by-Step)

### Step 1. 차량 상세 정보 추출 (`get_car_detail_with_options`)

이 단계는 **"숨겨진 JSON 찾기"**가 핵심입니다.

1.  **요청 (Request)**: `https://fem.encar.com/cars/detail/{CarID}` 주소로 접속합니다.
2.  **데이터 위치**: 이 페이지는 화면에 보이는 텍스트를 긁어오는 것이 아닙니다. 소스 코드 내부에 `__PRELOADED_STATE__`라는 자바스크립트 변수 안에 모든 데이터가 담겨 있습니다.
3.  **추출 방법 (Regex)**:
    ```python
    # 정규표현식으로 __PRELOADED_STATE__ 변수 안의 JSON 문자열만 쏙 뽑아냅니다.
    match = re.search(r'__PRELOADED_STATE__\s*=\s*(\{.*?\});?\s*</script>', resp.text, re.DOTALL)
    data = json.loads(match.group(1)) # 문자열을 파이썬 딕셔너리로 변환
    ```
4.  **Vehicle ID 확보**: 여기서 추출한 `data['cars']['base']['vehicleId']`가 바로 **진짜 차량 ID**입니다. 이 ID가 없으면 3단계(성능기록부)를 수행할 수 없습니다.

### Step 2. 보험 이력 추출 (`get_insurance_history`)

이 단계도 **"JSON 데이터 추출"** 방식입니다.

1.  **요청**: `https://car.encar.com/history?carId={CarID}` (여기선 광고 ID 사용 가능)
2.  **데이터 위치**: 소스 코드 내부의 `<script id="__NEXT_DATA__">` 태그 안에 데이터가 있습니다. 이는 Next.js 프레임워크를 사용하는 사이트들의 특징입니다.
3.  **추출 방법**:
    ```python
    soup = BeautifulSoup(resp.text, 'html.parser')
    next_data = soup.find('script', id='__NEXT_DATA__') # 태그를 찾고
    data = json.loads(next_data.string) # 내부 텍스트를 JSON으로 변환
    ```
4.  **결과**: 사고 횟수, 소유자 변경 횟수 등을 깔끔하게 가져옵니다.

### Step 3. 성능점검기록부 추출 (`get_inspection_record`)

이 단계가 가장 까다로우며, **V6의 핵심 기술**이 집약된 곳입니다.

#### A. 접속 전략 (The Connection Strategy)
*   **문제**: 일반적인 방법으로 접속하면 엔카 서버가 "502 Bad Gateway" 에러를 내거나 접속을 차단합니다.
*   **해결책 1 (Vehicle ID)**: Step 1에서 얻은 `vehicleId`를 URL 파라미터로 사용합니다. (`carid={VehicleID}`)
*   **해결책 2 (헤더 위장)**: `Referer` 헤더를 `https://www.encar.com/`으로 설정하여, 마치 엔카 홈페이지에서 링크를 타고 들어온 것처럼 위장합니다.
*   **해결책 3 (재시도 로직)**: 만약 접속이 실패하면 2초 대기 후 다시 시도하는 `Retry Logic`을 구현했습니다.

#### B. 데이터 파싱 (HTML Parsing)
이 페이지는 JSON이 아닌 **순수 HTML 표(Table)**로 되어 있어 `BeautifulSoup`으로 직접 긁어야 합니다.

1.  **점검자/고지자/날짜**:
    *   HTML의 `<div class="boxst">` 안에 있는 `<p class="sign">` 태그를 찾습니다.
    *   그 안의 텍스트를 읽어 "점검자: 홍길동" 같은 정보를 가져옵니다.

2.  **선택된 항목 (Bold) 추출 알고리즘**:
    *   성능기록부에는 수많은 항목(양호, 불량, 미세누유 등)이 나열되어 있습니다.
    *   실제 점검자가 체크한 항목은 HTML 태그에 `class="on"`이라는 속성이 붙습니다.
    *   **코드 로직**:
        ```python
        # 모든 테이블의 셀(td)을 순회하면서
        for td in tds:
            # class가 "on"인 span 태그가 있는지 확인
            on_spans = td.find_all('span', class_='on')
            if on_spans:
                # 있다면 그 텍스트를 가져와서 "Selected: 양호" 형태로 저장
                selected = [s.get_text() for s in on_spans]
        ```
    *   이 로직 덕분에 단순히 모든 텍스트를 긁는 게 아니라, **실제 차량 상태**만 정확히 짚어낼 수 있습니다.

---

## 3. 요약 (Summary)

| 단계 | 대상 데이터 | 기술 방식 | 핵심 포인트 |
| :--- | :--- | :--- | :--- |
| **1** | 차량 상세/옵션 | **Regex + JSON** | `__PRELOADED_STATE__`에서 **Vehicle ID** 추출 |
| **2** | 보험 이력 | **BeautifulSoup + JSON** | `__NEXT_DATA__` 태그 파싱 |
| **3** | 성능점검기록부 | **BeautifulSoup + HTML** | **Vehicle ID** 사용, `class="on"`으로 **Bold** 항목 식별 |

`encar_crawler_v6.py`는 이 세 가지 서로 다른 방식을 유기적으로 결합하여, 엔카의 복잡한 보안과 데이터 구조를 뚫고 필요한 정보를 완벽하게 수집합니다.
