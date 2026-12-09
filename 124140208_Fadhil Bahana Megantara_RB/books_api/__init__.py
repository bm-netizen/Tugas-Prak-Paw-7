"""App factory BooksAPI."""
import datetime

from pyramid.config import Configurator
from pyramid.events import NewResponse
from pyramid.renderers import JSON

from .config import get_database_url, use_ini_database_url


def add_cors_headers(event):
    """Menambahkan header CORS ke setiap response (untuk frontend React)."""
    event.response.headers.update({
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, Authorization',
        'Access-Control-Max-Age': '3600',
    })


def main(global_config, **settings):
    """This function returns a Pyramid WSGI application."""
    config_file = (global_config or {}).get('__file__', '')
    if not use_ini_database_url(settings.get('sqlalchemy.url'), config_file):
        settings['sqlalchemy.url'] = get_database_url()

    with Configurator(settings=settings) as config:
        json_renderer = JSON()
        json_renderer.add_adapter(
            datetime.datetime, lambda obj, request: obj.isoformat())
        config.add_renderer('json', json_renderer)

        config.add_subscriber(add_cors_headers, NewResponse)

        config.include('.models')
        config.include('.routes')
        config.scan()
    return config.make_wsgi_app()
