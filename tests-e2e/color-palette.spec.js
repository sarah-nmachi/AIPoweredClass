// @ts-check
const { test, expect } = require('@playwright/test');

const APP_URL = 'http://localhost:8765/color-palette.html';

test('color palette generates exactly 5 swatches with valid hex codes', async ({ page }) => {
  await page.goto(APP_URL);

  await page.locator('[data-testid="generate-btn"]').click();

  const swatches = page.locator('[data-testid="color-swatch"]');
  await expect(swatches).toHaveCount(5);

  const count = await swatches.count();
  for (let i = 0; i < count; i++) {
    const swatch = swatches.nth(i);
    await expect(swatch).toBeVisible();
    const hexText = (await swatch.locator('.hex').innerText()).trim();
    expect(hexText).toMatch(/#[0-9A-Fa-f]{6}/);
  }

  await page.screenshot({ path: 'screenshots/test-pass.png', fullPage: true });
});
