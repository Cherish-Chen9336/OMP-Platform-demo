# 🚀 Frontend Development - Ready to Start!

I've set up everything you need to start frontend development. Here's what's ready:

## ✅ What I've Prepared

### 1. **Environment Configuration** ✅
- Created `.env.development` with backend API configuration
- API URL: `http://localhost:8000/api/v1`
- App title: "Operation Management Platform"

### 2. **Authentication API Service** ✅
- Created `apps/web-antd/src/api/auth.ts`
- Functions: `login()`, `register()`, `getUserInfo()`, `logout()`
- Token management helpers included
- Full TypeScript types matching backend

### 3. **Startup Script** ✅
- Created `start.sh` - automated startup script
- Handles pnpm installation
- Installs dependencies
- Starts dev server

### 4. **Documentation** ✅
- Created `GETTING_STARTED.md` - comprehensive guide
- Setup instructions
- Troubleshooting tips
- What to customize first

## 🎯 How to Start (Choose One Method)

### Method 1: Easy Start Script (Recommended)

```bash
cd /Users/cherishchen/code/OMP-Project/frontend

# Run the startup script
./start.sh
```

This script will:
1. Install pnpm if needed (will ask for password)
2. Install dependencies automatically
3. Start the development server
4. Open at http://localhost:5173

### Method 2: Manual Installation

```bash
cd /Users/cherishchen/code/OMP-Project/frontend

# 1. Install pnpm (you'll need to enter your password)
sudo npm install -g pnpm

# 2. Install dependencies (takes 3-5 minutes)
pnpm install

# 3. Start development server
pnpm dev
```

### Method 3: Using npx (No pnpm installation)

```bash
cd /Users/cherishchen/code/OMP-Project/frontend

# Install and run with npx
npx pnpm install
npx pnpm dev
```

## 📋 Before You Start

### Make Sure Backend is Running

**Option A: Docker (Easiest)**
```bash
cd /Users/cherishchen/code/OMP-Project/docker
docker-compose up -d
```

**Option B: Local**
```bash
cd /Users/cherishchen/code/OMP-Project/backend
source venv/bin/activate
uvicorn app.main:app --reload
```

Verify backend at: http://localhost:8000/docs

## 🎨 What You'll See

When the frontend starts, you'll see:

1. **Terminal Output:**
   ```
   VITE v6.x.x  ready in xxx ms

   ➜  Local:   http://localhost:5173/
   ➜  Network: use --host to expose
   ```

2. **Browser**: Automatically opens to http://localhost:5173
   - You'll see the Vue Vben Admin interface
   - Default login page (not yet connected to backend)

## 🔧 What to Do Next

### Step 1: Connect Login Page

The auth API service is ready at `apps/web-antd/src/api/auth.ts`

Find the login page at: `apps/web-antd/src/views/auth/login.vue`

Update it to use your auth service:
```typescript
import { login, saveToken, getUserInfo } from '#/api/auth';

async function handleLogin(credentials) {
  try {
    // Login and get token
    const { access_token } = await login(credentials);
    
    // Save token
    saveToken(access_token);
    
    // Get user info
    const userInfo = await getUserInfo();
    
    // Redirect to dashboard
    router.push('/dashboard');
  } catch (error) {
    console.error('Login failed:', error);
  }
}
```

### Step 2: Add Token to Requests

Update `apps/web-antd/src/api/request.ts` (the file you're currently viewing!):

```typescript
import { getToken } from '#/api/auth';

// Add request interceptor to include token
requestClient.addRequestInterceptor((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

### Step 3: Test Authentication Flow

1. Start both backend and frontend
2. Open http://localhost:5173
3. Try to login with test credentials
4. Check if you're redirected to dashboard
5. Verify token is saved in localStorage

## 📁 Key Files You'll Work With

```
apps/web-antd/src/
├── api/
│   ├── request.ts     ← You're here! Add token interceptor
│   └── auth.ts        ← Already created! Use for login
├── views/
│   ├── auth/
│   │   └── login.vue  ← Connect to auth.ts
│   └── dashboard/
│       └── index.vue  ← Your main dashboard
├── router/
│   └── routes/        ← Define your routes
└── store/
    └── modules/       ← Create stores for state management
```

## 🎯 Today's Goals

1. ✅ Get frontend running
2. ⏳ Connect login page to backend
3. ⏳ Test authentication flow
4. ⏳ See successful login and dashboard

## 🐛 If Something Goes Wrong

### Port already in use
```bash
lsof -ti:5173 | xargs kill -9
```

### Can't install pnpm
```bash
# Try without sudo (user-level install)
npm install -g pnpm --prefix ~/.local
export PATH="$HOME/.local/bin:$PATH"
```

### Dependencies won't install
```bash
rm -rf node_modules pnpm-lock.yaml
pnpm install
```

### Backend connection fails
- Check backend is running at http://localhost:8000
- Check `.env.development` has correct URL
- Check browser console for CORS errors

## 📚 Documentation Reference

- **Getting Started**: `GETTING_STARTED.md` - Detailed setup guide
- **Frontend README**: `README.md` - Project overview
- **Vben Docs**: `README.VBEN.md` - Original Vben Admin docs
- **API Docs**: http://localhost:8000/docs - Backend API reference

## 🎨 Customization Checklist

After getting it running, customize these:

- [ ] Update logo (`apps/web-antd/src/layouts/default.vue`)
- [ ] Change theme colors (`apps/web-antd/src/preferences.ts`)
- [ ] Connect login page (`apps/web-antd/src/views/auth/login.vue`)
- [ ] Add token to requests (`apps/web-antd/src/api/request.ts`)
- [ ] Create user management pages
- [ ] Add vendor management
- [ ] Add customer management
- [ ] Create dashboard widgets

## 🚀 Ready to Start!

**Run this command now:**

```bash
cd /Users/cherishchen/code/OMP-Project/frontend
./start.sh
```

Or if you prefer manual control:

```bash
cd /Users/cherishchen/code/OMP-Project/frontend
sudo npm install -g pnpm
pnpm install
pnpm dev
```

---

**Questions?**
- Check `GETTING_STARTED.md` for detailed instructions
- Check `README.md` for project overview
- Check backend docs at http://localhost:8000/docs

**Good luck! You've got this! 🎉**
