# 엔카(Encar) 크롤링 구현 가이드

이 문서는 엔카 사이트의 차량 데이터를 크롤링하기 위해 사용한 분석 방법과 구현 로직을 설명합니다.

## 1. 접근 방식: 내부 API 활용

일반적인 웹 크롤링은 Selenium이나 BeautifulSoup을 사용하여 HTML을 파싱하지만, 엔카의 경우 **내부 API**를 직접 호출하는 방식이 훨씬 효율적입니다.

*   **장점**:
    *   **속도**: 브라우저를 띄우지 않고 데이터만 받아오므로 매우 빠릅니다.
    *   **안정성**: HTML 구조가 변경되어도 API 응답(JSON)은 유지될 가능성이 높습니다.
    *   **데이터**: 파싱할 필요 없이 정형화된 JSON 데이터를 바로 사용할 수 있습니다.

## 2. API 분석 결과

브라우저 개발자 도구(Network 탭)를 통해 분석한 결과, 엔카 검색 페이지는 다음과 같은 API를 사용하여 데이터를 로드합니다.

*   **Endpoint**: `https://api.encar.com/search/car/list/general`
*   **Method**: `GET`
*   **Response Format**: `JSON`

### 필수 헤더 (Headers)
엔카 서버는 일반적인 브라우저 접근이 아닌 요청을 차단할 수 있습니다. 따라서 다음 헤더를 반드시 포함해야 합니다.

1.  **Referer**: `https://www.encar.com/dc/dc_carsearchlist.do?carType=kor`
    *   이전 페이지가 엔카 검색 페이지임을 증명합니다.
2.  **User-Agent**: `Mozilla/5.0 ...`
    *   일반적인 웹 브라우저(Chrome 등)인 척 위장합니다.

## 3. 요청 파라미터 구조

API 호출 시 사용되는 주요 파라미터는 다음과 같습니다.

| 파라미터 | 설명 | 예시 값 |
| :--- | :--- | :--- |
| `count` | 전체 개수 포함 여부 | `true` |
| `q` | 검색 조건 (쿼리) | `(And.Hidden.N._.CarType.Y.)` (국산차 전체) |
| `sr` | 정렬 및 페이징 | `\|ModifiedDate\|0\|20` |

### 페이지네이션 (Pagination) 핵심
`sr` 파라미터가 페이징을 담당합니다. 구조는 `|정렬기준|시작인덱스(offset)|개수(limit)` 입니다.

*   1페이지 (0~19): `|ModifiedDate|0|20`
*   2페이지 (20~39): `|ModifiedDate|20|20`
*   3페이지 (40~59): `|ModifiedDate|40|20`

**주의**: URL 전송 시 `|` 문자는 `%7C`로 인코딩되어야 합니다.

## 4. 데이터 추출 및 저장

API 응답(JSON)에서 `SearchResults` 리스트를 순회하며 필요한 정보를 추출합니다.

### 주요 필드 매핑
*   **차량명**: `Manufacturer` (제조사), `Model` (모델), `Badge` (등급)
*   **가격**: `Price` (단위: 만원)
*   **연식**: `Year` (년월), `FormYear` (형식년도)
*   **주행거리**: `Mileage` (km)
*   **상세 페이지**: `Id` 값을 이용하여 URL 생성
    *   `http://www.encar.com/dc/dc_cardetailview.do?carid={Id}`

## 5. 파이썬 코드 구현 (`encar_crawler.py`)

작성된 코드는 다음 순서로 동작합니다.

1.  `requests` 라이브러리로 API에 GET 요청을 보냅니다.
2.  `sr` 파라미터의 offset 값을 20씩 증가시키며 반복문(Loop)을 돕니다.
3.  응답받은 JSON 데이터를 파싱하여 리스트에 담습니다.
4.  `pandas`를 사용하여 `encar_results.csv` 파일로 저장합니다.
5.  서버 부하를 줄이기 위해 요청 사이에 1초간 대기(`time.sleep(1)`)합니다.

## 6. 필터링 기능 (제조사/모델 검색)

특정 제조사나 모델만 크롤링하고 싶은 경우, 쿼리 스트링에 조건을 추가하면 됩니다.

## 6. 필터링 기능 (제조사/모델 검색)

특정 제조사나 모델만 크롤링하고 싶은 경우, 쿼리 스트링에 조건을 추가하면 됩니다.

*   **기본 쿼리**: `(And.Hidden.N._.CarType.Y.)`
*   **제조사 추가**: `_.Manufacturer.현대.`
*   **모델 추가**: `_.Model.아반떼.`
*   **최종 쿼리 예시**: `(And.Hidden.N._.CarType.Y._.Manufacturer.현대._.Model.아반떼.)`

아반떼 전용 크롤러인 `encar_avante_crawler.py` 파일에 이 로직이 구현되어 있습니다.

```bash
python3 encar_avante_crawler.py
```
