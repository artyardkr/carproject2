import { defineConfig, devices } from '@playwright/test';

/**
 * Encar 웹사이트 E2E 테스트 설정
 * @see https://playwright.dev/docs/test-configuration
 */
export default defineConfig({
    testDir: './tests',

    /* 테스트 타임아웃 설정 */
    timeout: 30000,
    expect: {
        timeout: 10000,
    },

    /* 병렬 실행 설정 */
    fullyParallel: true,
    workers: 5, // 5개 그룹에 맞춰 워커 수 설정

    /* 리포터 설정 */
    reporter: [
        ['html', { outputFolder: 'playwright-report' }],
        ['list'],
    ],

    /* 전역 설정 */
    use: {
        baseURL: 'https://www.encar.com',

        /* 트레이스 및 스크린샷 */
        trace: 'on-first-retry',
        screenshot: 'only-on-failure',
        video: 'retain-on-failure',

        /* 브라우저 설정 */
        headless: true,
        viewport: { width: 1280, height: 720 },
        actionTimeout: 15000,
        navigationTimeout: 30000,

        /* 로케일 설정 */
        locale: 'ko-KR',
        timezoneId: 'Asia/Seoul',
    },

    /* 프로젝트별 설정 */
    projects: [
        {
            name: 'chromium',
            use: { ...devices['Desktop Chrome'] },
        },
        {
            name: 'firefox',
            use: { ...devices['Desktop Firefox'] },
        },
        {
            name: 'webkit',
            use: { ...devices['Desktop Safari'] },
        },
        {
            name: 'mobile-chrome',
            use: { ...devices['Pixel 5'] },
        },
        {
            name: 'mobile-safari',
            use: { ...devices['iPhone 12'] },
        },
    ],
});
