# 🔬 엔카 E2E 테스트 발견 사항

> **테스트 실행일**: 2026-01-18  
> **결과**: 21/21 통과 (43초)

---

## 1. 사이트 구조 발견

### 1.1 정렬 기능 구조

정렬은 **드롭다운이 아닌 클릭 가능한 링크 목록**으로 구현됨.

```html
<div class="list_sort">
  <div class="fn_sort">
    <a data-enlog-dt-eventname="ModifiedDate" class="on">최근 등록일순</a>
    <a data-enlog-dt-eventname="PriceAsc">낮은 가격순</a>
    <a data-enlog-dt-eventname="PriceDesc">높은 가격순</a>
    <a data-enlog-dt-eventname="MileageAsc">낮은 주행거리순</a>
    <a data-enlog-dt-eventname="Year">최근연식순</a>
  </div>
</div>
```

**활용 셀렉터:**
```javascript
// 가장 안정적인 방법 (data 속성)
'.list_sort .fn_sort a[data-enlog-dt-eventname="PriceAsc"]'

// 텍스트 기반
page.locator('.list_sort .fn_sort a').filter({ hasText: '낮은 가격순' })
```

---

### 1.2 URL 해시 패턴

필터/정렬 적용 시 URL 해시에 JSON 형태로 인코딩됨:

```
#!{"action":"(And.Hidden.N._.(C.CarType.Y._.Manufacturer.현대.))","sort":"PriceAsc","page":1,"limit":20}
```

| 파라미터 | 설명 | 예시 값 |
|----------|------|---------|
| `action` | 필터 조건 (인코딩됨) | `Manufacturer.현대` |
| `sort` | 정렬 방식 | `ModifiedDate`, `PriceAsc` |
| `page` | 현재 페이지 | 1 |
| `limit` | 페이지당 개수 | 20 |

---

### 1.3 페이지별 주요 셀렉터

#### 메인 페이지
| 요소 | 셀렉터 |
|------|--------|
| GNB 메뉴 | `nav, .gnb, #gnb` |
| 퀵 검색 | `[class*="search"], form` |

#### 차량 리스트
| 요소 | 셀렉터 |
|------|--------|
| 차량 카드 | `.car_info`, `a[href*="detail"]` |
| 필터 영역 | `.search_filter`, `[class*="filter"]` |
| 정렬 옵션 | `.list_sort .fn_sort a` |
| 페이지당 개수 | `select#pagerow` |

#### 상세 페이지
| 요소 | 셀렉터 |
|------|--------|
| 가격 | `[class*="price"]` |
| 탭 메뉴 | `text=기본정보`, `text=옵션정보`, `text=차량상태` |

---

## 2. 에러 처리 동작

| 시나리오 | 결과 |
|----------|------|
| 존재하지 않는 차량 ID | "이 차량은 판매되었거나 삭제된 차량입니다" 메시지 |
| 잘못된 carType 파라미터 | 페이지 정상 로드 (graceful fallback) |
| 극단적인 필터 조합 | 결과 없음 또는 빈 리스트 표시 |

---

## 3. 크롤링 시 고려사항

### ✅ 권장 방법
- `data-enlog-dt-eventname` 속성 활용 (안정적)
- URL 해시 직접 조합으로 필터링된 결과 접근
- 페이지 로드 후 `networkidle` 대기 필수

### ⚠️ 주의사항
- 필터 UI는 동적 로딩 (3초 이상 대기 필요)
- 정렬 시 페이지 리로드 없이 Ajax로 갱신
- 차량 상세는 `fem.encar.com` 도메인 사용

---

## 4. 테스트 실행 결과 요약

```
📦 Group 1 (메인 페이지)     ✅ 3/3  - 병렬 실행
📦 Group 2 (리스트 확인)     ✅ 3/3  - 병렬 실행
📦 Group 3 (필터 테스트)     ✅ 4/4  - 순차 실행 (healed)
📦 Group 4 (상세 페이지)     ✅ 7/7  - 병렬 실행
📦 Group 5 (네거티브)        ✅ 4/4  - 병렬 실행
─────────────────────────────────────
Total: 21 passed (43.0s)
```

---

## 5. Test Healer 적용 내역

### 수정된 테스트: 2.6 정렬 옵션

**원인**: 잘못된 CSS 셀렉터 구문 (CSS와 Playwright `text=` 혼용)

**해결**: 브라우저 검사로 실제 구조 발견 후 수정

```diff
- const sortDropdown = page.locator('[class*="sort"], text=정렬').first();
+ const sortContainer = page.locator('.list_sort .fn_sort');
+ const priceAscOption = page.locator('a[data-enlog-dt-eventname="PriceAsc"]');
```
