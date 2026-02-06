# Backend Scripts

This directory contains utility scripts for database management, testing, and development.

---

## 📜 Available Scripts

### `seed_demo_data.py`

Seeds the database with demo data for testing and demonstration.

#### What It Creates

- **1 Admin User**
  - Email: `test@omp.com`
  - Password: `Test123456`
  - Role: Superuser

- **4 Cloud Vendors**
  - Amazon Web Services (AWS001)
  - Google Cloud Platform (GCP001)
  - Microsoft Azure (AZR001)
  - Alibaba Cloud (ALI001)

- **7 Product SKUs**
  - Compute instances
  - Storage services
  - Database services

- **3 Demo Customers**
  - Enterprise customer (VIP level)
  - SMB customers (Standard level)
  - Various industries

- **4 Customer Contacts**
  - Primary contacts for each customer
  - IT directors, CFOs, CTOs

- **2 Sales Opportunities**
  - Cloud migration project
  - Infrastructure expansion

- **2 Sample Orders**
  - Multi-item orders with margin calculations
  - Different billing cycles

- **2 Pricing Policies**
  - Volume discount policy
  - Quarterly rebate program

#### Usage

```bash
# Navigate to backend directory
cd backend

# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Make sure database migrations are up to date
alembic upgrade head

# Run the seed script
python scripts/seed_demo_data.py

# Follow the prompts (type 'yes' to confirm)
```

#### ⚠️ Warning

**This script will DELETE all existing data before seeding!**

Only use in:
- ✅ Local development environments
- ✅ Testing environments
- ✅ Demo environments

Never use in:
- ❌ Production environments
- ❌ Staging with real customer data
- ❌ Any environment with important data

#### Safety Features

- **Confirmation prompt**: Requires typing "yes" to proceed
- **Preserves admin user**: Won't delete the test admin account
- **Transaction safety**: Uses database transactions (rollback on error)
- **Error logging**: Prints detailed error messages if something fails

#### Customization

To modify the demo data:

1. **Edit the script**: `scripts/seed_demo_data.py`
2. **Modify data functions**:
   - `create_vendors()` - Add/remove/modify vendors
   - `create_product_skus()` - Change product catalog
   - `create_customers()` - Customize customers
   - `create_orders()` - Adjust order scenarios
3. **Change credentials**:
   - In `create_admin_user()`, modify email/password
4. **Adjust quantities**:
   - In `create_orders()`, change quantities and prices

---

## 🔮 Future Scripts (Planned)

### `export_data.py` (Planned)
Export database to JSON/CSV for backup or migration.

```bash
python scripts/export_data.py --output backup.json
```

### `import_vendor_bills.py` (Planned)
Import vendor billing data from CSV files.

```bash
python scripts/import_vendor_bills.py --file bills.csv --vendor AWS001
```

### `calculate_monthly_margins.py` (Planned)
Calculate and report monthly margin statistics.

```bash
python scripts/calculate_monthly_margins.py --month 2026-02
```

### `send_payment_reminders.py` (Planned)
Send email reminders for overdue payments.

```bash
python scripts/send_payment_reminders.py --days-overdue 7
```

---

## 💡 Creating New Scripts

When adding new scripts to this directory:

### 1. Use the Template

```python
"""
Script Name - Brief Description

Detailed description of what this script does.

Usage:
    cd backend
    source venv/bin/activate
    python scripts/your_script.py [arguments]
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import SessionLocal
from app.models import YourModel

def main():
    """Main function."""
    db = SessionLocal()
    
    try:
        # Your logic here
        print("✅ Script completed successfully")
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
```

### 2. Follow Best Practices

- ✅ Add comprehensive docstring at the top
- ✅ Include usage instructions
- ✅ Use proper error handling (try/except/finally)
- ✅ Add confirmation prompts for destructive operations
- ✅ Print progress messages
- ✅ Use database transactions
- ✅ Close database connections properly
- ✅ Add type hints
- ✅ Document in this README

### 3. Testing

Before committing a new script:
- Test it with real data
- Test error scenarios
- Verify it doesn't delete unintended data
- Check performance with large datasets
- Document any prerequisites

---

## 🛠️ Development Tips

### Running Scripts from IDE

**VS Code:**
Add to `.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Run Seed Script",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/backend/scripts/seed_demo_data.py",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}/backend",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/backend"
      }
    }
  ]
}
```

### Debugging Scripts

```python
# Add breakpoint
import pdb; pdb.set_trace()

# Or use logging
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Debug message")
```

### Making Scripts Executable

```bash
# Add shebang to script
#!/usr/bin/env python3

# Make executable
chmod +x scripts/seed_demo_data.py

# Run without 'python' prefix
./scripts/seed_demo_data.py
```

---

## 📚 Resources

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [Python argparse Tutorial](https://docs.python.org/3/howto/argparse.html)

---

## 🤝 Contributing

If you create a useful script, please:
1. Document it in this README
2. Add usage examples
3. Include error handling
4. Add confirmation prompts for destructive operations
5. Submit a pull request

---

<div align="center">

**Questions?**

📧 Email: support@yourproject.com  
🐛 [Report Issues](https://github.com/YOUR_USERNAME/OMP-Project/issues)

</div>
