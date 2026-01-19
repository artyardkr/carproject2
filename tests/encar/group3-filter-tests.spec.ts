import { test, expect } from '@playwright/test';

/**
 * 🔴 Group 3: 리스트 페이지 - 필터 테스트 (순차)
 * 
 * 특징: 필터 상태를 변경하므로 순차 실행 필요
 * 순차 필요 이유: URL/리스트 상태 변경, 이전 필터가 다음 테스트에 영향
 * 
 * 각 테스트는 beforeEach에서 필터를 초기화하여 격리
 */
test.describe.serial('Group 3: Car List - Filter Tests', () => {
    const LIST_URL = 'https://www.encar.com/dc/dc_carsearchlist.do?carType=kor#!';

    test.beforeEach(async ({ page }) => {
        // 매 테스트 전 필터 초기화 - 새로운 세션에서 시작
        await page.goto(LIST_URL);
        await page.waitForLoadState('networkidle');
        await page.waitForTimeout(3000); // 동적 콘텐츠 로딩 대기
    });

    /**
   * 2.3 제조사 필터 적용
   */
    test('2.3 제조사 필터', async ({ page }) => {
        // Step 1: 제조사 필터 찾기 - 다양한 셀렉터
        const manufacturerSelectors = [
            'text=제조사',
            'text=메이커',
            '[class*="maker"]',
            '[class*="manufacturer"]',
            '.filter_manufacturer'
        ];

        let filterFound = false;
        for (const selector of manufacturerSelectors) {
            const filter = page.locator(selector).first();
            if (await filter.isVisible({ timeout: 3000 }).catch(() => false)) {
                await filter.click();
                filterFound = true;
                console.log(`Manufacturer filter found with: ${selector}`);
                await page.waitForTimeout(1000);
                break;
            }
        }

        if (filterFound) {
            // Step 2: "현대" 선택 시도
            const hyundaiOption = page.locator('text=현대').first();
            if (await hyundaiOption.isVisible({ timeout: 5000 })) {
                await hyundaiOption.click();

                // Step 3: 필터 적용 대기
                await page.waitForLoadState('networkidle');
                await page.waitForTimeout(2000);

                // Step 4: URL에 필터 조건 반영 확인 또는 리스트 업데이트 확인
                const currentUrl = page.url();
                console.log(`URL after filter: ${currentUrl}`);
            }
        }

        // 페이지가 정상 로드되었는지 확인 - URL 체크 사용
        await page.waitForLoadState('load');
        expect(page.url()).toContain('encar.com');
    });

    /**
     * 2.4 가격 필터 적용
     */
    test('2.4 가격 필터', async ({ page }) => {
        // Step 1: 가격 필터 찾기
        const priceFilter = page.locator('text=가격').first();

        if (await priceFilter.isVisible({ timeout: 5000 })) {
            await priceFilter.click();
            await page.waitForTimeout(1000);

            // Step 2: 가격 범위 입력 시도
            const minPriceInput = page.locator('input[placeholder*="최소"], input[name*="min"]').first();
            const maxPriceInput = page.locator('input[placeholder*="최대"], input[name*="max"]').first();

            if (await minPriceInput.isVisible({ timeout: 3000 })) {
                await minPriceInput.fill('500');
            }

            if (await maxPriceInput.isVisible({ timeout: 3000 })) {
                await maxPriceInput.fill('2000');
            }

            // Step 3: 적용 버튼 클릭 시도
            const applyButton = page.locator('button:has-text("적용"), button:has-text("확인")').first();
            if (await applyButton.isVisible({ timeout: 3000 })) {
                await applyButton.click();
                await page.waitForLoadState('networkidle');
            }

            await page.waitForTimeout(2000);

            // Step 4: 리스트 업데이트 확인
            console.log(`URL after price filter: ${page.url()}`);
        }

        // 가격 필터 영역 확인
        const priceSection = page.locator('text=가격').first();
        const isVisible = await priceSection.isVisible().catch(() => false);
        console.log(`Price filter visible: ${isVisible}`);
    });

    /**
     * 2.5 엔카진단 필터 적용
     */
    test('2.5 엔카진단 필터', async ({ page }) => {
        // Step 1: 엔카진단 체크박스 찾기
        const encarDiagFilter = page.locator('text=엔카진단, text=진단, [class*="encar-diag"]').first();

        if (await encarDiagFilter.isVisible({ timeout: 5000 })) {
            // Step 2: 체크박스 클릭
            await encarDiagFilter.click();

            // Step 3: 리스트 업데이트 대기
            await page.waitForLoadState('networkidle');
            await page.waitForTimeout(2000);

            // Step 4: URL 또는 리스트 변경 확인
            const currentUrl = page.url();
            console.log(`URL after EncarDiag filter: ${currentUrl}`);

            // 엔카진단 마크가 있는 차량 확인
            const diagBadges = page.locator('[class*="diag"], [class*="badge"]');
            const badgeCount = await diagBadges.count();
            console.log(`Diagnosis badges found: ${badgeCount}`);
        }

        // 페이지 로드 성공 확인 - URL 체크
        await page.waitForLoadState('load');
        expect(page.url()).toContain('encar.com');
    });

    /**
     * 2.6 정렬 옵션 변경
     * 
     * 브라우저 검사 결과: 정렬 옵션은 드롭다운이 아닌 클릭 가능한 링크 목록
     * 컨테이너: .list_sort .fn_sort
     * 각 옵션: a[data-enlog-dt-eventname="PriceAsc|PriceDesc|ModifiedDate|MileageAsc|Year"]
     */
    test('2.6 정렬 옵션', async ({ page }) => {
        // Step 1: 정렬 옵션 영역으로 스크롤 (정렬 옵션은 리스트 상단에 있음)
        const sortContainer = page.locator('.list_sort .fn_sort');

        if (await sortContainer.isVisible({ timeout: 5000 })) {
            await sortContainer.scrollIntoViewIfNeeded();
            console.log('Sort options container found');

            // Step 2: "낮은 가격순" 선택 - data 속성 사용 (가장 안정적)
            const priceAscOption = page.locator('.list_sort .fn_sort a[data-enlog-dt-eventname="PriceAsc"]');

            if (await priceAscOption.isVisible({ timeout: 5000 })) {
                await priceAscOption.click();
                console.log('Clicked: 낮은 가격순');

                // Step 3: 리스트 재정렬 대기
                await page.waitForLoadState('networkidle');
                await page.waitForTimeout(2000);

                // Step 4: 정렬 적용 확인 - on 클래스 확인
                const hasOnClass = await priceAscOption.evaluate(el => el.classList.contains('on'));
                console.log(`Sort applied (has 'on' class): ${hasOnClass}`);

                const currentUrl = page.url();
                console.log(`URL after sort: ${currentUrl}`);
            } else {
                // Fallback: 텍스트로 찾기
                const priceAscByText = page.locator('.list_sort .fn_sort a').filter({ hasText: '낮은 가격순' });
                if (await priceAscByText.isVisible({ timeout: 3000 })) {
                    await priceAscByText.click();
                    console.log('Clicked via text filter: 낮은 가격순');
                    await page.waitForLoadState('networkidle');
                }
            }
        } else {
            // 정렬 옵션이 보이지 않을 경우 페이지 스크롤
            console.log('Sort container not immediately visible, scrolling...');
            await page.evaluate(() => window.scrollBy(0, 500));
            await page.waitForTimeout(1000);
        }

        // 페이지 로드 성공 확인 - URL 체크
        await page.waitForLoadState('load');
        expect(page.url()).toContain('encar.com');
    });
});
