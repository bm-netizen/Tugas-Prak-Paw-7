"""Mengisi data awal penulis & buku.

Jalankan:  python -m books_api.scripts.initialize_db [development.ini]
"""
import sys

import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy.exc import OperationalError

from ..config import get_database_url, use_ini_database_url
from ..models import Author, Book, get_engine, get_session_factory
from ..models import get_tm_session

SEED_DATA = [
    {
        'author': {'name': 'Andrea Hirata', 'email': 'andrea@example.com',
                   'bio': 'Penulis tetralogi Laskar Pelangi.'},
        'books': [
            {'title': 'Laskar Pelangi', 'isbn': '9789793062792',
             'year': 2005, 'price': 89000, 'stock': 12},
            {'title': 'Sang Pemimpi', 'isbn': '9789793062921',
             'year': 2006, 'price': 79000, 'stock': 8},
        ],
    },
    {
        'author': {'name': 'Tere Liye', 'email': 'tereliye@example.com',
                   'bio': 'Penulis novel populer Indonesia.'},
        'books': [
            {'title': 'Bumi', 'isbn': '9786020332956',
             'year': 2014, 'price': 105000, 'stock': 20},
        ],
    },
    {
        'author': {'name': 'Robert C. Martin', 'email': 'unclebob@example.com',
                   'bio': 'Software engineer, penulis Clean Code.'},
        'books': [
            {'title': 'Clean Code', 'isbn': '9780132350884',
             'year': 2008, 'price': 650000, 'stock': 3,
             'description': 'A Handbook of Agile Software Craftsmanship'},
        ],
    },
]


def seed(dbsession):
    """Menambah data awal; data yang sudah ada (email/ISBN sama) dilewati.

    Returns:
        tuple[int, int]: (jumlah penulis baru, jumlah buku baru)
    """
    new_authors = new_books = 0
    for entry in SEED_DATA:
        author = dbsession.query(Author).filter_by(
            email=entry['author']['email']).first()
        if author is None:
            author = Author(**entry['author'])
            dbsession.add(author)
            dbsession.flush()
            new_authors += 1
        for book_data in entry['books']:
            if dbsession.query(Book).filter_by(
                    isbn=book_data['isbn']).first() is None:
                dbsession.add(Book(author_id=author.id, **book_data))
                new_books += 1
    return new_authors, new_books


def main(argv=sys.argv):
    config_uri = argv[1] if len(argv) > 1 else 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    if not use_ini_database_url(settings.get('sqlalchemy.url'), config_uri):
        settings['sqlalchemy.url'] = get_database_url()

    engine = get_engine(settings)
    session_factory = get_session_factory(engine)
    try:
        with transaction.manager:
            dbsession = get_tm_session(session_factory, transaction.manager)
            authors, books = seed(dbsession)
        print(f'Seeding selesai: {authors} penulis & {books} buku baru.')
    except OperationalError as exc:
        print('Gagal terhubung ke database. Periksa konfigurasi .env '
              f'dan pastikan PostgreSQL berjalan.\n{exc}')
        sys.exit(1)


if __name__ == '__main__':
    main()
