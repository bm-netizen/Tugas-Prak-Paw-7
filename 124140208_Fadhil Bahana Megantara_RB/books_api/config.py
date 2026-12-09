"""Membaca konfigurasi database dari file .env."""
import os

from dotenv import load_dotenv
from sqlalchemy.engine import URL

# Cari .env di root proyek (satu level di atas paket books_api)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(PROJECT_ROOT, '.env'))


def get_database_url():
    """Membangun URL PostgreSQL dari variabel environment.

    ``URL.create`` dipakai agar karakter khusus pada password
    (mis. @, #, %) di-escape dengan benar.

    Returns:
        str: URL koneksi SQLAlchemy.
    """
    url = URL.create(
        drivername='postgresql+psycopg2',
        username=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', ''),
        host=os.getenv('DB_HOST', 'localhost'),
        port=int(os.getenv('DB_PORT', '5432')),
        database=os.getenv('DB_NAME', 'books_db'),
    )
    return url.render_as_string(hide_password=False)


def use_ini_database_url(url, config_file=''):
    """True jika URL dari file .ini harus dipakai apa adanya.

    Dipakai saat testing (testing.ini / SQLite) agar tidak
    menyentuh database PostgreSQL.
    """
    return (url or '').startswith('sqlite') or 'testing' in (config_file or '')
