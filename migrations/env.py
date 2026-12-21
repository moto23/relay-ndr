from alembic import context

from relay_ndr.core.config import Settings
from relay_ndr.persistence import chat, inference, ledger, ndr  # noqa: F401 -- register metadata
from relay_ndr.persistence.database import Base, create_db_engine


def run_migrations_offline() -> None:
    context.configure(dialect_name="postgresql", target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_db_engine(Settings())
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
