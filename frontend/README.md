# OMP Frontend

> Vue 3 + Vue Admin frontend for Operation Management Platform

## 🚧 Coming Soon

This directory will contain the Vue 3 frontend application using Vue Admin (vue-element-admin).

## 📋 Planned Tech Stack

- **Framework**: Vue 3 (Composition API)
- **UI Library**: Vue Admin (based on Element Plus)
- **Build Tool**: Vite
- **State Management**: Pinia
- **HTTP Client**: Axios
- **Router**: Vue Router 4
- **Type Checking**: TypeScript
- **Code Quality**: ESLint + Prettier

## 🎯 Planned Features

### Authentication
- Login page
- Registration page
- Password reset
- JWT token management
- Route guards

### User Management
- User list (table view)
- User detail view
- User creation form
- User edit form
- Role management
- Permission management

### Dashboard
- Statistics overview
- Recent activities
- Quick actions
- Charts and graphs

### Vendor Management
- Vendor list
- Vendor details
- Add/Edit vendor
- Vendor products

### Customer Management
- Customer list
- Customer details
- Add/Edit customer
- Customer orders

### Order Management
- Order list
- Order details
- Create order
- Order tracking
- Status workflow

### Billing & Invoicing
- Invoice list
- Invoice generation
- Payment tracking
- Financial reports

## 📁 Planned Structure

```
frontend/
├── public/
│   ├── favicon.ico
│   └── index.html
├── src/
│   ├── api/              # API calls
│   ├── assets/           # Static assets
│   ├── components/       # Reusable components
│   ├── composables/      # Vue composables
│   ├── layouts/          # Layout components
│   ├── router/           # Vue Router config
│   ├── stores/           # Pinia stores
│   ├── styles/           # Global styles
│   ├── types/            # TypeScript types
│   ├── utils/            # Utility functions
│   ├── views/            # Page components
│   ├── App.vue
│   └── main.ts
├── .env.development
├── .env.production
├── .eslintrc.js
├── .prettierrc
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## 🚀 Quick Start (When Ready)

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint

# Format code
npm run format
```

## 🔗 API Integration

The frontend will connect to the backend API at:
- **Development**: `http://localhost:8000`
- **Production**: Configure in `.env.production`

All API calls will include JWT token in the Authorization header.

## 📝 Next Steps

1. Initialize Vue 3 project with Vite
2. Install Vue Admin / Element Plus
3. Set up Pinia for state management
4. Configure Vue Router
5. Create authentication flow
6. Implement user management UI
7. Add other business modules

## 📚 Resources

- [Vue 3 Documentation](https://vuejs.org/)
- [Vite Documentation](https://vitejs.dev/)
- [Element Plus](https://element-plus.org/)
- [Pinia Documentation](https://pinia.vuejs.org/)
- [Vue Router](https://router.vuejs.org/)

---

**Status**: 🚧 Not yet implemented
**Priority**: High
**Estimated Time**: 2-3 weeks
