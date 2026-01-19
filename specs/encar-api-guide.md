# 🔌 엔카 네트워크 API 완전 가이드

> **탐색 날짜**: 2026-01-18  
> **탐색 방법**: Playwright 브라우저 네트워크 인터셉션

---

## 1. 차량 검색/리스트 API (핵심)

### 1.1 일반 매물 검색
```
GET https://api.encar.com/search/car/list/general
```

### 1.2 프리미엄 매물 검색
```
GET https://api.encar.com/search/car/list/premium
```

**공통 파라미터:**
| 파라미터 | 설명 | 예시 |
|---------|------|------|
| `q` | 검색 쿼리 (필터 조건) | `(And.Hidden.N._.Manufacturer.현대.)` |
| `sr` | 정렬 및 페이징 | `\|ModifiedDate\|0\|20` |
| `count` | 총 개수 반환 여부 | `true` / `false` |

**쿼리(q) 문법 예시:**
```
# 현대 차량
(And.Hidden.N._.Manufacturer.현대.)

# 현대 + 가격 1000~2000만원
(And.Hidden.N._.(C.CarType.Y._.Manufacturer.현대.)_.(C.Price.range(1000..2000).))

# 엔카진단 완료 차량
(And.Hidden.N._.Diagnosis.Y.)
```

---

## 2. 차량 상세 정보 API

### 2.1 차량 기본 옵션
```
GET https://api.encar.com/v1/readside/vehicles/car/{carid}/options/choice
```

### 2.2 엔카진단 결과
```
GET https://api.encar.com/v1/readside/diagnosis/vehicle/{carid}
```

### 2.3 셀링포인트 (판매 강조점)
```
GET https://api.encar.com/v1/readside/diagnosis/vehicle/{carid}/sellingpoint
```

### 2.4 조회수 정보
```
GET https://api.encar.com/legacy/usedcar/sale/car/viewcount/{carid}
```

### 2.5 클린엔카 상태
```
GET https://api.encar.com/v1/readside/clean-encar/vehicle/{carid}
```

---

## 3. 성능점검 및 이력 API

### 3.1 성능점검 데이터 (JSON)
```
GET https://api.encar.com/v1/readside/inspection/vehicle/{carid}
```

### 3.2 성능기록부 (HTML 페이지)
```
GET https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={carid}
```

### 3.3 차량이력 요약
```
GET https://api.encar.com/v1/readside/record/vehicle/{carid}/open?vehicleNo={vehicleNo}
```

> ⚠️ **상세 보험이력**은 로그인 필요:  
> `https://car.encar.com/history?carId={carid}`

---

## 4. 유틸리티 API

| 엔드포인트 | 용도 |
|-----------|------|
| `https://www.encar.com/banner.do?method=getFuel` | 연료 정보 |
| `https://www.encar.com/banner.do?method=carListBottom` | 배너 정보 |
| `https://www.encar.com/co/loginCheck.do` | 로그인 상태 확인 |

---

## 5. 외부 서비스 (참고)

| 서비스 | 엔드포인트 | 용도 |
|--------|-----------|------|
| AWS Firehose | `firehose.ap-northeast-2.amazonaws.com` | 로그 수집 |
| AWS Cognito | `cognito-identity.ap-northeast-2.amazonaws.com` | 인증 |
| Sentry | `sentry.io` | 에러 트래킹 |

---

## 6. 실제 사용 예시

### Python에서 차량 검색 API 호출
```python
import requests

# 현대 차량 20개 조회
url = "https://api.encar.com/search/car/list/premium"
params = {
    "count": "true",
    "q": "(And.Hidden.N._.Manufacturer.현대.)",
    "sr": "|ModifiedDate|0|20"
}

response = requests.get(url, params=params)
data = response.json()

print(f"총 차량 수: {data['Count']}")
for car in data['SearchResults']:
    print(f"- {car['Manufacturer']} {car['Model']} / {car['Price']}만원")
```

### 차량 상세 정보 조회
```python
carid = "123456789"  # 차량 ID

# 옵션 정보
options_url = f"https://api.encar.com/v1/readside/vehicles/car/{carid}/options/choice"
options = requests.get(options_url).json()

# 엔카진단 결과
diagnosis_url = f"https://api.encar.com/v1/readside/diagnosis/vehicle/{carid}"
diagnosis = requests.get(diagnosis_url).json()

# 성능점검 데이터
inspection_url = f"https://api.encar.com/v1/readside/inspection/vehicle/{carid}"
inspection = requests.get(inspection_url).json()
```

---

## 7. 크롤러 활용 팁

### ✅ 권장사항
1. **프리미엄 API 사용** - `premium` 엔드포인트가 더 많은 데이터 포함
2. **count 파라미터** - 첫 요청에만 `true`로 설정 (성능)
3. **페이징** - `sr` 파라미터로 offset/limit 제어

### ⚠️ 주의사항
1. **Rate Limit** - 너무 빠른 요청 시 차단 가능
2. **User-Agent** - 적절한 브라우저 UA 설정 필요
3. **쿠키** - 일부 API는 세션 쿠키 필요

---

## 탐색 녹화

![API 탐색 과정](/Users/songhyowon/.gemini/antigravity/brain/0bf3648e-f84a-4cfc-95ec-e3450b0ae770/encar_api_capture_1768718012352.webp)
