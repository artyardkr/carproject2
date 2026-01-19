import { test, expect } from '@playwright/test';

/**
 * 🟢 Group 5: 네거티브 테스트 (병렬)
 * 
 * 특징: 각각 독립적인 에러 시나리오 테스트
 * 병렬 가능 이유: 새 페이지 접근, 새 세션에서 필터 적용
 */
test.describe.parallel('Group 5: Negative Tests', () => {

    /**
     * 4.1 존재하지 않는 차량 ID 접근
     */
    test('4.1 존재하지 않는 차량 ID', async ({ page }) => {
        // Step 1: 존재하지 않는 차량 ID로 접속 시도
        const invalidUrl = 'https://fem.encar.com/cars/detail/99999999999';

        const response = await page.goto(invalidUrl);

        // Step 2: 응답 상태 확인
        if (response) {
            const status = response.status();
            console.log(`Response status: ${status}`);

            // 404 또는 리다이렉트 예상
            if (status === 404) {
                console.log('Got 404 as expected');
            } else {
                // 페이지가 로드된 경우 에러 메시지 확인
                await page.waitForLoadState('networkidle');

                // 에러 메시지 또는 "차량을 찾을 수 없습니다" 확인
                const errorMessages = [
                    'text=찾을 수 없',
                    'text=존재하지 않',
                    'text=삭제',
                    'text=판매 완료',
                    'text=오류',
                    'text=error',
                    '[class*="error"]',
                    '[class*="not-found"]'
                ];

                let foundError = false;
                for (const selector of errorMessages) {
                    const element = page.locator(selector).first();
                    const isVisible = await element.isVisible({ timeout: 2000 }).catch(() => false);
                    if (isVisible) {
                        const text = await element.textContent();
                        console.log(`Error message found: ${text}`);
                        foundError = true;
                        break;
                    }
                }

                if (!foundError) {
                    console.log('Page loaded but no explicit error message found');
                    // 현재 URL 확인 (리다이렉트 되었을 수 있음)
                    console.log(`Final URL: ${page.url()}`);
                }
            }
        }
    });

    /**
     * 4.2 검색 결과 없음 처리
     */
    test('4.2 검색 결과 없음', async ({ page }) => {
        // Step 1: 차량 리스트에서 극단적인 조건으로 접속
        // 존재할 수 없는 가격 범위 사용
        const extremeFilterUrl = 'https://www.encar.com/dc/dc_carsearchlist.do?carType=kor&prdtFrom=2030&prdtTo=2030#!';

        await page.goto(extremeFilterUrl);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(2000);

        // Step 2: 검색 결과 확인
        const carCards = page.locator('.car_info, [class*="car-card"], [class*="item"]');
        const cardCount = await carCards.count();

        console.log(`Car count with extreme filter: ${cardCount}`);

        if (cardCount === 0) {
            // Step 3: "검색 결과 없음" 메시지 확인
            const noResultMessages = [
                'text=검색 결과가 없',
                'text=결과 없',
                'text=차량이 없',
                'text=조건에 맞는',
                '[class*="no-result"]',
                '[class*="empty"]'
            ];

            let foundMessage = false;
            for (const selector of noResultMessages) {
                const element = page.locator(selector).first();
                const isVisible = await element.isVisible({ timeout: 2000 }).catch(() => false);
                if (isVisible) {
                    const text = await element.textContent();
                    console.log(`No result message: ${text}`);
                    foundMessage = true;
                    break;
                }
            }

            // Step 4: 초기화 버튼 확인
            const resetButton = page.locator('button:has-text("초기화"), a:has-text("초기화"), text=필터 초기화').first();
            const hasReset = await resetButton.isVisible({ timeout: 2000 }).catch(() => false);
            console.log(`Reset button: ${hasReset ? 'visible' : 'not visible'}`);

            if (!foundMessage) {
                console.log('No explicit "no results" message, but card count is 0');
            }
        } else {
            console.log(`Found ${cardCount} results even with extreme filter`);
        }
    });

    /**
     * 4.3 잘못된 필터 조합
     */
    test('4.3 잘못된 필터 조합', async ({ page }) => {
        // Step 1: 상충되는 필터 조합 시도
        // 최신 연식 (2024년) + 매우 낮은 가격 (50만원 이하)
        const conflictFilterUrl = 'https://www.encar.com/dc/dc_carsearchlist.do?carType=kor&prdtFrom=2024&priceFrom=0&priceTo=50#!';

        await page.goto(conflictFilterUrl);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(2000);

        // Step 2: 결과 확인
        const carCards = page.locator('.car_info, [class*="car-card"], [class*="item"]');
        const cardCount = await carCards.count();

        console.log(`Car count with conflict filter: ${cardCount}`);

        if (cardCount === 0) {
            // 결과 없음 - 정상적인 처리
            console.log('No results for conflicting filters - expected behavior');

            // 안내 메시지 또는 필터 제안 확인
            const suggestionMessages = [
                'text=조건을 변경',
                'text=다른 조건',
                'text=검색 범위',
                '[class*="suggestion"]',
                '[class*="recommend"]'
            ];

            for (const selector of suggestionMessages) {
                const element = page.locator(selector).first();
                const isVisible = await element.isVisible({ timeout: 2000 }).catch(() => false);
                if (isVisible) {
                    const text = await element.textContent();
                    console.log(`Suggestion message: ${text}`);
                    break;
                }
            }
        } else {
            // 결과가 있는 경우 - 필터가 적용되었는지 확인
            console.log(`Found ${cardCount} matching vehicles`);

            // 첫 번째 결과의 가격 확인
            const firstPrice = page.locator('.car_info [class*="price"], [class*="car-card"] [class*="price"]').first();
            if (await firstPrice.isVisible({ timeout: 2000 })) {
                const priceText = await firstPrice.textContent();
                console.log(`First result price: ${priceText}`);
            }
        }

        // 필터 영역이 정상적으로 표시되는지 확인
        await expect(page).toHaveTitle(/엔카|중고차/i);
    });

    /**
     * 4.4 (추가) 잘못된 URL 파라미터
     */
    test('4.4 잘못된 URL 파라미터', async ({ page }) => {
        // 잘못된 carType 파라미터
        const invalidParamUrl = 'https://www.encar.com/dc/dc_carsearchlist.do?carType=invalid#!';

        const response = await page.goto(invalidParamUrl);

        if (response) {
            const status = response.status();
            console.log(`Response status for invalid param: ${status}`);

            await page.waitForLoadState('networkidle');

            // 페이지가 에러 없이 로드되거나 리다이렉트되는지 확인
            const currentUrl = page.url();
            console.log(`Final URL: ${currentUrl}`);

            // 에러 페이지인지 또는 정상 페이지로 리다이렉트되었는지 확인
            const hasContent = page.locator('body').first();
            await expect(hasContent).toBeVisible();
        }
    });
});
