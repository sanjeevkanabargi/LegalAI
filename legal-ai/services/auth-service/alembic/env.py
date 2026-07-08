"""Alembic environment configuration."""

import os
from logging.config import fileConfig

from sqlalchemy import create_engine, pool

from app.config import settings
from app.database import Base

# Import alembic context
from alembic import context

# Set up config
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata
target_metadata = Base.metadata


def run_migrations_online():
    """Run migrations in online mode."""
    connectable = create_engine(
        settings.database.url.replace("postgresql://", "postgresql+psycopg2://"),
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    context.configure(
        url=settings.database.url.replace("postgresql://", "postgresql+psycopg2://"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()
else:
    run_migrations_online()