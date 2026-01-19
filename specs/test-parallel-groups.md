# 🔀 엔카 테스트 병렬 실행 그룹 분석

## 의존성 분석 기준

| 분류 | 설명 | 병렬 처리 |
|------|------|----------|
| **독립 테스트** | 상태 변경 없이 읽기만 수행 | ✅ 가능 |
| **상태 변경 테스트** | 필터/정렬 등 페이지 상태 변경 | ⚠️ 격리 필요 |
| **순차 의존 테스트** | 이전 테스트 결과에 의존 | ❌ 순차 실행 |

---

## 병렬 실행 그룹 구성

```mermaid
graph TD
    subgraph "Parallel Group 1 - Main Page"
        A1[1.1 페이지 로드/GNB]
        A2[1.2 퀵 검색]
        A3[1.3 국산차 이동]
    end
    
    subgraph "Parallel Group 2 - List Verification"
        B1[2.1 리스트 로드]
        B2[2.2 필터 사이드바]
        B3[2.7 상세 이동]
    end
    
    subgraph "Serial Group 3 - Filter Tests"
        C1[2.3 제조사 필터] --> C2[2.4 가격 필터]
        C2 --> C3[2.5 엔카진단 필터]
        C3 --> C4[2.6 정렬 변경]
    end
    
    subgraph "Parallel Group 4 - Detail Page"
        D1[3.1 기본 정보]
        D2[3.2 탭 네비게이션]
        D3[3.3 옵션 정보]
        D4[3.4 차량 상태]
        D5[3.5 성능점검표]
        D6[3.6 문의 버튼]
        D7[3.7 구매 버튼]
    end
    
    subgraph "Parallel Group 5 - Negative"
        E1[4.1 잘못된 ID]
        E2[4.2 검색 결과 없음]
        E3[4.3 필터 조합 오류]
    end
```

---

## 상세 그룹 분류

### 🟢 Group 1: 메인 페이지 (완전 병렬)
> **특징**: 각 테스트가 메인 페이지에서 독립적으로 시작, 서로 다른 기능 테스트

| 시나리오 | 테스트 대상 | 상태 변경 | 병렬 가능 이유 |
|---------|------------|----------|--------------|
| 1.1 | GNB 메뉴 | ❌ | 읽기 전용 확인 |
| 1.2 | 퀵 검색 | ❌ | 드롭다운 선택 후 페이지 이동 |
| 1.3 | 네비게이션 | ❌ | 클릭 후 페이지 이동 |

```typescript
// Group 1: 병렬 실행 가능
test.describe.parallel('Main Page Tests', () => {
  test('1.1 페이지 로드 및 GNB 확인', ...);
  test('1.2 퀵 검색 기능', ...);
  test('1.3 국산차 검색 이동', ...);
});
```

---

### 🟢 Group 2: 리스트 페이지 - 읽기 전용 (병렬)
> **특징**: 필터 상태를 변경하지 않고 UI 존재 여부만 확인

| 시나리오 | 테스트 대상 | 상태 변경 | 병렬 가능 이유 |
|---------|------------|----------|--------------|
| 2.1 | 리스트 로드 | ❌ | 카드 존재 확인만 |
| 2.2 | 필터 사이드바 | ❌ | UI 존재 확인만 |
| 2.7 | 상세 이동 | ❌ | 클릭 후 페이지 이동 |

```typescript
// Group 2: 병렬 실행 가능
test.describe.parallel('Car List - Verification', () => {
  test('2.1 차량 리스트 로드', ...);
  test('2.2 필터 사이드바 확인', ...);
  test('2.7 상세 페이지 이동', ...);
});
```

---

### 🔴 Group 3: 리스트 페이지 - 필터 테스트 (순차)
> **특징**: 필터 상태를 변경하므로 순차 실행 필요 (또는 각 테스트에서 필터 초기화)

| 시나리오 | 테스트 대상 | 상태 변경 | 순차 필요 이유 |
|---------|------------|----------|--------------|
| 2.3 | 제조사 필터 | ✅ | URL/리스트 상태 변경 |
| 2.4 | 가격 필터 | ✅ | URL/리스트 상태 변경 |
| 2.5 | 엔카진단 필터 | ✅ | URL/리스트 상태 변경 |
| 2.6 | 정렬 옵션 | ✅ | 리스트 순서 변경 |

```typescript
// Group 3: 순차 실행 또는 각 테스트에서 초기화
test.describe.serial('Car List - Filter Tests', () => {
  test.beforeEach(async ({ page }) => {
    // 매 테스트 전 필터 초기화
    await page.goto('https://www.encar.com/dc/dc_carsearchlist.do?carType=kor#!');
  });
  
  test('2.3 제조사 필터', ...);
  test('2.4 가격 필터', ...);
  test('2.5 엔카진단 필터', ...);
  test('2.6 정렬 옵션', ...);
});

// 또는 병렬화 전략: 각 테스트가 독립적으로 필터 초기화
test.describe.parallel('Car List - Filter Tests (Isolated)', () => {
  test('2.3 제조사 필터', async ({ page }) => {
    await page.goto(BASE_URL); // 새 세션에서 시작
    // ... 테스트
  });
});
```

---

### 🟢 Group 4: 상세 페이지 (완전 병렬)
> **특징**: 동일한 차량 상세 페이지에서 서로 다른 섹션/기능 테스트, 상태 공유 없음

| 시나리오 | 테스트 대상 | 상태 변경 | 병렬 가능 이유 |
|---------|------------|----------|--------------|
| 3.1 | 기본 정보 | ❌ | 읽기 전용 |
| 3.2 | 탭 네비게이션 | ❌ | 스크롤만 변경 |
| 3.3 | 옵션 정보 | ❌ | 모달 열기 (독립) |
| 3.4 | 차량 상태 | ❌ | 읽기 전용 |
| 3.5 | 성능점검표 | ❌ | 새 탭 열림 |
| 3.6 | 문의 버튼 | ❌ | 모달/폼 열기 |
| 3.7 | 구매 버튼 | ❌ | 모달/폼 열기 |

```typescript
// Group 4: 병렬 실행 가능
test.describe.parallel('Car Detail Page', () => {
  const CAR_URL = 'https://fem.encar.com/cars/detail/41187825';
  
  test('3.1 기본 정보 표시', ...);
  test('3.2 탭 네비게이션', ...);
  test('3.3 옵션 정보', ...);
  test('3.4 차량 상태', ...);
  test('3.5 성능점검표 이동', ...);
  test('3.6 문의하기 버튼', ...);
  test('3.7 구매 버튼', ...);
});
```

---

### 🟢 Group 5: 네거티브 테스트 (병렬)
> **특징**: 각각 독립적인 에러 시나리오 테스트

| 시나리오 | 테스트 대상 | 상태 변경 | 병렬 가능 이유 |
|---------|------------|----------|--------------|
| 4.1 | 잘못된 ID | ❌ | 새 페이지 접근 |
| 4.2 | 검색 결과 없음 | ❌ | 새 세션에서 필터 적용 |
| 4.3 | 필터 조합 오류 | ❌ | 새 세션에서 필터 적용 |

```typescript
// Group 5: 병렬 실행 가능
test.describe.parallel('Negative Tests', () => {
  test('4.1 존재하지 않는 차량 ID', ...);
  test('4.2 검색 결과 없음', ...);
  test('4.3 잘못된 필터 조합', ...);
});
```

---

## 최적화된 실행 구조

```
📦 전체 테스트 스위트
│
├── 🟢 Worker 1: Group 1 (Main Page) ─────────────── 3개 병렬
├── 🟢 Worker 2: Group 2 (List Verification) ────── 3개 병렬
├── 🔴 Worker 3: Group 3 (Filter Tests) ─────────── 4개 순차
├── 🟢 Worker 4: Group 4 (Detail Page) ──────────── 7개 병렬
└── 🟢 Worker 5: Group 5 (Negative) ─────────────── 3개 병렬
```

---

## Playwright 설정 예시

```typescript
// playwright.config.ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  fullyParallel: true,
  workers: 5, // 5개 그룹에 맞춰 워커 수 설정
  
  projects: [
    {
      name: 'parallel-tests',
      testMatch: /.*\.parallel\.spec\.ts/,
    },
    {
      name: 'serial-tests', 
      testMatch: /.*\.serial\.spec\.ts/,
      fullyParallel: false,
    },
  ],
});
```

---

## 요약

| 그룹 | 시나리오 | 실행 방식 | 예상 시간 절약 |
|-----|---------|----------|--------------|
| Group 1 | 1.1, 1.2, 1.3 | 🟢 병렬 | 66% |
| Group 2 | 2.1, 2.2, 2.7 | 🟢 병렬 | 66% |
| Group 3 | 2.3, 2.4, 2.5, 2.6 | 🔴 순차 | 0% (격리 필요) |
| Group 4 | 3.1~3.7 | 🟢 병렬 | 85% |
| Group 5 | 4.1, 4.2, 4.3 | 🟢 병렬 | 66% |

**총 20개 시나리오 중 16개 병렬 가능 (80%)**
