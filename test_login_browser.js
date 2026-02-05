const { chromium } = require('playwright');

(async () => {
  console.log('🧪 Testing Login with Browser Automation\n');
  console.log('='.repeat(60));
  
  const browser = await chromium.launch({ 
    headless: false,  // Show browser window
    slowMo: 500       // Slow down actions for visibility
  });
  
  const context = await browser.newContext();
  const page = await context.newPage();
  
  try {
    // Navigate to login page
    console.log('\n1️⃣ Navigating to login page...');
    await page.goto('http://localhost:5666');
    await page.waitForTimeout(2000);
    console.log('   ✅ Page loaded');
    
    // Take screenshot
    await page.screenshot({ path: 'login-page.png' });
    console.log('   📸 Screenshot saved: login-page.png');
    
    // Fill in login form
    console.log('\n2️⃣ Filling in login form...');
    
    // Wait for username input (try multiple selectors)
    const usernameSelectors = [
      'input[name="username"]',
      'input[placeholder*="username"]',
      'input[placeholder*="email"]',
      'input[type="text"]',
      '#username',
      '#email'
    ];
    
    let usernameField = null;
    for (const selector of usernameSelectors) {
      try {
        usernameField = await page.waitForSelector(selector, { timeout: 2000 });
        if (usernameField) {
          console.log(`   ✅ Found username field: ${selector}`);
          await usernameField.fill('admin@omp.com');
          break;
        }
      } catch (e) {
        // Try next selector
      }
    }
    
    if (!usernameField) {
      console.log('   ⚠️  Could not find username field, trying visible inputs...');
      await page.fill('input[type="text"]:visible', 'admin@omp.com');
    }
    
    // Fill password
    const passwordField = await page.waitForSelector('input[type="password"]', { timeout: 5000 });
    await passwordField.fill('admin123');
    console.log('   ✅ Credentials entered');
    
    await page.screenshot({ path: 'login-filled.png' });
    console.log('   📸 Screenshot saved: login-filled.png');
    
    // Click login button
    console.log('\n3️⃣ Clicking login button...');
    const buttonSelectors = [
      'button[type="submit"]',
      'button:has-text("登录")',
      'button:has-text("Login")',
      'button:has-text("Sign In")',
      '.login-button',
      '.submit-button'
    ];
    
    let clicked = false;
    for (const selector of buttonSelectors) {
      try {
        await page.click(selector);
        clicked = true;
        console.log(`   ✅ Clicked button: ${selector}`);
        break;
      } catch (e) {
        // Try next selector
      }
    }
    
    if (!clicked) {
      console.log('   ⚠️  Could not find submit button, pressing Enter...');
      await page.press('input[type="password"]', 'Enter');
    }
    
    // Wait for navigation or response
    console.log('\n4️⃣ Waiting for login response...');
    await page.waitForTimeout(3000);
    
    const currentUrl = page.url();
    console.log(`   📍 Current URL: ${currentUrl}`);
    
    await page.screenshot({ path: 'after-login.png' });
    console.log('   📸 Screenshot saved: after-login.png');
    
    // Check if logged in
    if (currentUrl !== 'http://localhost:5666/' && currentUrl !== 'http://localhost:5666') {
      console.log('   ✅ Login successful! Redirected to dashboard');
    } else {
      // Check for error messages
      const errorSelectors = [
        '.error',
        '.error-message',
        '[class*="error"]',
        '[class*="alert"]'
      ];
      
      for (const selector of errorSelectors) {
        try {
          const errorText = await page.textContent(selector, { timeout: 1000 });
          if (errorText) {
            console.log(`   ❌ Error found: ${errorText}`);
          }
        } catch (e) {
          // No error with this selector
        }
      }
    }
    
    console.log('\n' + '='.repeat(60));
    console.log('✨ Browser test complete!');
    console.log('Check the screenshots for visual confirmation.');
    
    // Keep browser open for 5 seconds
    await page.waitForTimeout(5000);
    
  } catch (error) {
    console.error('❌ Error during test:', error.message);
    await page.screenshot({ path: 'error.png' });
  } finally {
    await browser.close();
  }
})();
