사이트를 살펴본 결과, 엔카의 국산·수입차 검색 화면(dc_carsearchlist.do)은 단순한 HTML 테이블이 아니라 자바스크립트로 데이터를 비동기 로드하는 구조입니다. 화면을 열 때 주소 뒤의 #!{...} 부분에 검색조건이 JSON 형식으로 들어가며, 스크립트는 이 정보를 바탕으로 내부 API를 호출해 결과를 가져옵니다.
중요한 구성 요소는 다음과 같습니다:
요소	설명	관련 코드/근거
RYVUSS API 베이스 엔드포인트	검색결과와 내비게이션 데이터를 가져오는 모든 API는 https://api.encar.com 도메인을 사용한다
encar.com
.	commons.js에서 RYVUSS_BASE_END_POINT 값으로 선언
encar.com
검색 API 엔드포인트	search.main.car.dc.js에는 일반매물과 우대·사진매물에 사용하는 엔드포인트가 정의돼 있다. 일반매물과 네비게이션은 /search/car/list/general, 우대등록/사진우대 매물은 /search/car/list/premium를 사용한다
encar.com
.	
기본 쿼리 예	국산차 전체를 조회하는 기본 쿼리는 (And.Hidden.N._.CarType.Y.)이다. 스크립트에서는 requestRyvussDefaultQuery 값으로 이 쿼리를 사용한다
encar.com
.	
매물 조회 요청형식	데이터를 요청할 때는 RyvussClient가 GET 요청을 보낸다. 파라미터는 count=true, q=검색식 외에 `sr=	정렬기준
내비게이션(필터메뉴) 요청	필터 옵션이나 전체 매물 수를 가져올 때는 `inav=	Metadata
크롤링 접근방법
검색식 정의:
검색조건은 (And.Hidden.N._.CarType.Y.)처럼 괄호·And·Or·_ 등을 이용해 조합합니다. Hidden.N은 숨김매물 제외, CarType.Y는 국산/수입차 통합을 의미합니다. 제조사·모델을 지정하려면 C.Manufacturer.현대. 와 같이 추가하고 여러 제조사를 OR로 묶을 수 있습니다(예: (Or.Manufacturer.기아._.Manufacturer.현대.)).
API 호출:
브라우저에서 스크립트가 사용하는 API를 직접 호출할 수 있습니다. 기본 형태는 다음과 같습니다.
https://api.encar.com/search/car/list/general?count=true&q=(And.Hidden.N._.CarType.Y.)&sr=|ModifiedDate|0|20
count=true는 총 매물 수를 함께 요청합니다.
q= 뒤에는 위에서 만든 검색식을 넣습니다.
sr= 뒤에는 |정렬기준|offset|limit을 지정합니다. 정렬 기준은 ModifiedDate(최근 등록), LowPrice, HighPrice, LowMileage, HighMileage 등으로 설정할 수 있습니다.
네비게이션 정보(필터 메뉴)를 받고 싶다면 inav=|Metadata|Sort 파라미터를 사용합니다.
응답 처리:
응답은 JSON 포맷이며 SearchResults 배열 속에 각 매물 정보가 담겨 있고, Count에는 총 매물 개수, paging에는 커서 기반 페이지네이션 정보가 들어 있습니다
encar.com
.
주의사항:
엔카는 외부 개발자용 공식 API를 공개하지 않으므로 위 API는 내부 서비스용입니다. 브라우저에서 호출할 경우 Referer나 세션 쿠키가 없으면 오류가 날 수 있습니다. 실제 크롤링 시 브라우저 자동화(Selenium 등)나 적절한 헤더 설정이 필요합니다.
robots.txt에서 dc_cardetailview.do 등 일부 페이지를 크롤링하지 못하게 지정하고 있지만 dc_carsearchlist.do와 /search/car/list/...는 명시적 금지 목록에 포함되지 않습니다
encar.com
. 그래도 서비스 약관을 확인하고 과도한 요청을 피해야 합니다.
이처럼 엔카 검색 페이지는 내부적으로 Ryvuss라는 검색 API를 이용하여 데이터를 가져옵니다. api.encar.com의 /search/car/list/general와 /search/car/list/premium 엔드포인트를 적절히 호출하면 JSON 형식의 매물 목록을 받아서 크롤링할 수 있습니다.