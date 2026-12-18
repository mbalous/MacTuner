import { expect, test } from '@playwright/test';

test('production Studio edits a map, supports undo/redo and exports a project', async ({ page }) => {
  const exceptions: string[] = [];
  page.on('pageerror', (error) => exceptions.push(error.message));
  await page.goto('/');
  await expect(page).toHaveTitle(/MacTuner/);
  await page.getByRole('button', { name: 'Overview', exact: true }).click();
  await page.getByRole('button', { name: 'Workspace', exact: true }).click();
  await page.getByRole('button', { name: 'Map Editor', exact: true }).click();
  const cell = page.getByRole('cell').first();
  const original = (await cell.innerText()).trim();
  const value = String(Number(original) + 100);
  await cell.click();
  await page.getByPlaceholder('Value', { exact: true }).fill(value);
  await page.getByRole('button', { name: 'Set', exact: true }).click();
  await expect(cell).not.toHaveText(original);
  const edited = (await cell.innerText()).trim();
  await page.getByRole('button', { name: /^Undo \(/ }).click();
  await expect(cell).toHaveText(original);
  await page.getByRole('button', { name: /^Redo \(/ }).click();
  await expect(cell).toHaveText(edited);

  await page.getByRole('menubar').getByRole('menuitem', { name: 'File', exact: true }).click();
  const download = page.waitForEvent('download');
  await page.getByRole('menu').getByRole('menuitem', { name: /^Save Project/ }).click();
  expect((await download).suggestedFilename()).toMatch(/\.mtproj$/);
  expect(exceptions).toEqual([]);
});
