"""Fixture pytest: database SQLite sementara untuk setiap test."""
import pytest
import transaction
import webtest
from sqlalchemy import create_engine, event

from books_api import main
from books_api.models import get_session_factory, get_tm_session
from books_api.models.meta import Base
from books_api.scripts.initialize_db import seed


def _enable_sqlite_fk(engine):
    """SQLite tidak menegakkan foreign key kecuali diaktifkan."""
    @event.listens_for(engine, 'connect')
    def _set_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()


@pytest.fixture
def db_url(tmp_path):
    return f"sqlite:///{tmp_path / 'test.sqlite'}"


@pytest.fixture
def engine(db_url):
    engine = create_engine(db_url)
    _enable_sqlite_fk(engine)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def dbsession(engine):
    """Session untuk unit test model/service (di-rollback di akhir)."""
    tm = transaction.TransactionManager(explicit=True)
    tm.begin()
    session = get_tm_session(get_session_factory(engine), tm)
    yield session
    tm.abort()


@pytest.fixture
def testapp(engine, db_url):
    """Aplikasi WebTest dengan data awal dari initialize_db.seed()."""
    with transaction.manager:
        session = get_tm_session(get_session_factory(engine),
                                 transaction.manager)
        seed(session)

    app = main({'__file__': 'testing.ini'}, **{
        'sqlalchemy.url': db_url,
        'retry.attempts': '1',
        'dbengine': engine,
    })
    return webtest.TestApp(app)


@pytest.fixture
def valid_book():
    return {
        'title': 'Pulang',
        'isbn': '978-602-0822-12-9',
        'year': 2015,
        'price': 95000,
        'stock': 5,
        'author_id': 2,
    }
