"""
엔카 네트워크 트래픽 분석기
Playwright를 사용하여 페이지 로딩 시 발생하는 모든 네트워크 요청을 캡처하고 분석합니다.

분석 항목:
1. Request: method, url, headers, post_data, resourceType
2. Response: status, headers, body (JSON인 경우)
"""

import asyncio
import json
from datetime import datetime
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

class EncarNetworkAnalyzer:
    def __init__(self):
        self.requests = []
        self.api_calls = []  # XHR/fetch만 필터링
        
    async def capture_request(self, request):
        """요청 캡처"""
        req_data = {
            'timestamp': datetime.now().isoformat(),
            'method': request.method,
            'url': request.url,
            'resourceType': request.resource_type,
            'headers': dict(request.headers),
        }
        
        # POST 데이터 캡처
        if request.method == 'POST':
            try:
                req_data['post_data'] = request.post_data
                req_data['post_data_json'] = request.post_data_json
            except:
                pass
        
        # 쿼리 파라미터 파싱
        parsed = urlparse(request.url)
        req_data['query_params'] = parse_qs(parsed.query)
        req_data['path'] = parsed.path
        req_data['host'] = parsed.netloc
        
        self.requests.append(req_data)
        
    async def capture_response(self, response):
        """응답 캡처 - API 호출만 필터링"""
        request = response.request
        
        # XHR/Fetch (API 호출)만 캡처
        if request.resource_type in ['xhr', 'fetch']:
            try:
                body = None
                content_type = response.headers.get('content-type', '')
                
                if 'application/json' in content_type:
                    body = await response.json()
                elif 'text/' in content_type:
                    text = await response.text()
                    body = text[:2000] if len(text) > 2000 else text  # 너무 길면 자르기
                
                api_data = {
                    'timestamp': datetime.now().isoformat(),
                    'method': request.method,
                    'url': request.url,
                    'status': response.status,
                    'status_text': response.status_text,
                    'content_type': content_type,
                    'response_headers': dict(response.headers),
                    'body_preview': body if isinstance(body, dict) else str(body)[:500] if body else None,
                    'body_keys': list(body.keys()) if isinstance(body, dict) else None,
                }
                
                # POST 데이터도 포함
                if request.method == 'POST':
                    api_data['post_data'] = request.post_data
                    try:
                        api_data['post_data_json'] = request.post_data_json
                    except:
                        pass
                
                self.api_calls.append(api_data)
                print(f"  📡 API: {request.method} {request.url[:80]}... → {response.status}")
                
            except Exception as e:
                print(f"  ⚠️ 응답 파싱 실패: {e}")

    async def analyze_page(self, url: str, wait_seconds: int = 5):
        """페이지 로딩 시 네트워크 트래픽 분석"""
        print(f"\n{'='*60}")
        print(f"🔍 네트워크 트래픽 분석: {url}")
        print(f"{'='*60}\n")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()
            
            # 이벤트 리스너 등록
            page.on('request', lambda req: asyncio.create_task(self.capture_request(req)))
            page.on('response', lambda res: asyncio.create_task(self.capture_response(res)))
            
            # 페이지 로드
            print(f"📄 페이지 로딩 중...")
            await page.goto(url, wait_until='networkidle')
            
            # 추가 대기 (동적 로딩 대응)
            print(f"⏳ {wait_seconds}초 대기 (동적 콘텐츠 로딩)...")
            await asyncio.sleep(wait_seconds)
            
            # __NEXT_DATA__ / __PRELOADED_STATE__ 추출
            embedded_data = await page.evaluate('''
                () => {
                    const result = {};
                    
                    // __NEXT_DATA__
                    const nextData = document.querySelector('script#__NEXT_DATA__');
                    if (nextData) {
                        result.nextData = JSON.parse(nextData.textContent);
                    }
                    
                    // __PRELOADED_STATE__
                    const scripts = document.querySelectorAll('script');
                    for (const script of scripts) {
                        if (script.textContent && script.textContent.includes('__PRELOADED_STATE__')) {
                            const match = script.textContent.match(/__PRELOADED_STATE__\\s*=\\s*(\\{.*?\\});/s);
                            if (match) {
                                result.preloadedState = JSON.parse(match[1]);
                                break;
                            }
                        }
                    }
                    
                    return result;
                }
            ''')
            
            await browser.close()
            
        return {
            'url': url,
            'total_requests': len(self.requests),
            'api_calls': self.api_calls,
            'embedded_data': embedded_data,
            'resource_type_summary': self._summarize_resource_types(),
        }
    
    def _summarize_resource_types(self):
        """리소스 타입별 요약"""
        summary = {}
        for req in self.requests:
            rt = req['resourceType']
            if rt not in summary:
                summary[rt] = []
            # 같은 도메인의 요청만 요약
            if 'encar' in req['host']:
                summary[rt].append(req['url'])
        return summary

async def main():
    # 테스트 URL
    car_id = "41294903"
    
    # 1. 차량 상세 페이지 분석
    analyzer1 = EncarNetworkAnalyzer()
    detail_result = await analyzer1.analyze_page(
        f"https://fem.encar.com/cars/detail/{car_id}",
        wait_seconds=3
    )
    
    # 2. 보험이력 페이지 분석
    analyzer2 = EncarNetworkAnalyzer()
    history_result = await analyzer2.analyze_page(
        f"https://car.encar.com/history?carId={car_id}",
        wait_seconds=3
    )
    
    # 결과 저장
    output = {
        'analyzed_at': datetime.now().isoformat(),
        'car_id': car_id,
        'detail_page': {
            'total_requests': detail_result['total_requests'],
            'api_calls_count': len(detail_result['api_calls']),
            'api_calls': detail_result['api_calls'],
            'embedded_data_keys': {
                'preloadedState': list(detail_result['embedded_data'].get('preloadedState', {}).keys()) if detail_result['embedded_data'].get('preloadedState') else None,
            }
        },
        'history_page': {
            'total_requests': history_result['total_requests'],
            'api_calls_count': len(history_result['api_calls']),
            'api_calls': history_result['api_calls'],
            'embedded_data_keys': {
                'nextData_pageProps': list(history_result['embedded_data'].get('nextData', {}).get('props', {}).get('pageProps', {}).keys()) if history_result['embedded_data'].get('nextData') else None,
            }
        }
    }
    
    output_file = f"encar_network_analysis_{car_id}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n{'='*60}")
    print(f"✅ 분석 완료!")
    print(f"{'='*60}")
    print(f"📁 결과 저장: {output_file}")
    print(f"\n📊 요약:")
    print(f"  - 상세 페이지: {detail_result['total_requests']}개 요청, {len(detail_result['api_calls'])}개 API 호출")
    print(f"  - 보험이력: {history_result['total_requests']}개 요청, {len(history_result['api_calls'])}개 API 호출")

if __name__ == "__main__":
    asyncio.run(main())
