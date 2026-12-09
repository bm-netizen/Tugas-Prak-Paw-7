"""Unit test model & relasi."""
import pytest
from sqlalchemy.exc import IntegrityError

from books_api.models import Author, Book


def test_author_model_defaults(dbsession):
    author = Author(name='Dee Lestari', email='dee@example.com')
    dbsession.add(author)
    dbsession.flush()

    assert author.id is not None
    assert author.created_at is not None
    assert author.is_active is True
    assert author.book_count == 0


def test_relasi_author_books(dbsession):
    author = Author(name='Tere Liye')
    dbsession.add(author)
    dbsession.flush()
    dbsession.add_all([
        Book(title='Bumi', isbn='9786020332956', year=2014, price=1,
             author_id=author.id),
        Book(title='Bulan', isbn='9786020314112', year=2015, price=1,
             author_id=author.id),
    ])
    dbsession.flush()
    dbsession.refresh(author)

    assert [b.title for b in author.books] == ['Bulan', 'Bumi']
    assert author.books[0].author is author
    assert author.book_count == 2


def test_book_wajib_punya_author_valid(dbsession):
    dbsession.add(Book(title='Yatim', isbn='9780000000001', year=2020,
                       price=1, author_id=999))
    with pytest.raises(IntegrityError):
        dbsession.flush()
