from sqlalchemy import engine_from_config
from sqlalchemy.orm import configure_mappers, sessionmaker
import zope.sqlalchemy

# Import semua model agar terdaftar di Base.metadata (untuk Alembic)
from .author import Author  # noqa: F401
from .book import Book  # noqa: F401

configure_mappers()


def get_engine(settings, prefix='sqlalchemy.'):
    return engine_from_config(settings, prefix)


def get_session_factory(engine):
    factory = sessionmaker()
    factory.configure(bind=engine)
    return factory


def get_tm_session(session_factory, transaction_manager, request=None):
    """Session SQLAlchemy yang dikelola oleh transaction manager."""
    dbsession = session_factory(info={'request': request})
    zope.sqlalchemy.register(
        dbsession, transaction_manager=transaction_manager)
    return dbsession


def includeme(config):
    """Mengaktifkan model, pyramid_tm, pyramid_retry, dan request.dbsession."""
    settings = config.get_settings()
    settings['tm.manager_hook'] = 'pyramid_tm.explicit_manager'

    config.include('pyramid_tm')
    config.include('pyramid_retry')

    dbengine = settings.get('dbengine') or get_engine(settings)
    session_factory = get_session_factory(dbengine)
    config.registry['dbsession_factory'] = session_factory

    def dbsession(request):
        session = request.environ.get('app.dbsession')
        if session is None:
            session = get_tm_session(
                session_factory, request.tm, request=request)
        return session

    config.add_request_method(dbsession, reify=True)
