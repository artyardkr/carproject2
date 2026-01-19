# 엔카 API 엔드포인트 가이드

네트워크 트래픽 분석을 통해 발견한 엔카 API 엔드포인트 목록입니다.

---

## 🔑 핵심 API 엔드포인트

### 1. 🚗 차량 옵션 정보 (선택 옵션)
```
GET https://api.encar.com/v1/readside/vehicles/car/{vehicleId}/options/choice
```

**응답 구조:**
```json
[
  {
    "optionCd": "10001",
    "optionName": "스노우 화이트 펄",
    "price": 8,               // 신차 옵션 가격 (만원)
    "description": null
  },
  {
    "optionCd": "10002",
    "optionName": "와이드 파노라마 선루프(LED 룸램프 포함)",
    "price": 115,
    "description": null
  },
  {
    "optionCd": "10003",
    "optionName": "3열 시트 (7인승) + 리어에어컨 (3열) + 2열 시트리모트 폴딩 + 소화기 + USB 충전단자",
    "price": 65,
    "description": null
  },
  {
    "optionCd": "10004",
    "optionName": "스타일 UP",
    "price": 95,
    "description": "FULL LED 헤드램프, LED 포그램프, 19인치 크롬 스퍼터링 알로이 휠 & 타이어\n※ 프레스티지, 노블레스 기본적용"
  }
]
```

**필드 설명:**
| 필드 | 타입 | 설명 |
|------|------|------|
| `optionCd` | string | 옵션 코드 (5자리) |
| `optionName` | string | 옵션명 (한글) |
| `price` | number | 신차 옵션 가격 (만원 단위) |
| `description` | string \| null | 옵션 상세 설명 |

**참고**: 이 API는 **신차 구매 시 선택한 옵션**만 반환합니다.
기본 장착 옵션은 `__PRELOADED_STATE__`의 `cars.base.options.standard[]`에서 확인 가능합니다.

---

### 2. 🔥 성능점검/성능기록부 (가장 중요!)
```
GET https://api.encar.com/v1/readside/inspection/vehicle/{vehicleId}
```

**응답 구조:**
```json
{
  "vehicleId": 41294903,
  "formats": ["TABLE"],
  
  // ========== 1. 기본 정보 (master) ==========
  "master": {
    "supplyNum": "25121910058",
    "accdient": true,             // 🔥 사고이력 여부
    "simpleRepair": true,         // 단순수리 여부
    "registrationDate": "2026-01-07T10:34:18",
    
    "detail": {
      "recordNo": "2025162733",   // 성능기록부 번호
      "modelYear": "2017",
      "firstRegistrationDate": "20171219",
      "validityStartDate": "20240120",
      "validityEndDate": "20260119",
      
      "vin": "KNAPG81ADJA425096",  // 🔥 차대번호!
      "motorType": "D4HA",         // 엔진형식
      "mileage": 173806,           // 주행거리
      
      "transmissionType": {"code": "001", "title": "오토"},
      "guarantyType": {"code": "2", "title": "보험사보증"},
      "boardStateType": {"code": "1", "title": "양호"},
      "colorType": {"code": "1", "title": "무채색"},
      "carStateType": {"code": "1", "title": "양호"},
      
      "tuning": false,             // 튜닝 여부
      "tuningStateTypes": [],
      "seriousTypes": [],          // 🔥 특별이력 (침수 등)
      "usageChangeTypes": [],      // 🔥 용도변경
      "waterlog": false,           // 🔥 침수 여부
      
      "recall": true,              // 리콜 대상
      "recallFullFillTypes": [{"code": "1", "title": "이행"}],
      
      "inspName": "엠파크오토서비스(주) 박용민",  // 점검자
      "noticeName": "주식회사 시우자동차2",       // 고지자
      "issueDate": "20251219",
      
      "engineCheck": "Y",
      "trnsCheck": "Y"
    }
  },
  
  // ========== 2. 내부 점검 항목 (inners) ==========
  "inners": [
    {
      "type": {"code": "S00", "title": "자기진단"},
      "children": [
        {"type": {"title": "원동기"}, "statusType": {"title": "양호"}},
        {"type": {"title": "변속기"}, "statusType": {"title": "양호"}}
      ]
    },
    {
      "type": {"code": "S01", "title": "원동기"},
      "children": [
        {"type": {"title": "작동상태(공회전)"}, "statusType": {"title": "양호"}},
        {"type": {"title": "오일누유"}, "children": [
          {"type": {"title": "실린더 커버"}, "statusType": {"title": "없음"}},
          {"type": {"title": "실린더 헤드/개스킷"}, "statusType": {"title": "없음"}},
          {"type": {"title": "실린더 블록/오일팬"}, "statusType": {"title": "없음"}}
        ]},
        {"type": {"title": "오일 유량"}, "statusType": {"title": "적정"}},
        {"type": {"title": "냉각수누수"}, "children": [
          {"type": {"title": "워터펌프"}, "statusType": {"title": "없음"}},
          {"type": {"title": "라디에이터"}, "statusType": {"title": "없음"}}
        ]}
      ]
    },
    // S02: 변속기, S03: 동력전달, S04: 조향, S05: 제동, S06: 전기, S07: 연료
  ],
  
  // ========== 3. 외판 부품 상태 (outers) - 🔥 핵심! ==========
  "outers": [
    {
      "type": {"code": "P034", "title": "리어 도어(우)"},
      "statusTypes": [{"code": "X", "title": "교환(교체)"}],
      "attributes": ["RANK_ONE"]    // 1랭크 외판
    },
    {
      "type": {"code": "P022", "title": "프론트 휀더(우)"},
      "statusTypes": [{"code": "X", "title": "교환(교체)"}],
      "attributes": ["RANK_ONE"]
    },
    {
      "type": {"code": "P062", "title": "쿼터 패널(우)"},
      "statusTypes": [{"code": "X", "title": "교환(교체)"}],
      "attributes": ["RANK_TWO"]    // 2랭크 골격
    }
  ],
  
  // ========== 4. 기타 항목 (etcs) ==========
  "etcs": [
    {
      "type": {"title": "수리필요"},
      "children": [
        {"type": {"title": "외장"}, "exists": null},
        {"type": {"title": "내장"}, "exists": null},
        {"type": {"title": "휠"}, "statusItemTypes": ["운전석 전", "운전석 후", ...]},
        {"type": {"title": "타이어"}, "statusItemTypes": ["운전석 전", ...]}
      ]
    },
    {
      "type": {"title": "기본품목"},
      "children": [
        {"type": {"title": "보유상태"}, "statusItemTypes": ["사용설명서", "안전삼각대", "잭", "스패너"]}
      ]
    }
  ]
}
```

**외판 상태 코드:**
| 코드 | 의미 | 설명 |
|------|------|------|
| `X` | 교환(교체) | 부품 교환됨 |
| `W` | 판금/용접 | 판금 또는 용접 수리 |
| `C` | 부식 | 부식 발생 |
| `A` | 흠집 | 스크래치 |
| `U` | 요철 | 찌그러짐 |
| `T` | 손상 | 손상됨 |

**외판 랭크 시스템:**
| 랭크 | 부품 | 의미 |
|------|------|------|
| `RANK_ONE` | 후드, 휀더, 도어, 트렁크 | 교체 가능한 외판 |
| `RANK_TWO` | 루프, 쿼터패널, 사이드실 | 용접 부착 외판 (사고차 구분) |
| `RANK_A~C` | 프레임, 필러, 플로어 | 주요 골격 (중대사고 구분) |

### ⚠️ 이미지 기반 성능기록부 케이스

일부 차량은 성능기록부가 **이미지 형식**으로만 제공됩니다.

**구분 방법:**
```json
// 테이블 형식 (구조화된 데이터)
{"formats": ["TABLE"], "inners": [...], "outers": [...]}

// 이미지 형식 (OCR 필요)
{"formats": ["IMAGE"], "inners": [], "outers": [], "images": [...]}
```

**이미지 형식 응답 예시:**
```json
{
  "vehicleId": 41016129,
  "formats": ["IMAGE"],        // 🔥 핵심! "TABLE"이 아닌 "IMAGE"
  "master": {
    "supplyNum": "20251121302636",
    "accdient": true,          // 사고 여부는 여전히 확인 가능
    "simpleRepair": true,
    "detail": null             // ⚠️ 상세 정보 없음
  },
  "inners": [],                // ⚠️ 비어있음
  "outers": [],                // ⚠️ 비어있음
  "images": [
    {
      "path": "/carsdata/cars/inspection/41016129_photoPerform1.jpg",
      "type": "I1",
      "title": "자동차 기본정보&종합상태\n사고 교환 수리 등 이력"
    },
    {
      "path": "/carsdata/cars/inspection/41016129_photoPerform2.jpg",
      "type": "I2",
      "title": "자동차 세부상태"
    }
  ]
}
```

**이미지 URL 구성:**
```
https://ci.encar.com/carsdata/cars/inspection/{vehicleId}_photoPerform1.jpg
https://ci.encar.com/carsdata/cars/inspection/{vehicleId}_photoPerform2.jpg
```

**이미지 기반 성능기록부 처리 방법:**
1. **OCR 활용**: 이미지에서 텍스트 추출 (Tesseract, Google Vision API 등)
2. **기본 정보만 활용**: `master.accdient`, `master.simpleRepair`로 사고/수리 여부 확인
3. **보험이력 API 대체**: `/record/vehicle/{id}/open` API로 사고 내역 확인

---

### 3. 딜러/판매자 정보
```
GET https://api.encar.com/v1/readside/user/{userId}
```
**응답:**
```json
{
  "userId": "tjqz02",
  "userType": "DEALER",
  "userName": "이관섭",
  "companyList": [{
    "companyName": "주식회사 시우자동차2",
    "brn": "830-81-02581",
    "address": {"sido": "인천", "address": "인천 서구 염곡로 52"}
  }],
  "salesStatus": {
    "currentlyOnSales": 20,
    "totalSales": 313,
    "recentYearSales": 172
  }
}
```

---

### 4. 클린엔카 상태
```
GET https://api.encar.com/v1/readside/clean-encar/vehicle/{vehicleId}
```
**응답:**
```json
{"vehicleId": 41294903, "cleaned": true}
```

---

### 5. 조회수 증가 (PUT)
```
PUT https://api.encar.com/legacy/usedcar/sale/car/viewcount/{vehicleId}
```

---

### 6. 광고 지표 (POST)
```
POST https://api.encar.com/v1/readside/nonstandard/indicator/advertisement
```
**요청 바디:**
```json
{
  "advType": "",
  "channel": "WWW",
  "fromPage": "etc",
  "vehicleId": 41294903,
  "vehicleType": "NATIVE_CAR"
}
```

---

### 7. 🔥 보험이력 열람 정보 (핵심 API!)
```
GET https://api.encar.com/v1/readside/record/vehicle/{vehicleId}/open?vehicleNo={차량번호URL인코딩}
```

**응답 구조:**
```json
{
  "openData": true,
  "regDate": "2026-01-07T10:11:52.639956",
  "carNo": "06루8748",
  "year": "2018",
  "maker": "기아",
  "fuel": "디젤",
  "carShape": "SUV 5도어",
  "displacement": "1995",
  "firstDate": "2017-12-19",
  
  // 🔥 핵심 사고 정보
  "myAccidentCnt": 3,           // 내차 피해 횟수
  "otherAccidentCnt": 2,        // 타차 가해 횟수
  "accidentCnt": 5,             // 전체 사고 횟수
  "myAccidentCost": 8600348,    // 내차 피해 총액 (원)
  "otherAccidentCost": 3945748, // 타차 가해 총액 (원)
  
  // 🔥 핵심 이력 정보
  "ownerChangeCnt": 1,          // 소유자 변경 횟수
  "totalLossCnt": 0,            // 전손 처리 횟수
  "floodTotalLossCnt": 0,       // 침수 전손 횟수
  "floodPartLossCnt": null,     // 침수 분손 횟수
  "floodDate": null,            // 침수 일자
  "robberCnt": 0,               // 도난 횟수
  "robberDate": null,           // 도난 일자
  
  // 용도/사용 정보
  "government": 0,              // 관용차 여부
  "business": 0,                // 영업용 여부
  "loan": 0,                    // 리스/렌트 여부
  "carNoChangeCnt": 0,          // 번호판 변경 횟수
  
  // 상세 사고 내역
  "accidents": [
    {
      "type": "1",              // 1:내차피해, 2:타차가해, 3:자차
      "date": "2023-10-21",
      "insuranceBenefit": 1352000,
      "partCost": 2128771,      // 부품비
      "laborCost": 1137300,     // 공임비
      "paintingCost": 605519    // 도장비
    }
  ],
  
  // 소유자 변경 이력
  "ownerChanges": ["2025-12-19"],
  
  // 번호판 변경 이력
  "carInfoChanges": [
    {"date": "2017-12-19", "carNo": "06루XXXX"}
  ]
}
```

**이 API의 장점:**
- ✅ HTML 파싱 불필요 (완벽한 JSON)
- ✅ 침수/도난/전손 여부 즉시 확인
- ✅ 사고별 수리비 내역 (부품/공임/도장 분리)
- ✅ 소유자 변경 이력 포함

---

## 📊 기존 방식 vs API 직접 호출

| 항목 | 기존 (HTML 파싱) | API 직접 호출 |
|------|-----------------|--------------|
| 성능점검 | HTML 테이블 파싱 | ✅ JSON 구조화 |
| 옵션 | JavaScript 파싱 | ✅ 배열로 반환 |
| 딜러 정보 | 페이지에서 추출 | ✅ 상세 정보 |
| 인증 | 불필요 | 불필요 |
| 속도 | 느림 | ✅ 빠름 |

---

## 🚀 다음 단계

1. `api.encar.com/v1/readside/inspection/vehicle/{id}` API를 크롤러에 통합
2. 성능점검 데이터를 JSON으로 직접 수신 (HTML 파싱 불필요)
3. 딜러 정보 API 추가하여 판매자 신뢰도 분석
