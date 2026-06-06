// @ts-check
const { test, expect } = require('@playwright/test');

const APP_PATH = '/kanban.html';

/**
 * Set the next window.prompt() return value, then click the add button for the column.
 */
async function addTask(page, column, text) {
  await page.evaluate((value) => {
    window.prompt = () => value;
  }, text);
  await page.locator(`[data-testid="add-${column}"]`).click();
  // Wait until the task is rendered into that column
  await expect(
    page.locator(`[data-testid="column-${column}"] [data-testid="task-card"]`).filter({ hasText: text })
  ).toBeVisible();
}

test.beforeEach(async ({ page }) => {
  await page.goto(APP_PATH);
  await page.evaluate(() => localStorage.removeItem('kanban.tasks.v1'));
  await page.reload();
});

test('Test 1 - Add tasks', async ({ page }) => {
  await addTask(page, 'todo', 'Build login page');

  const todoColumn = page.locator('[data-testid="column-todo"]');
  await expect(todoColumn.locator('[data-testid="task-card"]')).toHaveCount(1);
  await expect(todoColumn).toContainText('Build login page');

  await page.screenshot({ path: 'screenshots/test1-add-task.png', fullPage: true });
});

test('Test 2 - Drag and drop', async ({ page }) => {
  await addTask(page, 'todo', 'Move me');

  const source = page
    .locator('[data-testid="column-todo"] [data-testid="task-card"]')
    .filter({ hasText: 'Move me' });
  const target = page.locator('[data-testid="column-inprogress"]');

  await source.dragTo(target);

  await expect(
    page.locator('[data-testid="column-inprogress"] [data-testid="task-card"]')
      .filter({ hasText: 'Move me' })
  ).toBeVisible();
  await expect(
    page.locator('[data-testid="column-todo"] [data-testid="task-card"]')
  ).toHaveCount(0);

  await page.screenshot({ path: 'screenshots/test2-drag-drop.png', fullPage: true });
});

test('Test 3 - LocalStorage persistence', async ({ page }) => {
  await addTask(page, 'todo', 'Persisted todo');
  await addTask(page, 'done', 'Persisted done');

  await page.reload();

  await expect(
    page.locator('[data-testid="column-todo"] [data-testid="task-card"]')
      .filter({ hasText: 'Persisted todo' })
  ).toBeVisible();
  await expect(
    page.locator('[data-testid="column-done"] [data-testid="task-card"]')
      .filter({ hasText: 'Persisted done' })
  ).toBeVisible();
  await expect(
    page.locator('[data-testid="column-todo"] [data-testid="task-card"]')
  ).toHaveCount(1);
  await expect(
    page.locator('[data-testid="column-done"] [data-testid="task-card"]')
  ).toHaveCount(1);

  await page.screenshot({ path: 'screenshots/test3-persistence.png', fullPage: true });
});

test('Test 4 - Delete task', async ({ page }) => {
  await addTask(page, 'todo', 'Delete me');

  const card = page.locator('[data-testid="column-todo"] [data-testid="task-card"]')
    .filter({ hasText: 'Delete me' });
  await expect(card).toBeVisible();

  await card.locator('.delete-btn').click();

  await expect(page.locator('[data-testid="task-card"]', { hasText: 'Delete me' }))
    .toHaveCount(0);
  await expect(page.locator('[data-testid="task-card"]')).toHaveCount(0);

  await page.screenshot({ path: 'screenshots/test4-delete.png', fullPage: true });
});
