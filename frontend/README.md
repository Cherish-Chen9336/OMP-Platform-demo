# OMP Frontend - Vue Vben Admin

> Operation Management Platform frontend built with Vue Vben Admin 5.5.9

This is the frontend application for the Operation Management Platform (OMP), built on top of [Vue Vben Admin](https://github.com/vbenjs/vue-vben-admin) - a modern, enterprise-level Vue 3 admin framework.

## 🎯 About This Project

This frontend connects to the OMP FastAPI backend to provide a comprehensive management interface for cloud service reseller operations including:
- User authentication & management
- Vendor management  
- Customer management
- Order processing
- Billing & invoicing
- Commission tracking
- Reporting & analytics

## 🏗️ Tech Stack

- **Framework**: Vue 3 (Composition API + `<script setup>`)
- **Admin Template**: Vue Vben Admin 5.5.9
- **UI Library**: Ant Design Vue / Element Plus
- **Build Tool**: Vite 6
- **State Management**: Pinia
- **HTTP Client**: Axios
- **Router**: Vue Router 4
- **TypeScript**: Full TypeScript support
- **Package Manager**: pnpm (monorepo with Turbo)
- **Code Quality**: ESLint + Prettier + Stylelint

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ (check: `node --version`)
- pnpm 8+ (install: `npm install -g pnpm`)
- Backend API running at http://localhost:8000

### 1. Install Dependencies

```bash
cd frontend

# Install pnpm if you haven't
npm install -g pnpm

# Install dependencies
pnpm install
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env.development

# Edit .env.development
nano .env.development
```

Set the backend API URL:
```env
VITE_GLOB_API_URL=http://localhost:8000/api/v1
```

### 3. Start Development Server

```bash
# Start dev server
pnpm dev

# Or start specific app (if monorepo)
pnpm dev:antd  # Ant Design version
pnpm dev:naive # Naive UI version
pnpm dev:ele   # Element Plus version
```

Visit: http://localhost:5173

### 4. Build for Production

```bash
# Build all apps
pnpm build

# Build specific app
pnpm build:antd
```

## 📁 Project Structure

```
frontend/
├── apps/                    # Application packages
│   ├── web-antd/           # Ant Design version (recommended)
│   ├── web-ele/            # Element Plus version
│   └── web-naive/          # Naive UI version
├── packages/                # Shared packages
│   ├── @core/              # Core functionality
│   ├── effects/            # Side effects & logic
│   ├── icons/              # Icon library
│   ├── locales/            # Internationalization
│   ├── preferences/        # User preferences
│   ├── stores/             # Pinia stores
│   ├── styles/             # Global styles
│   ├── types/              # TypeScript types
│   └── utils/              # Utility functions
├── scripts/                 # Build & development scripts
├── docs/                    # Documentation
├── .env.development         # Development environment
├── .env.production          # Production environment
├── package.json             # Root package configuration
├── pnpm-workspace.yaml      # pnpm workspace config
├── turbo.json              # Turbo build config
└── README.md               # This file
```

## 🔌 Backend Integration

### API Configuration

The frontend connects to the backend API defined in environment variables:

**Development** (`.env.development`):
```env
VITE_GLOB_API_URL=http://localhost:8000/api/v1
VITE_GLOB_API_TIMEOUT=60000
```

**Production** (`.env.production`):
```env
VITE_GLOB_API_URL=https://api.yourdom ain.com/api/v1
```

### Authentication Flow

1. User logs in via `/auth/login`
2. Backend returns JWT token
3. Token stored in localStorage/sessionStorage
4. All subsequent requests include token in `Authorization: Bearer <token>` header
5. Token refresh handled automatically

### API Services

Create API services in `apps/web-antd/src/api/`:

```typescript
// apps/web-antd/src/api/user.ts
import { requestClient } from '@vben/request';

export async function getUserList(params) {
  return requestClient.get('/users', { params });
}

export async function createUser(data) {
  return requestClient.post('/users', data);
}
```

## 🎨 Customization for OMP

### 1. Update Branding

Edit `apps/web-antd/src/layouts/default.vue`:
- Logo: Replace with OMP logo
- Title: "Operation Management Platform"
- Theme colors: Adjust primary colors

### 2. Configure Menu

Edit `apps/web-antd/src/router/routes/modules/`:
- Create routes for vendors, customers, orders
- Set up menu structure
- Configure permissions

### 3. Create Custom Pages

```bash
# Create new page
apps/web-antd/src/views/
├── vendors/
│   ├── index.vue          # Vendor list
│   ├── detail.vue         # Vendor detail
│   └── form.vue           # Add/Edit vendor
├── customers/
│   └── ...
└── orders/
    └── ...
```

### 4. Set Up Stores

```bash
# Create Pinia stores
apps/web-antd/src/store/
├── modules/
│   ├── vendor.ts          # Vendor state
│   ├── customer.ts        # Customer state
│   └── order.ts           # Order state
```

## 📝 Development Workflow

### Daily Development

```bash
# 1. Start backend (in another terminal)
cd ../docker
docker-compose up -d

# 2. Start frontend
cd ../frontend
pnpm dev

# 3. Make changes - hot reload is enabled!

# 4. Check code quality
pnpm lint
pnpm format
```

### Adding New Features

1. **Create API service** in `src/api/`
2. **Create Pinia store** in `src/store/modules/`
3. **Create views** in `src/views/`
4. **Add routes** in `src/router/routes/modules/`
5. **Update menu** in menu configuration
6. **Test** thoroughly

### Code Quality

```bash
# Lint code
pnpm lint

# Fix linting issues
pnpm lint:fix

# Format code
pnpm format

# Type check
pnpm typecheck

# Run all checks
pnpm check
```

## 🔧 Available Scripts

```bash
pnpm dev              # Start development server
pnpm build            # Build for production
pnpm preview          # Preview production build
pnpm lint             # Lint code
pnpm lint:fix         # Fix linting issues
pnpm format           # Format code with Prettier
pnpm typecheck        # TypeScript type checking
pnpm check            # Run all checks
pnpm clean            # Clean build artifacts
pnpm changeset        # Create changeset for versioning
```

## 🌐 Multi-Language Support

Vben Admin supports i18n out of the box. Configure languages in:

```typescript
// packages/locales/src/config.ts
export const SUPPORT_LOCALES = [
  { label: 'English', value: 'en-US' },
  { label: '简体中文', value: 'zh-CN' },
  { label: '日本語', value: 'ja-JP' },
];
```

## 🎯 Implementation Roadmap

### Phase 1: Setup & Authentication (Week 1)
- [x] Install and configure Vben Admin
- [ ] Customize branding (logo, colors, title)
- [ ] Implement login page
- [ ] Set up JWT authentication
- [ ] Configure API client with interceptors
- [ ] Add route guards

### Phase 2: User Management (Week 1-2)
- [ ] User list page with table
- [ ] User detail page
- [ ] User create/edit forms
- [ ] Role management
- [ ] Permission system integration

### Phase 3: Core Business Modules (Week 2-4)
- [ ] Vendor management (CRUD)
- [ ] Customer management (CRUD)
- [ ] Order management (CRUD)
- [ ] Product catalog

### Phase 4: Financial Features (Week 4-6)
- [ ] Billing & invoicing
- [ ] Payment tracking
- [ ] Reconciliation interface
- [ ] Commission calculations
- [ ] Financial reports

### Phase 5: Dashboard & Analytics (Week 6-8)
- [ ] Dashboard with statistics
- [ ] Charts and visualizations
- [ ] Report generation
- [ ] Export functionality

## 🐛 Troubleshooting

### Port already in use
```bash
# Change port in vite.config.ts or use:
pnpm dev --port 3000
```

### pnpm install fails
```bash
# Clear cache and reinstall
rm -rf node_modules pnpm-lock.yaml
pnpm install
```

### Build fails
```bash
# Clean and rebuild
pnpm clean
pnpm install
pnpm build
```

### Type errors
```bash
# Regenerate types
pnpm typecheck
```

## 📚 Documentation

- **Vben Admin Docs**: [README.VBEN.md](./README.VBEN.md)
- **Official Docs**: https://doc.vben.pro
- **Backend API Docs**: http://localhost:8000/docs
- **Project Docs**: [../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md)

## 🔗 Related Links

- **Backend**: [../backend/README.md](../backend/README.md)
- **Docker**: [../docker/README.md](../docker/README.md)
- **Root README**: [../README.md](../README.md)
- **Vue Vben Admin**: https://github.com/vbenjs/vue-vben-admin
- **Vue 3**: https://vuejs.org
- **Vite**: https://vitejs.dev
- **Ant Design Vue**: https://antdv.com

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Run `pnpm check` to ensure code quality
4. Test thoroughly
5. Create a pull request

## 📄 License

- OMP Frontend: Copyright © 2024
- Vue Vben Admin: MIT License (see README.VBEN.md)

---

**Status**: ✅ Vben Admin Installed - Ready for Customization
**Framework**: Vue Vben Admin 5.5.9
**Next Step**: Customize branding and implement authentication
