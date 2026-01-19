# 엔카 데이터 유지보수 전략 (Data Maintenance Strategy)

엔카와 같은 중고차 사이트는 매물이 실시간으로 등록되고 판매(삭제)됩니다. 따라서 "사라진 목록"을 직접 제공하는 API는 존재하지 않으며, **주기적인 크롤링과 데이터 비교(Diff)**를 통해 이를 추적해야 합니다.

## 1. 기본 원리: 스냅샷 비교 (Snapshot Comparison)

가장 확실한 방법은 **어제 수집한 데이터(Old)**와 **오늘 수집한 데이터(New)**를 비교하는 것입니다.

### 로직
1.  **T1 (어제)**: 전체 데이터를 크롤링하여 `encar_20231129.csv` 저장
2.  **T2 (오늘)**: 전체 데이터를 크롤링하여 `encar_20231130.csv` 저장
3.  **비교 (Diff)**:
    *   **판매된 차량 (Sold)**: T1에는 있는데 T2에는 없는 `Id`
    *   **신규 차량 (New)**: T2에는 있는데 T1에는 없는 `Id`
    *   **가격 변동 (Modified)**: T1, T2 모두 있지만 `Price`가 다른 `Id`

## 2. 구현 시나리오

### A. 전체 크롤링 방식 (가장 정확함)
매일 밤 전체 데이터(약 12만 건)를 크롤링하여 비교합니다.
*   **장점**: 데이터 정확도 100%.
*   **단점**: 시간이 오래 걸림 (약 1~2시간).

### B. 증분 크롤링 방식 (빠름)
`ModifiedDate`(수정일) 정렬을 이용하여, 마지막 크롤링 이후에 등록/수정된 차량만 가져옵니다.
*   **신규 차량**: 쉽게 파악 가능.
*   **판매된 차량**: 파악 불가능 (사라진 건지 알 수 없음).
*   **결론**: 판매된 차량을 파악하려면 **전체 크롤링**이 필수입니다.

## 3. 추천 워크플로우

1.  **매일 1회 전체 크롤링 실행**
    ```bash
    python3 encar_crawler.py # max_pages=-1 설정
    ```
    파일명에 날짜를 붙여 저장 (예: `encar_results_20251129.csv`)

2.  **비교 스크립트 실행**
    두 CSV 파일을 비교하여 `sold_cars.csv`와 `new_cars.csv`를 생성하는 파이썬 스크립트를 사용합니다.

    ```python
    # 비교 로직 예시 (Pandas)
    old_df = pd.read_csv('encar_results_yesterday.csv')
    new_df = pd.read_csv('encar_results_today.csv')

    # 판매된 차량 (Old - New)
    sold_ids = set(old_df['Id']) - set(new_df['Id'])
    sold_cars = old_df[old_df['Id'].isin(sold_ids)]

    # 신규 차량 (New - Old)
    new_ids = set(new_df['Id']) - set(old_df['Id'])
    new_cars = new_df[new_df['Id'].isin(new_ids)]
    ```

## 4. 결론
엔카 API에는 "삭제된 매물"을 조회하는 기능이 없습니다 (`Hidden.Y` 옵션이 있지만 정확하지 않음). 따라서 **주기적으로 전체 데이터를 수집하고 이전 데이터와 비교**하는 것이 유일하고 정확한 방법입니다.
