# Getting Started with OMP Frontend

Quick guide to start developing the OMP frontend with Vue Vben Admin.

## Prerequisites

- Node.js 18+ installed
- npm (comes with Node.js)

## Step 1: Install pnpm (Required Package Manager)

Vue Vben Admin uses pnpm for package management. Install it:

### Option A: Install with sudo (Recommended)
```bash
sudo npm install -g pnpm
```

### Option B: Install without sudo (User-level)
```bash
npm install -g pnpm --prefix ~/.local
export PATH="$HOME/.local/bin:$PATH"
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
```

### Option C: Use npx (No installation needed)
```bash
npx pnpm install
npx pnpm dev
```

### Verify Installation
```bash
pnpm --version
# Should show version 8.x or higher
```

## Step 2: Install Dependencies

```bash
cd /Users/cherishchen/code/OMP-Project/frontend

# Install all dependencies (may take 3-5 minutes)
pnpm install

# Or with npx if pnpm not installed globally
npx pnpm install
```

## Step 3: Configure Backend API

Create environment file:

```bash
cd /Users/cherishchen/code/OMP-Project/frontend

# Create .env.development file
cat > .env.development << 'EOF'
# API Configuration
VITE_GLOB_API_URL=http://localhost:8000/api/v1
VITE_GLOB_API_URL_PREFIX=/

# App Configuration
VITE_GLOB_APP_TITLE=Operation Management Platform
VITE_GLOB_APP_SHORT_NAME=OMP

# Upload Configuration
VITE_GLOB_UPLOAD_URL=/upload

# Other Settings
VITE_USE_MOCK=false
EOF

echo "✅ Environment file created"
```

## Step 4: Start Development Server

```bash
cd /Users/cherishchen/code/OMP-Project/frontend

# Start the Ant Design version (recommended)
pnpm dev

# Or with npx
npx pnpm dev

# Or start specific version:
pnpm dev:antd    # Ant Design Vue (recommended)
pnpm dev:ele     # Element Plus
pnpm dev:naive   # Naive UI
```

The app will start at: **http://localhost:5173**

## Step 5: Verify Backend is Running

Make sure your backend is running:

```bash
# In a new terminal
cd /Users/cherishchen/code/OMP-Project/backend
source venv/bin/activate
uvicorn app.main:app --reload

# Or use Docker
cd /Users/cherishchen/code/OMP-Project/docker
docker-compose up -d backend
```

Backend should be at: **http://localhost:8000/docs**

## 🎨 What to Customize First

### 1. Update Branding

Edit `apps/web-antd/src/preferences.ts`:
```typescript
export const overridesPreferences = {
  app: {
    name: 'Operation Management Platform',
    // Other settings...
  },
};
```

### 2. Configure API Client

Your API client is at: `apps/web-antd/src/api/request.ts`

You're currently viewing this file! Update the base URL if needed:
```typescript
const baseURL = import.meta.env.VITE_GLOB_API_URL || 'http://localhost:8000/api/v1';
```

### 3. Create Auth API Service

Create `apps/web-antd/src/api/auth.ts`:
```typescript
import { requestClient } from '#/api/request';

export interface LoginParams {
  email: string;
  password: string;
}

export interface LoginResult {
  access_token: string;
  token_type: string;
}

export interface UserInfo {
  id: number;
  email: string;
  username: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

// Login
export async function login(data: LoginParams) {
  return requestClient.post<LoginResult>('/auth/login-json', data);
}

// Get current user info
export async function getUserInfo() {
  return requestClient.get<UserInfo>('/auth/me');
}

// Logout (optional - just clear token on frontend)
export async function logout() {
  // Backend doesn't need logout endpoint with JWT
  // Just clear local token
  return Promise.resolve();
}
```

### 4. Update Login Page

Edit `apps/web-antd/src/views/auth/login.vue`:
- Connect to your backend `/api/v1/auth/login-json`
- Save JWT token to localStorage
- Redirect to dashboard on success

### 5. Add Token to Requests

Your `request.ts` should automatically add the token to all requests:
```typescript
requestClient.addRequestInterceptor((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

## 📁 Key Files to Know

```
apps/web-antd/
├── src/
│   ├── api/
│   │   ├── request.ts        ← API client (you're here!)
│   │   ├── index.ts
│   │   └── auth.ts           ← Create this for auth
│   ├── views/
│   │   ├── auth/
│   │   │   └── login.vue     ← Login page
│   │   └── dashboard/
│   │       └── index.vue     ← Dashboard
│   ├── router/
│   │   └── routes/           ← Route definitions
│   ├── store/
│   │   └── modules/          ← Pinia stores
│   ├── preferences.ts        ← App configuration
│   └── App.vue
```

## 🔧 Useful Commands

```bash
# Development
pnpm dev              # Start dev server (all apps)
pnpm dev:antd         # Start Ant Design version only

# Building
pnpm build            # Build all apps
pnpm build:antd       # Build Ant Design version

# Code Quality
pnpm lint             # Lint code
pnpm lint:fix         # Fix linting issues
pnpm format           # Format with Prettier
pnpm typecheck        # TypeScript check

# Testing (if configured)
pnpm test             # Run tests

# Cleaning
pnpm clean            # Clean build artifacts
pnpm clean:cache      # Clear all caches
```

## 🐛 Troubleshooting

### Port 5173 already in use
```bash
# Kill process on port 5173
lsof -ti:5173 | xargs kill -9

# Or change port in vite.config.ts
```

### Dependencies won't install
```bash
# Clear caches and reinstall
rm -rf node_modules
rm -rf pnpm-lock.yaml
pnpm install
```

### Build errors
```bash
# Clean and rebuild
pnpm clean
pnpm install
pnpm dev
```

### Backend connection fails
Check:
1. Backend is running at http://localhost:8000
2. `.env.development` has correct API URL
3. CORS is enabled in backend (already configured)

## 📚 Next Steps

1. ✅ Install pnpm
2. ✅ Install dependencies
3. ✅ Start dev server
4. ⏳ Create auth API service
5. ⏳ Connect login page to backend
6. ⏳ Implement dashboard
7. ⏳ Create user management pages
8. ⏳ Add vendor management
9. ⏳ Add customer management
10. ⏳ Add order management

## 🎯 Today's Goal

Get the development server running and see the Vben Admin interface!

Then tomorrow:
- Connect login page to your backend
- Implement JWT authentication
- Create your first custom page

---

**Ready to start? Run:**
```bash
cd /Users/cherishchen/code/OMP-Project/frontend
pnpm install && pnpm dev
```

Good luck! 🚀
