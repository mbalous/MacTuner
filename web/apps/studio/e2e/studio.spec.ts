import { expect, test } from '@playwright/test';

test('production Studio starts, opens the workspace and exports a project', async ({ page }) => {
  const exceptions: string[] = [];
  page.on('pageerror', (error) => exceptions.push(error.message));
  await page.goto('/');
  await expect(page).toHaveTitle(/MacTuner/);
  await page.getByRole('button', { name: 'Overview', exact: true }).click();
  await page.getByRole('button', { name: 'Workspace', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Map Editor', exact: true })).toBeVisible();
  await page.getByRole('menubar').getByRole('menuitem', { name: 'File', exact: true }).click();
  const download = page.waitForEvent('download');
  await page.getByRole('menu').getByRole('menuitem', { name: /^Save Project/ }).click();
  expect((await download).suggestedFilename()).toMatch(/\.mtproj$/);
  expect(exceptions).toEqual([]);
});
