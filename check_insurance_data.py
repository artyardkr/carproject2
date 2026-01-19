import asyncio
import json
from playwright.async_api import async_playwright

async def main():
    car_id = '41016129'
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # 1. 보험이력 API 직접 호출
        print('=== 1. API: /record/vehicle/{id}/open ===')
        api_url = f'https://api.encar.com/v1/readside/record/vehicle/{car_id}/open?vehicleNo=19%EC%86%8C7862'
        response = await page.goto(api_url)
        api_data = await response.json()
        print(json.dumps(api_data, ensure_ascii=False, indent=2)[:2500])
        
        print('\n\n=== 2. 보험이력 페이지 __NEXT_DATA__ ===')
        await page.goto(f'https://car.encar.com/history?carId={car_id}', wait_until='networkidle')
        await asyncio.sleep(2)
        
        next_data = await page.evaluate('''
            () => {
                const el = document.querySelector("script#__NEXT_DATA__");
                if (!el) return null;
                const data = JSON.parse(el.textContent);
                const uiData = data.props?.pageProps?.uiData || {};
                return {
                    total: uiData.total,
                    summary: uiData.summary,
                    timeline: uiData.timeline || [],
                    insurance_item: uiData.item?.insurance || []
                };
            }
        ''')
        if next_data:
            print(json.dumps(next_data, ensure_ascii=False, indent=2)[:4000])
        else:
            print('로그인 필요 또는 데이터 없음')
        
        await browser.close()

asyncio.run(main())
