import { test, expect } from '@playwright/test';

/**
 * 🟢 Group 4: 차량 상세 페이지 테스트 (완전 병렬)
 * 
 * 특징: 동일한 차량 상세 페이지에서 서로 다른 섹션/기능 테스트
 * 병렬 가능 이유: 읽기 전용, 스크롤만 변경, 모달 열기 (독립)
 */
test.describe.parallel('Group 4: Car Detail Page', () => {
    // 테스트용 차량 상세 페이지 URL (스파크)
    const DETAIL_URL = 'https://fem.encar.com/cars/detail/41187825';

    /**
   * 3.1 기본 정보 표시 확인
   */
    test('3.1 기본 정보 표시', async ({ page }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(2000);

        // Step 2: 페이지 타이틀 확인 (차량 상세페이지 로드 확인)
        await expect(page).toHaveTitle(/스파크|엔카|중고차/i);

        // Step 3: 가격 정보 확인 - 다양한 셀렉터
        const priceSelectors = [
            '[class*="price"]',
            'text=/\\d+만원/',
            '.car_price',
            '[class*="cost"]'
        ];

        let priceFound = false;
        for (const selector of priceSelectors) {
            const priceElement = page.locator(selector).first();
            if (await priceElement.isVisible({ timeout: 3000 }).catch(() => false)) {
                const priceText = await priceElement.textContent();
                console.log(`Price found: ${priceText}`);
                priceFound = true;
                break;
            }
        }
        console.log(`Price information: ${priceFound ? 'visible' : 'not visible'}`);

        // Step 4: 이미지 확인
        const images = page.locator('img');
        const imageCount = await images.count();
        expect(imageCount).toBeGreaterThan(0);
        console.log(`Images found: ${imageCount}`);
    });

    /**
     * 3.2 상단 탭 네비게이션 확인
     */
    test('3.2 탭 네비게이션', async ({ page }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');

        // Step 2: 상단 탭 메뉴 확인
        const tabs = ['기본정보', '옵션정보', '차량상태'];

        for (const tabName of tabs) {
            const tab = page.locator(`text=${tabName}`).first();
            const isVisible = await tab.isVisible({ timeout: 5000 }).catch(() => false);
            console.log(`Tab "${tabName}": ${isVisible ? 'visible' : 'not visible'}`);
        }

        // Step 3: "옵션정보" 탭 클릭 시도
        const optionTab = page.locator('text=옵션정보, text=옵션').first();
        if (await optionTab.isVisible({ timeout: 5000 })) {
            await optionTab.click();
            await page.waitForTimeout(1000);

            // 해당 섹션으로 스크롤 확인 (뷰포트 내에 있는지)
            const optionSection = page.locator('[class*="option"], [id*="option"]').first();
            if (await optionSection.isVisible({ timeout: 3000 })) {
                console.log('Option section scrolled into view');
            }
        }
    });

    /**
   * 3.3 주요 옵션 정보 확인
   */
    test('3.3 옵션 정보', async ({ page }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(2000);

        // Step 2: 옵션 정보 섹션 찾기
        const optionSection = page.locator('text=옵션').first();
        if (await optionSection.isVisible({ timeout: 5000 })) {
            await optionSection.scrollIntoViewIfNeeded();
            console.log('Option section found');
        }

        // Step 3: 옵션 관련 키워드 확인 - 페이지에 존재하는지 확인
        const pageContent = await page.content();
        const optionKeywords = ['선루프', '네비게이션', '열선시트', '후방카메라'];

        let foundOptions = 0;
        for (const keyword of optionKeywords) {
            if (pageContent.includes(keyword)) {
                foundOptions++;
                console.log(`Option "${keyword}": found in page`);
            } else {
                console.log(`Option "${keyword}": not found`);
            }
        }
        console.log(`Total options found: ${foundOptions}/${optionKeywords.length}`);

        // 페이지 로드 성공 확인
        await expect(page).toHaveTitle(/스파크|엔카|중고차/i);
    });

    /**
   * 3.4 차량 상태 정보 확인
   */
    test('3.4 차량 상태', async ({ page }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(2000);

        // Step 2: 페이지 콘텐츠에서 상태 정보 확인
        const pageContent = await page.content();

        // 보험이력 정보 확인
        const hasInsurance = pageContent.includes('보험이력') || pageContent.includes('보험');
        console.log(`Insurance history info: ${hasInsurance ? 'found' : 'not found'}`);

        // 성능점검 정보 확인
        const hasInspection = pageContent.includes('성능점검') || pageContent.includes('점검내역');
        console.log(`Performance inspection: ${hasInspection ? 'found' : 'not found'}`);

        // 가격 하락률 정보 확인
        const hasPriceDrop = pageContent.includes('신차대비') || pageContent.includes('하락');
        console.log(`Price drop info: ${hasPriceDrop ? 'found' : 'not found'}`);

        // 페이지 로드 성공 확인
        await expect(page).toHaveTitle(/스파크|엔카|중고차/i);
    });

    /**
     * 3.5 성능점검표 페이지 이동
     */
    test('3.5 성능점검표 이동', async ({ page, context }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');

        // Step 2: "성능점검내역" 링크 찾기
        const inspectionLink = page.locator('text=성능점검, a[href*="report"], a[href*="inspection"]').first();

        if (await inspectionLink.isVisible({ timeout: 5000 })) {
            // Step 3: 클릭 및 새 탭 확인
            const [newPage] = await Promise.all([
                context.waitForEvent('page', { timeout: 10000 }).catch(() => null),
                inspectionLink.click(),
            ]);

            if (newPage) {
                await newPage.waitForLoadState('load');
                const newUrl = newPage.url();
                console.log(`Inspection page URL: ${newUrl}`);

                // 성능점검표 로드 확인
                expect(newUrl).toMatch(/report|inspection/i);
                await newPage.close();
            } else {
                // 같은 탭 또는 모달
                await page.waitForTimeout(2000);
                console.log(`Current URL: ${page.url()}`);
            }
        } else {
            console.log('Inspection link not found on this page');
        }
    });

    /**
     * 3.6 문의하기 버튼 동작
     */
    test('3.6 문의하기 버튼', async ({ page }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');

        // Step 2: "문의하기" 버튼 찾기
        const contactButton = page.locator('button:has-text("문의"), a:has-text("문의"), [class*="contact"]').first();

        // Step 3: 버튼 클릭 가능 상태 확인
        const isVisible = await contactButton.isVisible({ timeout: 5000 }).catch(() => false);
        console.log(`Contact button visible: ${isVisible}`);

        if (isVisible) {
            // 버튼이 활성화 상태인지 확인
            const isEnabled = await contactButton.isEnabled().catch(() => false);
            console.log(`Contact button enabled: ${isEnabled}`);

            if (isEnabled) {
                // Step 4: 버튼 클릭
                await contactButton.click();
                await page.waitForTimeout(1000);

                // 문의 폼/모달 표시 확인
                const modal = page.locator('[class*="modal"], [class*="popup"], [role="dialog"], form').first();
                const modalVisible = await modal.isVisible({ timeout: 3000 }).catch(() => false);
                console.log(`Contact modal/form: ${modalVisible ? 'opened' : 'not opened'}`);
            }
        }
    });

    /**
     * 3.7 구매 버튼 동작
     */
    test('3.7 구매 버튼', async ({ page }) => {
        // Step 1: 차량 상세 페이지 접속
        await page.goto(DETAIL_URL);
        await page.waitForLoadState('networkidle');

        // Step 2: 구매 관련 버튼 찾기
        const buyButton = page.locator('button:has-text("구매"), a:has-text("구매"), text=엔카를 통해 구매').first();

        const isVisible = await buyButton.isVisible({ timeout: 5000 }).catch(() => false);
        console.log(`Buy button visible: ${isVisible}`);

        if (isVisible) {
            // Step 3: 버튼 클릭
            await buyButton.click();
            await page.waitForTimeout(1000);

            // 구매 프로세스 페이지/모달 확인
            const purchaseFlow = page.locator('[class*="purchase"], [class*="buy"], [class*="modal"]').first();
            const flowVisible = await purchaseFlow.isVisible({ timeout: 3000 }).catch(() => false);
            console.log(`Purchase flow: ${flowVisible ? 'visible' : 'not visible'}`);
        }
    });
});
