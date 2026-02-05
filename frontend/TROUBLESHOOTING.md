# Frontend Troubleshooting Guide

## Issue: Browser Can't Render Anything

### Quick Fix Steps

#### Step 1: Clear Browser Cache

**Important**: The app uses localStorage and cache. Old data may cause issues.

```bash
# Option 1: Hard Refresh (Recommended)
Mac: Cmd + Shift + R
Windows/Linux: Ctrl + Shift + R

# Option 2: Clear Cache Completely
1. Open Developer Tools (F12)
2. Right-click the refresh button
3. Select "Empty Cache and Hard Reload"
```

#### Step 2: Check Browser Console

1. Open the page: http://localhost:5668/
2. Press F12 to open DevTools
3. Go to "Console" tab
4. Look for RED errors

**Common errors and fixes**:

```javascript
// Error: "Cannot read property of undefined"
// Fix: Clear localStorage
localStorage.clear();
location.reload();

// Error: "Failed to fetch dynamically imported module"
// Fix: Hard refresh (Cmd+Shift+R)

// Error: "Unexpected token '<'"
// Fix: Clear cache and reload
```

#### Step 3: Check Network Tab

1. Open DevTools (F12)
2. Go to "Network" tab
3. Reload page
4. Check if all files load (should see 200 status)

**Look for**:
- ✅ `/src/main.ts` - Should load (200 OK)
- ✅ `/src/app.vue` - Should load
- ✅ `/src/router/routes/modules/dashboard.ts` - Should load
- ❌ 404 errors - Means files are missing

#### Step 4: Check Console for Specific Errors

**If you see**:

1. **"demos.json not found"** or **"Module not found"**
   ```bash
   # Fix: We deleted demos.json which is correct
   # Check if locale files properly exclude demos
   ```

2. **"Failed to resolve module"**
   ```bash
   # Fix: Restart dev server
   cd frontend
   # Kill existing: Ctrl+C
   pnpm dev:antd
   ```

3. **White screen with no errors**
   ```bash
   # Fix: Check preferences/default home path
   # Clear localStorage
   localStorage.clear();
   location.reload();
   ```

---

## Current Server Status

✅ **Server Running**: http://localhost:5668/
✅ **Vite Compiled**: Successfully in 1.5s
✅ **No Server Errors**: Clean compilation
✅ **Config Fixed**: Disabled mock server
✅ **Env Variables**: Added VITE_APP_VERSION

---

## What I Fixed

### 1. ✅ Disabled Mock Server
**Before**:
```env
VITE_NITRO_MOCK=true  # ❌ Trying to load deleted backend-mock
```

**After**:
```env
VITE_NITRO_MOCK=false  # ✅ Uses real backend API
VITE_GLOB_API_URL=http://localhost:8000/api/v1
```

### 2. ✅ Added Missing Environment Variables
```env
VITE_APP_VERSION=1.0.0  # Required for namespace
```

---

## Manual Testing Steps

### Test 1: Check if Page Loads

1. Open: http://localhost:5668/
2. Wait 2-3 seconds for JavaScript to load
3. **Expected**: Login page should appear
4. **If white screen**: Check console (F12)

### Test 2: Check localStorage

```javascript
// In browser console:
localStorage
// Should show: omp-1.0.0-dev-* keys

// If you see old vben-* keys, clear them:
localStorage.clear();
location.reload();
```

### Test 3: Check if Routes Load

```javascript
// In browser console:
window.__VBEN_ROUTES__
// Should show array of routes

// Check current route:
window.location.hash || window.location.pathname
// Should be '/' or '#/' or '/auth/login'
```

---

## Common Issues & Solutions

### Issue 1: White Screen, No Errors

**Cause**: Old cached data or localStorage corruption

**Fix**:
```javascript
// In browser console (F12):
localStorage.clear();
sessionStorage.clear();
location.reload(true);
```

### Issue 2: "Module not found" Errors

**Cause**: Vite needs restart after file deletions

**Fix**:
```bash
# Terminal:
# Press Ctrl+C to stop server
pnpm dev:antd
```

### Issue 3: Components Not Rendering

**Cause**: Ant Design Vue not loading

**Check**:
```javascript
// Browser console:
import('ant-design-vue').then(antd => console.log('Ant Design loaded:', antd));
```

### Issue 4: Router Shows 404

**Cause**: Default home path misconfigured

**Fix**: Check `src/preferences.ts`:
```typescript
// Should have:
app: {
  name: import.meta.env.VITE_APP_TITLE,
  // Add this if missing:
  defaultHomePath: '/dashboard/analytics',
}
```

---

## Debugging Commands

### Check What's Running
```bash
# Check if server is running
lsof -i :5668
# Should show: node or vite process

# Check server logs
tail -f /path/to/terminal/425166.txt
```

### Test API Endpoint
```bash
# Test if Vite is serving files
curl http://localhost:5668/

# Should return HTML with:
# <div id="app"></div>
# <script type="module" src="/src/main.ts"></script>
```

### Check Build (If Dev Fails)
```bash
cd frontend
pnpm build:antd

# If build succeeds but dev fails:
# - Clear node_modules
# - Reinstall: pnpm install
```

---

## What to Report Back

Please check your browser and report:

1. **Browser Console Errors** (F12 → Console tab)
   - Copy exact error message
   - Include stack trace

2. **Network Tab Status** (F12 → Network tab)
   - Are files loading? (200 vs 404)
   - Which files fail to load?

3. **What You See**
   - White screen?
   - Partial render?
   - Error message?
   - Loading spinner stuck?

4. **Browser Info**
   - Which browser? (Chrome, Firefox, Safari)
   - Version?

---

## Quick Diagnostic

Run these in browser console (F12):

```javascript
// 1. Check if Vue is loaded
typeof Vue !== 'undefined' ? 'Vue loaded' : 'Vue NOT loaded'

// 2. Check if app mounted
document.querySelector('#app').innerHTML ? 'App mounted' : 'App NOT mounted'

// 3. Check environment
console.log({
  VITE_APP_TITLE: import.meta.env.VITE_APP_TITLE,
  VITE_APP_NAMESPACE: import.meta.env.VITE_APP_NAMESPACE,
  VITE_APP_VERSION: import.meta.env.VITE_APP_VERSION,
  VITE_GLOB_API_URL: import.meta.env.VITE_GLOB_API_URL,
});

// 4. Check router
console.log('Router:', window.useRouter ? 'Available' : 'Not available');
```

---

## Next Steps

1. **Open browser**: http://localhost:5668/
2. **Open DevTools**: Press F12
3. **Check Console**: Look for errors (red text)
4. **Report what you see**: Copy error messages
5. **Try clearing cache**: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)

---

**Server Status**: ✅ Running on http://localhost:5668/  
**Config**: ✅ Fixed (mock disabled, env vars added)  
**Next**: Check browser console and report errors
