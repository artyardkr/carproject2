# 엔카 데이터베이스 스키마 설계 및 최적화 전략

V2(목록)와 V6(상세) 데이터를 효율적으로 통합하고 빠르게 조회하기 위한 데이터베이스 설계 방안입니다. 차량 데이터는 **검색(Listing)**은 빈번하고 빠르지만, **상세 정보(Detail)**는 복잡하고 양이 많다는 특징이 있습니다. 이를 고려한 **하이브리드 설계**를 추천합니다.

## 1. 추천 데이터베이스: PostgreSQL (또는 MySQL 8.0+)

*   **이유**: 관계형 데이터(가격, 연식 등)와 비정형 데이터(옵션 리스트, 점검 소견 등 JSON)를 동시에 완벽하게 지원합니다.
*   **핵심 기능**: `JSONB` 타입을 사용하여 복잡한 상세 정보를 유연하게 저장하면서도 인덱싱이 가능합니다.

---

## 2. 테이블 구조 설계 (Schema Design)

데이터 성격에 따라 3개의 주요 테이블로 정규화(Normalization)하는 것을 추천합니다.

### A. `cars` (메인 테이블 - V2 데이터 중심)
가장 빈번하게 조회되고 업데이트되는 "목록" 정보입니다. 검색 속도를 위해 핵심 필드만 가볍게 유지합니다.

| 컬럼명 | 타입 | 설명 | 인덱스 여부 |
| :--- | :--- | :--- | :--- |
| **`id`** | `BIGINT` | **Primary Key (Car ID)** | ✅ (PK) |
| `vehicle_id` | `BIGINT` | 내부 식별자 (V6용) | ✅ |
| `manufacturer` | `VARCHAR` | 제조사 (예: 현대) | ✅ |
| `model` | `VARCHAR` | 모델 (예: 아반떼) | ✅ |
| `price` | `INTEGER` | 가격 (만원) | ✅ |
| `year` | `INTEGER` | 연식 (예: 2022) | ✅ |
| `mileage` | `INTEGER` | 주행거리 (km) | |
| `fuel_type` | `VARCHAR` | 연료 (예: 가솔린) | |
| `status` | `VARCHAR` | 상태 (SALE, SOLD) | ✅ |
| `last_updated` | `TIMESTAMP` | 마지막 크롤링 시간 | |

### B. `car_details` (상세 정보 테이블 - V6 데이터)
V6에서 가져온 상세 정보를 저장합니다. 1:1 관계입니다.

| 컬럼명 | 타입 | 설명 |
| :--- | :--- | :--- |
| `car_id` | `BIGINT` | **Foreign Key (cars.id)** |
| `options` | `JSONB` | 옵션 코드 리스트 (예: `["001", "004"]`) |
| `inspection_date` | `DATE` | 성능점검일 |
| `inspector` | `VARCHAR` | 점검자 이름 |
| `accident_history` | `JSONB` | 사고/수리 내역 (JSON 구조) |
| `insurance_summary` | `JSONB` | 보험 이력 요약 |

### C. `price_history` (시세 변동 추적 - 선택 사항)
차량의 가격 변동을 시계열로 기록하여 "시세 분석"을 할 수 있습니다.

| 컬럼명 | 타입 | 설명 |
| :--- | :--- | :--- |
| `id` | `SERIAL` | PK |
| `car_id` | `BIGINT` | FK |
| `price` | `INTEGER` | 가격 |
| `recorded_at` | `TIMESTAMP` | 기록 시간 |

---

## 3. 성능 최적화 전략 (Performance Tuning)

### 1) 인덱싱 (Indexing)
빠른 검색을 위해 `cars` 테이블의 주요 검색 조건에 인덱스를 겁니다.
```sql
-- 제조사+모델 복합 인덱스 (가장 흔한 검색 패턴)
CREATE INDEX idx_cars_make_model ON cars (manufacturer, model);

-- 가격 범위 검색용 인덱스
CREATE INDEX idx_cars_price ON cars (price);

-- 옵션 검색을 위한 GIN 인덱스 (PostgreSQL 특화)
-- 예: "선루프(014)가 있는 차만 검색" 할 때 엄청나게 빠름
CREATE INDEX idx_car_details_options ON car_details USING GIN (options);
```

### 2) Upsert (Insert + Update) 전략
크롤링 할 때마다 데이터가 이미 있는지 확인하고, 있으면 업데이트, 없으면 삽입하는 전략입니다.
```sql
INSERT INTO cars (id, price, last_updated)
VALUES (40566987, 3400, NOW())
ON CONFLICT (id) 
DO UPDATE SET 
    price = EXCLUDED.price, 
    last_updated = NOW();
```

### 3) 파티셔닝 (Partitioning) - 데이터가 수백만 건 넘어갈 때
`status`가 'SOLD'(판매완료)인 데이터는 별도 테이블이나 파티션으로 분리하여, 현재 판매 중인 차량(`SALE`) 테이블의 조회 속도를 최상으로 유지합니다.

---

## 4. 결론: "어떻게 구성해야 빠른가?"

1.  **테이블 분리**: 가벼운 `cars` 테이블과 무거운 `car_details` 테이블을 쪼개세요. 목록 조회 시에는 `cars`만 읽어서 속도를 높입니다.
2.  **JSONB 활용**: 옵션이나 사고 내역처럼 구조가 가변적인 데이터는 억지로 컬럼을 만들지 말고 `JSONB`에 넣고 인덱스를 거세요.
3.  **PK 활용**: 엔카의 `Car ID`를 그대로 DB의 Primary Key로 사용하세요. 중복 방지와 조회가 가장 빠릅니다.
