import { test, expect } from '@playwright/test';

test.describe('AI Collaboration Platform E2E Tests', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the homepage before each test
    await page.goto('/');
  });

  test('should load the main application', async ({ page }) => {
    // Check that the main application elements are present
    await expect(page.locator('h1')).toContainText('AI Collaboration');
    await expect(page.getByText('New Chat')).toBeVisible();
  });

  test('should navigate between different views', async ({ page }) => {
    // Test navigation to different views
    await page.click('text=Teams');
    await expect(page.getByText('Team Management')).toBeVisible();

    await page.click('text=History');
    await expect(page.getByText('Conversation History')).toBeVisible();

    await page.click('text=Chat');
    await expect(page.locator('h1')).toContainText('New Conversation');
  });

  test('should create a new conversation', async ({ page }) => {
    // Test creating a new conversation
    await page.click('text=New Chat');
    
    // Wait for the new conversation to be created
    await expect(page.locator('h1')).toContainText('New Conversation');
  });

  test('should open team selector in chat view', async ({ page }) => {
    // Ensure we're in chat view
    await page.click('text=Chat');
    
    // Click on team selector
    await page.click('text=Select Team');
    
    // Check if dropdown opens
    await expect(page.getByText('No Team (Quick Mode)')).toBeVisible();
  });

  test('should display responsive design', async ({ page }) => {
    // Test responsive design by changing viewport
    await page.setViewportSize({ width: 768, height: 1024 });
    await expect(page.locator('h1')).toBeVisible();

    await page.setViewportSize({ width: 375, height: 667 });
    await expect(page.locator('h1')).toBeVisible();
  });

  test('should handle error states gracefully', async ({ page }) => {
    // Test error handling by intercepting network requests
    await page.route('**/api/v1/teams/', route => {
      route.fulfill({
        status: 500,
        body: JSON.stringify({ error: 'Internal Server Error' })
      });
    });

    await page.reload();
    
    // The app should still load even if API calls fail
    await expect(page.locator('h1')).toContainText('AI Collaboration');
  });

  test('should maintain state during navigation', async ({ page }) => {
    // Navigate to teams view
    await page.click('text=Teams');
    await expect(page.getByText('Team Management')).toBeVisible();

    // Navigate back to chat
    await page.click('text=Chat');
    
    // Should return to chat view
    await expect(page.locator('h1')).toContainText('New Conversation');
  });
});

test.describe('Accessibility Tests', () => {
  test('should have proper keyboard navigation', async ({ page }) => {
    await page.goto('/');
    
    // Test tab navigation
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    
    // Should be able to navigate with keyboard
    const focusedElement = await page.locator(':focus');
    await expect(focusedElement).toBeVisible();
  });

  test('should have proper ARIA labels', async ({ page }) => {
    await page.goto('/');
    
    // Check for buttons with proper accessibility attributes
    const newChatButton = page.getByRole('button', { name: /new chat/i });
    await expect(newChatButton).toBeVisible();
  });
});

test.describe('Performance Tests', () => {
  test('should load within acceptable time', async ({ page }) => {
    const start = Date.now();
    await page.goto('/');
    await page.waitForLoadState('networkidle');
    const loadTime = Date.now() - start;
    
    // Should load within 3 seconds
    expect(loadTime).toBeLessThan(3000);
  });
});