from pyramid.httpexceptions import HTTPNoContent
from pyramid.view import view_config, view_defaults

from ..schemas import BookCreateSchema, BookSchema, BookUpdateSchema
from ..services import BookService
from .errors import get_json_body

book_schema = BookSchema()
books_schema = BookSchema(many=True)
create_schema = BookCreateSchema()
update_schema = BookUpdateSchema()


def _parse_int(value):
    """Mengubah query param menjadi int; None jika kosong/tidak valid."""
    try:
        return int(value) if value not in (None, '') else None
    except ValueError:
        return None


@view_defaults(renderer='json')
class BookViews:
    """Endpoint CRUD /api/v1/books."""

    def __init__(self, request):
        self.request = request
        self.db = request.dbsession

    @property
    def book_id(self):
        return int(self.request.matchdict['id'])

    @view_config(route_name='api_v1.books', request_method='GET')
    def list_books(self):
        """GET /api/v1/books?author_id=<id>&q=<judul> - daftar buku aktif."""
        params = self.request.params
        books = BookService.get_all_books(
            self.db,
            author_id=_parse_int(params.get('author_id')),
            search=params.get('q'),
        )
        return {'data': books_schema.dump(books), 'count': len(books)}

    @view_config(route_name='api_v1.books', request_method='POST')
    def create_book(self):
        """POST /api/v1/books - tambah buku (201)."""
        data = create_schema.load(get_json_body(self.request))
        book = BookService.create_book(self.db, data)
        self.request.response.status = 201
        return {'message': 'Buku berhasil ditambahkan',
                'data': book_schema.dump(book)}

    @view_config(route_name='api_v1.book', request_method='GET')
    def get_book(self):
        """GET /api/v1/books/{id} - detail buku (404 jika tidak ada)."""
        book = BookService.get_book_by_id(self.db, self.book_id)
        return {'data': book_schema.dump(book)}

    @view_config(route_name='api_v1.book', request_method='PUT')
    def update_book(self):
        """PUT /api/v1/books/{id} - partial update buku."""
        data = update_schema.load(get_json_body(self.request), partial=True)
        book = BookService.update_book(self.db, self.book_id, data)
        return {'message': 'Buku berhasil diperbarui',
                'data': book_schema.dump(book)}

    @view_config(route_name='api_v1.book', request_method='DELETE')
    def delete_book(self):
        """DELETE /api/v1/books/{id} - soft delete (204)."""
        BookService.delete_book(self.db, self.book_id)
        return HTTPNoContent()
