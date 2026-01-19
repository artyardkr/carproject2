# 🚗 엔카(Encar) 웹사이트 E2E 테스트 계획서

> **생성일**: 2026-01-18  
> **테스트 도구**: Playwright  
> **Seed 파일**: `tests/encar/seed.spec.ts`

---

## 개요

이 테스트 계획서는 Playwright Test Planner 방식으로 작성되었으며, 엔카 중고차 플랫폼의 핵심 사용자 여정을 검증합니다.

### 테스트 대상 URL
| 페이지 | URL |
|--------|-----|
| 메인 페이지 | `https://www.encar.com/index.do` |
| 국산차 검색 리스트 | `https://www.encar.com/dc/dc_carsearchlist.do?carType=kor#!` |
| 차량 상세 페이지 | `https://fem.encar.com/cars/detail/{carId}` |
| 성능점검표 | `https://fem.encar.com/cars/{carId}/report` |

---

## 1. 메인 페이지 테스트 (Main Page)

### 1.1 메인 페이지 로드 및 GNB 확인
**Steps:**
1. `https://www.encar.com/index.do` 접속
2. 페이지 타이틀에 "엔카" 포함 확인
3. GNB(Global Navigation Bar) 존재 확인
4. "내차사기", "내차팔기", "시세", "미디어" 메뉴 표시 확인

**Expected:**
- 페이지 정상 로드 (HTTP 200)
- 모든 GNB 메뉴 클릭 가능 상태

### 1.2 퀵 검색 기능 확인
**Steps:**
1. 메인 페이지에서 제조사 드롭다운 클릭
2. "현대" 선택
3. 모델 드롭다운 활성화 확인
4. "아반떼" 선택
5. 검색 버튼 클릭

**Expected:**
- 제조사 선택 시 모델 드롭다운 활성화
- 검색 결과 페이지로 이동

### 1.3 국산차 검색 리스트 이동
**Steps:**
1. GNB에서 "내차사기" 메뉴 hover
2. "국산" 메뉴 클릭
3. URL 확인

**Expected:**
- URL이 `dc_carsearchlist.do?carType=kor` 패턴과 일치

---

## 2. 차량 검색 리스트 테스트 (Car Search List)

### 2.1 차량 리스트 로드 확인
**Steps:**
1. `https://www.encar.com/dc/dc_carsearchlist.do?carType=kor#!` 접속
2. 페이지 로드 완료 대기
3. 차량 카드 목록 표시 확인

**Expected:**
- 최소 10개 이상의 차량 카드 표시
- 각 카드에 이미지, 모델명, 가격 정보 포함

### 2.2 좌측 필터 사이드바 확인
**Steps:**
1. 좌측 사이드바 존재 확인
2. 제조사/모델 필터 존재 확인
3. 연식 필터 존재 확인
4. 주행거리 필터 존재 확인
5. 가격 필터 존재 확인

**Expected:**
- 모든 필터 옵션이 클릭 가능한 상태

### 2.3 제조사 필터 적용
**Steps:**
1. 제조사 필터에서 "현대" 선택
2. 필터 적용 대기
3. 리스트 업데이트 확인

**Expected:**
- 필터 적용 후 URL에 조건 반영
- 리스트의 모든 차량이 현대 차량

### 2.4 가격 필터 적용
**Steps:**
1. 가격 필터 클릭
2. 최소 가격 "500만원" 입력
3. 최대 가격 "2000만원" 입력
4. 적용 버튼 클릭

**Expected:**
- 가격 범위 내 차량만 표시
- 리스트 상단에 적용된 필터 표시

### 2.5 엔카진단 필터 적용
**Steps:**
1. 엔카진단 체크박스 클릭
2. 리스트 업데이트 대기

**Expected:**
- 엔카진단 마크가 있는 차량만 리스트에 표시

### 2.6 정렬 옵션 변경
**Steps:**
1. 정렬 옵션 드롭다운 클릭
2. "가격 낮은순" 선택
3. 리스트 재정렬 확인

**Expected:**
- 리스트가 가격 오름차순으로 정렬됨

### 2.7 차량 카드 클릭하여 상세 페이지 이동
**Steps:**
1. 첫 번째 차량 카드 클릭
2. 새 페이지/탭 열림 확인
3. 상세 페이지 URL 확인

**Expected:**
- URL이 `fem.encar.com/cars/detail/` 패턴과 일치

---

## 3. 차량 상세 페이지 테스트 (Car Detail Page)

### 3.1 기본 정보 표시 확인
**Steps:**
1. 차량 상세 페이지 접속
2. 차량명 표시 확인
3. 가격 표시 확인 (예: "190만원")
4. 차량 이미지 갤러리 로드 확인

**Expected:**
- 모든 기본 정보 정상 표시
- 이미지 최소 1장 이상 로드

### 3.2 상단 탭 네비게이션 확인
**Steps:**
1. 상단 탭 메뉴 확인 (기본정보, 옵션정보, 차량상태, 보증현황, 엔카서비스)
2. "옵션정보" 탭 클릭
3. 해당 섹션으로 스크롤 확인

**Expected:**
- 각 탭 클릭 시 해당 섹션으로 부드럽게 스크롤

### 3.3 주요 옵션 정보 확인
**Steps:**
1. 옵션 정보 섹션으로 스크롤
2. 주요 옵션 아이콘 확인 (선루프, 네비게이션, 열선시트 등)
3. "15개 옵션 모두보기" 버튼 클릭
4. 상세 옵션 페이지/모달 확인

**Expected:**
- 옵션 아이콘과 설명 정상 표시
- 전체 옵션 목록 확인 가능

### 3.4 차량 상태 정보 확인
**Steps:**
1. 차량상태 섹션 확인
2. 보험이력 정보 표시 확인 (예: "8건")
3. 성능점검내역 정보 확인
4. 신차대비 가격 하락률 확인

**Expected:**
- 보험이력 건수 표시
- 사고/교환/부식 정보 요약 표시

### 3.5 성능점검표 페이지 이동
**Steps:**
1. "성능점검내역" 링크 클릭
2. 새 탭/페이지 열림 확인
3. 성능점검표 로드 확인

**Expected:**
- 차량 등록번호 표시
- 점검 항목별 상태 표시 (양호/불량)
- 점검자 정보 표시

### 3.6 문의하기 버튼 동작
**Steps:**
1. "문의하기" 버튼 확인
2. 버튼 클릭 가능 상태 확인
3. 버튼 클릭

**Expected:**
- 문의 폼 또는 모달 표시

### 3.7 구매 버튼 동작
**Steps:**
1. "엔카를 통해 구매하기" 버튼 확인
2. 버튼 클릭

**Expected:**
- 구매 프로세스 페이지 또는 모달 표시

---

## 4. 네거티브 테스트 (Negative Tests)

### 4.1 존재하지 않는 차량 ID 접근
**Steps:**
1. `https://fem.encar.com/cars/detail/99999999999` 접속
2. 에러 처리 확인

**Expected:**
- 404 에러 페이지 또는 "차량을 찾을 수 없습니다" 메시지

### 4.2 검색 결과 없음 처리
**Steps:**
1. 차량 리스트에서 극단적인 조건 설정
   - 가격: 1원 ~ 100원
   - 연식: 2030년
2. 검색 결과 확인

**Expected:**
- "검색 결과가 없습니다" 메시지 표시
- 검색 조건 초기화 버튼 제공

### 4.3 잘못된 필터 조합
**Steps:**
1. 상충되는 필터 조합 시도
   - 예: 2024년식 이상 + 가격 50만원 이하
2. 결과 확인

**Expected:**
- 적절한 안내 메시지 또는 빈 결과 표시

---

## 5. 크로스 브라우저 테스트

### 5.1 Chrome 브라우저
- 모든 시나리오를 Chrome에서 실행

### 5.2 Firefox 브라우저
- 주요 시나리오를 Firefox에서 실행

### 5.3 Safari 브라우저
- 주요 시나리오를 Safari에서 실행

### 5.4 모바일 뷰포트
- 모바일 크기(375x667)에서 주요 시나리오 실행

---

## 6. 성능 테스트 기준

| 측정 항목 | 목표 값 |
|----------|--------|
| 메인 페이지 로드 | < 3초 |
| 검색 리스트 로드 | < 5초 |
| 상세 페이지 로드 | < 3초 |
| 필터 적용 응답 | < 2초 |

---

## 테스트 우선순위

| 우선순위 | 범위 | 시나리오 |
|---------|------|---------|
| **P0 (Critical)** | 핵심 사용자 여정 | 1.1, 1.3, 2.1, 2.7, 3.1, 3.5 |
| **P1 (High)** | 주요 기능 | 2.2~2.6, 3.2~3.4 |
| **P2 (Medium)** | 부가 기능 | 3.6, 3.7, 4.x |
| **P3 (Low)** | 크로스 브라우저 | 5.x |

---

## 셀렉터 가이드

> 실제 테스트 작성 시 아래 셀렉터를 참고하세요.

```javascript
// 메인 페이지
const gnbMenu = 'nav, .gnb, #gnb';
const searchButton = 'button:has-text("검색")';

// 차량 리스트
const carCard = '.car_info, [class*="car-card"], [class*="vehicle"]';
const filterSidebar = '.filter, .search_filter, aside';
const manufacturerFilter = 'text=제조사, text=메이커';
const priceFilter = 'text=가격';

// 차량 상세
const carPrice = '[class*="price"], .car_price';
const contactButton = 'button:has-text("문의"), a:has-text("문의")';
const optionsButton = 'text=/옵션.*모두보기/';
const inspectionLink = 'text=성능점검';
```

---

## 첨부: 탐색 녹화

테스트 계획 수립을 위한 웹사이트 탐색 과정이 녹화되었습니다:

![Encar 웹사이트 탐색 녹화](/Users/songhyowon/.gemini/antigravity/brain/0bf3648e-f84a-4cfc-95ec-e3450b0ae770/encar_planner_flow_1768664973444.webp)

### 차량 상세 페이지 스크린샷

![차량 옵션 정보 화면](/Users/songhyowon/.gemini/antigravity/brain/0bf3648e-f84a-4cfc-95ec-e3450b0ae770/car_options_modal_1768665041499.png)
