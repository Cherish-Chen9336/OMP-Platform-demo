"""
Alembic Environment Configuration

This file is executed whenever Alembic is run.
It configures how migrations are generated and applied.

Key Concepts:
- Alembic uses this to connect to the database
- It imports all models so Alembic can detect schema changes
- Autogenerate feature compares models to database and generates migrations
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context

# Import your app's configuration and models
from app.core.config import settings
from app.core.database import Base

# Import all models here so Alembic can detect them
# This is crucial for autogenerate to work!
# The noqa: F401 comment tells linters to ignore "imported but unused" warnings
from app.models import (  # noqa: F401
    User,
    Vendor, ProductSKU, PricingPolicy,
    Customer, Contact, Opportunity,
    Order, OrderItem,
    Resource, ResourceTag,
    VendorBill, CustomerBill, Reconciliation,
    AccountReceivable, Payment, Invoice,
)


# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set the SQLAlchemy URL from our app settings
# This overrides the sqlalchemy.url in alembic.ini
config.set_main_option("sqlalchemy.url", str(settings.DATABASE_URL))

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well. By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.
    
    Use case: Generate SQL scripts without connecting to database
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.
    
    Use case: Apply migrations to actual database
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # Optional: Compare types when autogenerating
            compare_type=True,
            # Optional: Compare server default values
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# Determine which mode to run
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
