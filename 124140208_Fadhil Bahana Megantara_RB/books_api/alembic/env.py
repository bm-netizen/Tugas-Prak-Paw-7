"""Alembic environment untuk BooksAPI."""
from alembic import context
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import create_engine

from books_api.config import get_database_url, use_ini_database_url
from books_api.models.meta import Base

config = context.config
setup_logging(config.config_file_name)
settings = get_appsettings(config.config_file_name)

# Pakai URL dari .ini hanya untuk testing/SQLite; selain itu dari .env
ini_url = settings.get('sqlalchemy.url')
if use_ini_database_url(ini_url, config.config_file_name):
    DATABASE_URL = ini_url
else:
    DATABASE_URL = get_database_url()

target_metadata = Base.metadata


def run_migrations_offline():
    """Mode offline: hanya menghasilkan SQL tanpa koneksi database."""
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Mode online: menjalankan migrasi langsung ke database."""
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=connection.dialect.name == 'sqlite',
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
