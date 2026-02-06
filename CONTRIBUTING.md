# Contributing to OMP Platform

First off, **thank you** for considering contributing to OMP Platform! 🎉

This is a learning/demo project, and we welcome all kinds of contributions - whether it's bug fixes, new features, documentation improvements, or just typo corrections.

---

## 📖 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Code Style Guidelines](#code-style-guidelines)
- [Commit Message Convention](#commit-message-convention)
- [Pull Request Process](#pull-request-process)
- [Testing Guidelines](#testing-guidelines)

---

## 📜 Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for all. Please be respectful and constructive in all interactions.

### Our Standards

**Positive behavior includes:**
- ✅ Using welcoming and inclusive language
- ✅ Being respectful of differing viewpoints
- ✅ Gracefully accepting constructive criticism
- ✅ Focusing on what is best for the community
- ✅ Showing empathy towards other community members

**Unacceptable behavior includes:**
- ❌ Harassment, insults, or derogatory comments
- ❌ Publishing others' private information
- ❌ Trolling or inflammatory comments
- ❌ Any form of discrimination

**Enforcement:** Violations may result in temporary or permanent ban from the project.

---

## 🤔 How Can I Contribute?

### 1. Reporting Bugs 🐛

Before creating bug reports, please:
1. Check [existing issues](https://github.com/YOUR_USERNAME/OMP-Project/issues)
2. Make sure you're using the latest version
3. Check if it's already fixed in the `main` branch

**When creating a bug report, include:**

- **Clear title**: Descriptive and specific
- **Description**: What happened vs. what you expected
- **Steps to reproduce**:
  ```
  1. Go to '...'
  2. Click on '...'
  3. Scroll down to '...'
  4. See error
  ```
- **Environment details**:
  - OS: [e.g., macOS 13.0, Windows 11, Ubuntu 22.04]
  - Python version: [e.g., 3.11.5]
  - Node.js version: [e.g., 18.16.0]
  - Browser: [e.g., Chrome 120, Safari 17]
- **Screenshots** (if applicable)
- **Error logs** (from console or terminal)
- **Related code** (if you've modified anything)

**Use the Bug Report template:**
```markdown
**Bug Description**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior...

**Expected Behavior**
What you expected to happen...

**Screenshots**
If applicable, add screenshots...

**Environment**
- OS: [e.g., macOS]
- Python: [e.g., 3.11.5]
- Browser: [e.g., Chrome 120]

**Additional Context**
Any other information about the problem...
```

### 2. Suggesting Features 💡

We love feature suggestions! Before suggesting:
1. Check if someone already suggested it
2. Make sure it aligns with project goals
3. Consider if it benefits most users

**When suggesting a feature, include:**

- **Use case**: Why would this feature be useful?
- **Proposed solution**: How should it work?
- **Alternatives considered**: Other approaches you thought about
- **Impact**: Who benefits from this feature?
- **Complexity**: Simple/Medium/Complex (your estimate)

**Feature Request Template:**
```markdown
**Feature Description**
A clear and concise description of the feature.

**Problem It Solves**
What problem does this solve? Why is it needed?

**Proposed Solution**
How should this feature work?

**Alternatives Considered**
What other solutions did you consider?

**Additional Context**
Mockups, examples from other apps, etc.
```

### 3. Improving Documentation 📚

Documentation improvements are always welcome!

Areas that need help:
- API endpoint documentation
- Code comments and docstrings
- Setup guides for different OS
- Deployment guides
- Tutorial content
- Translations (non-English)

### 4. Writing Code 💻

See [Development Setup](#development-setup) and [Pull Request Process](#pull-request-process) below.

---

## 🛠️ Development Setup

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
# Then clone your fork:
git clone https://github.com/YOUR_USERNAME/OMP-Project.git
cd OMP-Project

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_OWNER/OMP-Project.git
```

### 2. Set Up Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov black pylint mypy

# Set up environment
cp .env.example .env
# Edit .env with your configuration

# Run migrations
alembic upgrade head

# Run tests to make sure everything works
pytest
```

### 3. Set Up Frontend

```bash
cd frontend

# Install pnpm
npm install -g pnpm

# Install dependencies
pnpm install

# Set up environment
cp .env.example .env.local

# Start dev server to verify setup
pnpm dev:antd
```

### 4. Create a Branch

```bash
# Always create a new branch for your work
git checkout -b feature/your-feature-name
# or
git checkout -b fix/issue-description
```

**Branch naming conventions:**
- `feature/` - New features: `feature/vendor-api`
- `fix/` - Bug fixes: `fix/login-validation`
- `docs/` - Documentation: `docs/api-guide`
- `refactor/` - Code refactoring: `refactor/auth-service`
- `test/` - Test improvements: `test/vendor-crud`
- `chore/` - Maintenance: `chore/update-deps`

---

## 📝 Code Style Guidelines

### Python (Backend)

#### Style Guide
- Follow **PEP 8** strictly
- Use **type hints** everywhere
- Write **docstrings** for all public functions/classes
- Maximum line length: **100 characters**
- Use **async/await** for database operations

#### Code Example

```python
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.vendor import Vendor
from app.schemas.vendor import VendorCreate

async def create_vendor(
    db: AsyncSession,
    vendor_data: VendorCreate,
    created_by: int
) -> Vendor:
    """
    Create a new vendor in the database.
    
    Args:
        db: Database session
        vendor_data: Vendor creation data
        created_by: ID of user creating the vendor
        
    Returns:
        Created vendor instance
        
    Raises:
        ValueError: If vendor code already exists
    """
    vendor = Vendor(
        **vendor_data.model_dump(),
        created_by=created_by
    )
    db.add(vendor)
    await db.commit()
    await db.refresh(vendor)
    return vendor
```

#### Tools

```bash
# Format code
black app/ tests/

# Check style
pylint app/

# Type checking
mypy app/

# Run all checks
black app/ && pylint app/ && mypy app/ && pytest
```

### TypeScript/Vue (Frontend)

#### Style Guide
- Follow **Vue 3 Style Guide** (Priority A + B)
- Use **TypeScript** for type safety
- Use **Composition API** with `<script setup>`
- Maximum line length: **100 characters**
- Use **async/await** over promises

#### Code Example

```typescript
// Good ✅
interface Vendor {
  id: number;
  name: string;
  code: string;
  vendor_type: string;
}

const fetchVendors = async (): Promise<Vendor[]> => {
  try {
    const { data } = await vendorApi.list();
    return data.items;
  } catch (error) {
    console.error('Failed to fetch vendors:', error);
    throw error;
  }
};

// Bad ❌
const fetchVendors = async () => {
  let response = await vendorApi.list();  // No type safety
  return response.data.items;  // Could fail at runtime
};
```

#### Tools

```bash
# Lint code
pnpm lint

# Fix lint errors
pnpm lint:fix

# Type checking
pnpm type-check

# Format code
pnpm format

# Run all checks
pnpm lint && pnpm type-check
```

### General Principles

1. **DRY (Don't Repeat Yourself)** - Extract common logic
2. **KISS (Keep It Simple)** - Prefer simple over clever
3. **YAGNI (You Aren't Gonna Need It)** - Don't add unused features
4. **Single Responsibility** - One function/class = one job
5. **Type Safety** - Use type hints and TypeScript
6. **Error Handling** - Always handle errors gracefully
7. **Testing** - Write tests for new features
8. **Documentation** - Comment complex logic

---

## 💬 Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/) for clear and semantic commit history.

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

| Type | Description | Example |
|------|-------------|---------|
| `feat` | New feature | `feat(backend): add vendor CRUD API` |
| `fix` | Bug fix | `fix(frontend): resolve login form validation` |
| `docs` | Documentation only | `docs: update README installation steps` |
| `style` | Code style (formatting, whitespace) | `style(backend): format with black` |
| `refactor` | Code refactoring | `refactor(auth): simplify token validation` |
| `perf` | Performance improvement | `perf(api): add database query caching` |
| `test` | Adding tests | `test(vendor): add CRUD endpoint tests` |
| `chore` | Maintenance tasks | `chore: update dependencies` |
| `ci` | CI/CD changes | `ci: add GitHub Actions workflow` |
| `revert` | Revert previous commit | `revert: revert feat(api): add caching` |

### Scope (Optional)

Common scopes:
- `backend` - Backend changes
- `frontend` - Frontend changes
- `api` - API endpoints
- `db` - Database/models
- `auth` - Authentication
- `vendor` - Vendor module
- `customer` - Customer module
- `order` - Order module
- `billing` - Billing module
- `finance` - Finance module
- `docker` - Docker configuration
- `docs` - Documentation

### Examples

**Simple commit:**
```bash
git commit -m "fix(login): resolve email validation issue"
```

**Detailed commit:**
```bash
git commit -m "feat(backend): add vendor CRUD API

- Implement GET /vendors endpoint with pagination
- Add POST /vendors for creating vendors
- Add PUT /vendors/{id} for updates
- Add DELETE /vendors/{id} with soft delete
- Include vendor filtering by type and status
- Add comprehensive docstrings and type hints

Closes #123"
```

**Breaking change:**
```bash
git commit -m "feat(api)!: change login endpoint to use email instead of username

BREAKING CHANGE: The /auth/login endpoint now requires 'email' field instead of 'username'.
Update your API clients to send email instead of username.

Migration: Replace { username: 'user' } with { email: 'user@example.com' }

Closes #456"
```

### Commit Message Rules

- ✅ Use present tense ("add feature" not "added feature")
- ✅ Use imperative mood ("move cursor to..." not "moves cursor to...")
- ✅ Capitalize first letter after type
- ✅ No period at the end of subject line
- ✅ Limit subject line to 72 characters
- ✅ Wrap body at 100 characters
- ✅ Reference issues and PRs: `Closes #123`, `Fixes #456`, `Relates to #789`

---

## 🔄 Pull Request Process

### 1. Before Creating PR

```bash
# Make sure your branch is up to date
git checkout main
git pull upstream main
git checkout your-branch
git rebase main

# Run all checks
cd backend && pytest && black app/ && pylint app/
cd ../frontend && pnpm lint && pnpm type-check

# Make sure your commit messages follow conventions
git log --oneline
```

### 2. Create Pull Request

**Good PR Title:**
```
feat(backend): add vendor CRUD endpoints with pagination
```

**PR Description Template:**

```markdown
## 🎯 What does this PR do?

Brief description of the changes and their purpose.

## 📝 Type of Change

- [ ] 🐛 Bug fix (non-breaking change which fixes an issue)
- [ ] ✨ New feature (non-breaking change which adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] 📚 Documentation update
- [ ] 🎨 Style/formatting change (no functional changes)
- [ ] ♻️ Code refactoring
- [ ] ⚡ Performance improvement
- [ ] ✅ Test addition or update

## 🧪 Testing

- [ ] Tests pass locally (`pytest` for backend, `pnpm test` for frontend)
- [ ] Added new tests for new features
- [ ] Manual testing completed

**Test coverage:** XX%

## 📸 Screenshots (if applicable)

Add screenshots for UI changes.

## 📚 Documentation

- [ ] Updated README.md (if needed)
- [ ] Updated API documentation
- [ ] Added code comments
- [ ] Updated CHANGELOG.md

## ✅ Checklist

- [ ] My code follows the project's style guidelines
- [ ] I have performed a self-review of my code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings or errors
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally with my changes
- [ ] Any dependent changes have been merged and published

## 📎 Related Issues

Closes #XX
Relates to #YY

## 📋 Additional Notes

Any additional information for reviewers.
```

### 3. PR Review Process

**Automated Checks** (must pass):
- ✅ Backend: pytest, black, pylint, mypy
- ✅ Frontend: eslint, prettier, typescript, build
- ✅ All tests pass
- ✅ No merge conflicts

**Code Review** (at least 1 approval required):
- Code quality and readability
- Test coverage
- Documentation completeness
- Security considerations
- Performance impact

**After Approval:**
- Squash and merge to keep clean history
- Delete branch after merge
- Close related issues

---

## 🧪 Testing Guidelines

### Backend Testing

**Location:** `backend/tests/`

**Run tests:**
```bash
# All tests
pytest

# With coverage
pytest --cov=app tests/ --cov-report=html

# Specific test file
pytest tests/test_vendor.py -v

# Specific test function
pytest tests/test_vendor.py::test_create_vendor -v

# Stop on first failure
pytest -x
```

**Writing tests:**

```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_vendor(client: AsyncClient, auth_headers: dict):
    """Test creating a new vendor."""
    vendor_data = {
        "name": "Test Vendor",
        "code": "TST001",
        "vendor_type": "IaaS",
        "cooperation_level": "Gold"
    }
    
    response = await client.post(
        "/api/v1/vendors",
        json=vendor_data,
        headers=auth_headers
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Vendor"
    assert data["code"] == "TST001"
```

**Test coverage target:** 70%+ (aim for 80%+)

### Frontend Testing

**Location:** `frontend/apps/web-antd/tests/` (to be implemented)

**Run tests:**
```bash
# Unit tests (Vitest)
pnpm test

# With coverage
pnpm test:coverage

# E2E tests (Playwright - if implemented)
pnpm test:e2e
```

### Testing Requirements for PRs

- ✅ **New features**: Must include tests
- ✅ **Bug fixes**: Must include regression test
- ✅ **All tests**: Must pass before merge
- ✅ **Coverage**: Should not decrease

---

## 📐 Development Guidelines

### File Organization

**Backend:**
```python
# Good file organization
app/
├── api/v1/endpoints/
│   └── vendors.py          # All vendor endpoints together
├── models/
│   └── vendor.py           # Vendor database model
├── schemas/
│   └── vendor.py           # Vendor Pydantic schemas
├── services/
│   └── vendor_service.py   # Vendor business logic
└── repositories/
    └── vendor_repository.py # Vendor data access
```

**Frontend:**
```typescript
// Good file organization
src/
├── api/
│   └── vendor.ts           // Vendor API client
├── views/vendors/
│   ├── index.vue          // Vendor list page
│   ├── detail.vue         // Vendor detail page
│   └── components/
│       ├── VendorForm.vue
│       └── VendorTable.vue
└── store/
    └── vendor.ts          // Vendor state management
```

### Naming Conventions

**Python:**
- **Files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions**: `snake_case()`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private**: `_leading_underscore`

**TypeScript/Vue:**
- **Files**: `kebab-case.ts`, `PascalCase.vue`
- **Interfaces**: `PascalCase`
- **Functions**: `camelCase()`
- **Constants**: `UPPER_SNAKE_CASE`
- **Components**: `PascalCase.vue`

### Code Review Checklist

Before requesting review, check:

- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] Added tests for new features
- [ ] Updated documentation
- [ ] No console.log() or debug prints left
- [ ] No commented-out code
- [ ] Proper error handling
- [ ] Type hints/TypeScript types added
- [ ] Security considerations addressed
- [ ] Performance impact considered

---

## 🐛 Debugging Tips

### Backend Debugging

**Add debug logging:**
```python
import logging
logger = logging.getLogger(__name__)

logger.debug(f"Processing vendor: {vendor.name}")
logger.info(f"Created vendor with ID: {vendor.id}")
logger.warning(f"Vendor {vendor.code} has no SKUs")
logger.error(f"Failed to create vendor: {error}")
```

**Interactive debugging:**
```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use IPython
import IPython; IPython.embed()
```

**Database queries:**
```python
# Print SQL queries
import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

### Frontend Debugging

**Vue DevTools:**
- Install [Vue DevTools](https://devtools.vuejs.org/)
- Inspect component state, props, events
- Track Pinia store changes

**Network debugging:**
```typescript
// In request.ts interceptor
requestClient.interceptors.request.use(config => {
  console.log('API Request:', config.method, config.url, config.data);
  return config;
});

requestClient.interceptors.response.use(response => {
  console.log('API Response:', response.status, response.data);
  return response;
});
```

---

## 🎨 UI/UX Guidelines

When adding new frontend features:

1. **Follow Ant Design principles**: Use existing components
2. **Responsive design**: Test on mobile, tablet, desktop
3. **Loading states**: Always show loading spinners
4. **Error states**: Display user-friendly error messages
5. **Empty states**: Show helpful messages when no data
6. **Accessibility**: Use proper ARIA labels and keyboard navigation
7. **i18n**: Add translations for both EN and CN
8. **Consistency**: Match existing page layouts and patterns

---

## 🌍 Internationalization (i18n)

### Adding Translations

**Frontend:**
```json
// frontend/apps/web-antd/src/locales/langs/en-US/vendor.json
{
  "vendor": {
    "title": "Vendor Management",
    "list": "Vendor List",
    "create": "Create Vendor",
    "edit": "Edit Vendor",
    "delete": "Delete Vendor",
    "name": "Vendor Name",
    "code": "Vendor Code"
  }
}
```

**Usage in Vue:**
```vue
<template>
  <div>{{ $t('vendor.title') }}</div>
</template>
```

---

## 📦 Release Process

(For project maintainers)

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Breaking changes (1.0.0 → 2.0.0)
- **MINOR**: New features, backward compatible (1.0.0 → 1.1.0)
- **PATCH**: Bug fixes, backward compatible (1.0.0 → 1.0.1)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version bumped in all files
- [ ] Tag created: `git tag v1.0.0`
- [ ] GitHub release created with notes
- [ ] Docker images published (if applicable)

---

## 💡 Tips for First-Time Contributors

### Good First Issues

Look for issues labeled:
- `good first issue` - Perfect for newcomers
- `help wanted` - We need help with these
- `documentation` - Improve docs
- `bug` - Fix bugs
- `enhancement` - Add features

### Small Contributions Welcome

Don't feel like you need to make big changes! Small improvements are valuable:
- Fix a typo in documentation
- Improve error messages
- Add code comments
- Update outdated links
- Add missing type hints
- Improve test coverage

### Need Help?

- 💬 Comment on the issue you're working on
- 🆘 Ask questions in Discussions
- 📧 Email: contribute@yourproject.com
- 💡 We're here to help you succeed!

---

## 🎉 Recognition

Contributors will be:
- ✨ Listed in the Contributors section (GitHub)
- 📝 Mentioned in release notes
- 🏆 Given credit in code comments (for significant contributions)
- 🙏 Acknowledged in documentation

---

## 📧 Questions?

- 🐛 **Bug reports**: [Open an issue](https://github.com/YOUR_USERNAME/OMP-Project/issues/new?template=bug_report.md)
- 💡 **Feature requests**: [Open an issue](https://github.com/YOUR_USERNAME/OMP-Project/issues/new?template=feature_request.md)
- 💬 **General questions**: [Start a discussion](https://github.com/YOUR_USERNAME/OMP-Project/discussions)
- 📧 **Email**: contribute@yourproject.com

---

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

<div align="center">

**Thank you for contributing! 🙏**

Your time and effort make this project better for everyone.

[Back to Top](#contributing-to-omp-platform)

</div>
