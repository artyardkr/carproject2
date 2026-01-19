"""
엔카 HTML 구조 분석 디버그 스크립트
- 각 페이지의 HTML 구조를 상세히 분석
- 파싱에 필요한 선택자 찾기
"""

import requests
from bs4 import BeautifulSoup
import json
import sys

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}

car_id = sys.argv[1] if len(sys.argv) > 1 else "40566987"

def analyze_page(url, name):
    print(f"\n{'='*60}")
    print(f"[{name}] {url}")
    print('='*60)
    
    try:
        resp = requests.get(url, headers=headers, timeout=30)
        print(f"Status: {resp.status_code}")
        print(f"Content-Length: {len(resp.text)} bytes")
        
        if resp.status_code != 200:
            return
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # 1. Next.js 데이터 확인
        next_data = soup.find('script', id='__NEXT_DATA__')
        if next_data:
            print("\n✅ Next.js 앱 감지!")
            data = json.loads(next_data.string)
            props = data.get('props', {}).get('pageProps', {})
            print(f"pageProps 키: {list(props.keys())}")
            
            # 각 키의 타입과 샘플 출력
            for key, value in props.items():
                if isinstance(value, dict):
                    print(f"  - {key} (dict): {list(value.keys())[:10]}")
                elif isinstance(value, list):
                    print(f"  - {key} (list): {len(value)}개 항목")
                    if value and isinstance(value[0], dict):
                        print(f"      첫 항목 키: {list(value[0].keys())[:5]}")
                else:
                    val_str = str(value)[:100]
                    print(f"  - {key}: {val_str}")
            return
        
        # 2. 일반 HTML 분석
        print("\n📄 일반 HTML 페이지")
        
        # Title
        title = soup.find('title')
        if title:
            print(f"Title: {title.get_text(strip=True)}")
        
        # 모든 클래스 수집
        all_classes = {}
        for tag in soup.find_all(class_=True):
            for cls in tag.get('class', []):
                all_classes[cls] = all_classes.get(cls, 0) + 1
        
        # 빈도순 정렬
        sorted_classes = sorted(all_classes.items(), key=lambda x: -x[1])
        print(f"\n🏷️ 클래스 (상위 30개, 총 {len(all_classes)}개):")
        for cls, count in sorted_classes[:30]:
            print(f"  .{cls} ({count})")
        
        # 테이블 확인
        tables = soup.find_all('table')
        if tables:
            print(f"\n📊 테이블 {len(tables)}개:")
            for i, table in enumerate(tables[:3]):
                rows = table.find_all('tr')
                print(f"  Table {i}: {len(rows)}행")
                if rows:
                    first_row = rows[0].get_text(strip=True)[:100]
                    print(f"    첫 행: {first_row}")
        
        # ul/li 구조 확인
        uls = soup.find_all('ul')
        if uls:
            print(f"\n📋 ul 태그 {len(uls)}개:")
            for i, ul in enumerate(uls[:5]):
                lis = ul.find_all('li')
                ul_class = ul.get('class', ['(no class)'])
                print(f"  ul.{ul_class}: {len(lis)}개 li")
                if lis:
                    first_li = lis[0].get_text(strip=True)[:50]
                    print(f"    첫 li: {first_li}")
        
        # div 구조 (주요 컨테이너)
        main_divs = soup.find_all('div', class_=True)
        div_classes = {}
        for div in main_divs:
            for cls in div.get('class', []):
                if len(cls) > 3:  # 짧은 클래스 제외
                    div_classes[cls] = div_classes.get(cls, 0) + 1
        
        print(f"\n📁 주요 div 클래스:")
        for cls, count in sorted(div_classes.items(), key=lambda x: -x[1])[:20]:
            print(f"  .{cls} ({count})")
        
        # HTML 샘플 저장
        with open(f"debug_{name}_{car_id}.html", 'w', encoding='utf-8') as f:
            f.write(resp.text)
        print(f"\n💾 HTML 저장: debug_{name}_{car_id}.html")
        
    except Exception as e:
        print(f"❌ 에러: {e}")

# 각 페이지 분석
print(f"차량 ID: {car_id}")

# 1. 차량 상세
analyze_page(f"https://fem.encar.com/cars/detail/{car_id}", "detail")

# 2. 옵션 정보
analyze_page(f"https://fem.encar.com/cars/option/{car_id}", "option")

# 3. 성능기록부
analyze_page(f"https://www.encar.com/md/sl/mdsl_regcar.do?method=inspectionViewNew&carid={car_id}", "inspection")

# 4. 보험이력
analyze_page(f"https://car.encar.com/history?carId={car_id}", "insurance")

print("\n" + "="*60)
print("분석 완료! debug_*.html 파일들을 확인하세요.")
print("="*60)