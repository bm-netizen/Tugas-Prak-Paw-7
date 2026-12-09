"""Unit test validasi Marshmallow."""
import pytest
from marshmallow import ValidationError

from books_api.schemas import (AuthorCreateSchema, BookCreateSchema,
                               BookUpdateSchema)


def test_book_schema_normalisasi_isbn(valid_book):
    data = BookCreateSchema().load(valid_book)
    assert data['isbn'] == '9786020822129'
    assert data['stock'] == 5


def test_book_schema_menolak_data_tidak_valid():
    with pytest.raises(ValidationError) as err:
        BookCreateSchema().load({'title': '', 'isbn': '12', 'year': 1000,
                                 'price': -1, 'stock': -3, 'author_id': True})
    assert set(err.value.messages) >= {'title', 'isbn', 'price', 'stock',
                                       'author_id'}


def test_book_schema_field_wajib():
    with pytest.raises(ValidationError) as err:
        BookCreateSchema().load({})
    assert set(err.value.messages) == {'title', 'isbn', 'year', 'price',
                                       'author_id'}


def test_book_update_schema_partial():
    assert BookUpdateSchema().load({'stock': 10}, partial=True) == {
        'stock': 10}


def test_author_schema_email():
    data = AuthorCreateSchema().load({'name': '  Dee ', 'email': 'A@B.COM'})
    assert data == {'name': 'Dee', 'email': 'a@b.com'}
    with pytest.raises(ValidationError):
        AuthorCreateSchema().load({'name': 'Dee', 'email': 'salah'})
