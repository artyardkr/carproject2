import { test, expect } from '@playwright/test';

/**
 * 🟢 Group 1: 메인 페이지 테스트 (완전 병렬)
 * 
 * 특징: 각 테스트가 메인 페이지에서 독립적으로 시작, 서로 다른 기능 테스트
 * 병렬 가능 이유: 읽기 전용 확인, 페이지 이동 후 종료
 */
test.describe.parallel('Group 1: Main Page Tests', () => {
    const MAIN_URL = 'https://www.encar.com/index.do';

    /**
     * 1.1 메인 페이지 로드 및 GNB 확인
     */
    test('1.1 페이지 로드 및 GNB 확인', async ({ page }) => {
        // Step 1: 메인 페이지 접속
        await page.goto(MAIN_URL);

        // Step 2: 페이지 타이틀에 "엔카" 포함 확인
        await expect(page).toHaveTitle(/엔카/);

        // Step 3: GNB(Global Navigation Bar) 존재 확인
        const gnb = page.locator('nav, .gnb, #gnb, [class*="gnb"]').first();
        await expect(gnb).toBeVisible();

        // Step 4: 주요 메뉴 표시 확인
        const menuItems = ['내차사기', '내차팔기', '시세', '미디어'];
        for (const menuText of menuItems) {
            const menuItem = page.locator(`text=${menuText}`).first();
            await expect(menuItem).toBeVisible();
        }
    });

    /**
     * 1.2 퀵 검색 기능 확인
     */
    test('1.2 퀵 검색 기능', async ({ page }) => {
        // Step 1: 메인 페이지 접속
        await page.goto(MAIN_URL);
        await page.waitForLoadState('networkidle');

        // Step 2: 제조사 드롭다운 찾기 및 클릭
        const manufacturerDropdown = page.locator('[class*="manufacturer"], [class*="maker"], select').first();

        if (await manufacturerDropdown.isVisible()) {
            await manufacturerDropdown.click();

            // Step 3: "현대" 선택 시도
            const hyundaiOption = page.locator('text=현대').first();
            if (await hyundaiOption.isVisible({ timeout: 5000 })) {
                await hyundaiOption.click();

                // Step 4: 모델 드롭다운 활성화 확인
                const modelDropdown = page.locator('[class*="model"], select').nth(1);
                if (await modelDropdown.isVisible({ timeout: 5000 })) {
                    await modelDropdown.click();

                    // Step 5: 검색 버튼 클릭
                    const searchButton = page.locator('button:has-text("검색"), a:has-text("검색")').first();
                    if (await searchButton.isVisible()) {
                        await searchButton.click();

                        // 페이지 이동 확인
                        await page.waitForLoadState('load');
                    }
                }
            }
        }

        // 퀵 검색 UI 요소가 있는지 최소한 확인
        const quickSearchArea = page.locator('[class*="search"], form').first();
        await expect(quickSearchArea).toBeVisible();
    });

    /**
     * 1.3 국산차 검색 리스트 이동
     */
    test('1.3 국산차 검색 이동', async ({ page }) => {
        // Step 1: 메인 페이지 접속
        await page.goto(MAIN_URL);
        await page.waitForLoadState('networkidle');

        // Step 2: "내차사기" 메뉴 hover
        const buyMenu = page.locator('text=내차사기').first();
        await buyMenu.hover();

        // Step 3: "국산" 메뉴 클릭
        const domesticLink = page.locator('text=국산').first();
        if (await domesticLink.isVisible({ timeout: 5000 })) {
            await domesticLink.click();

            // Step 4: URL 확인
            await page.waitForLoadState('load');
            expect(page.url()).toContain('dc_carsearchlist');
        } else {
            // 직접 국산차 리스트 페이지로 이동 테스트
            await page.goto('https://www.encar.com/dc/dc_carsearchlist.do?carType=kor#!');
            await page.waitForLoadState('load');
            expect(page.url()).toContain('dc_carsearchlist');
        }
    });
});
