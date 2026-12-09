from pyramid.httpexceptions import HTTPNoContent
from pyramid.view import view_config, view_defaults

from ..schemas import AuthorCreateSchema, AuthorSchema, AuthorUpdateSchema
from ..schemas import BookSchema
from ..services import AuthorService, BookService
from .errors import get_json_body

author_schema = AuthorSchema()
authors_schema = AuthorSchema(many=True)
create_schema = AuthorCreateSchema()
update_schema = AuthorUpdateSchema()
books_schema = BookSchema(many=True)


@view_defaults(renderer='json')
class AuthorViews:
    """Endpoint CRUD /api/v1/authors."""

    def __init__(self, request):
        self.request = request
        self.db = request.dbsession

    @property
    def author_id(self):
        return int(self.request.matchdict['id'])

    @view_config(route_name='api_v1.authors', request_method='GET')
    def list_authors(self):
        """GET /api/v1/authors?q=<nama> - daftar penulis aktif."""
        search = self.request.params.get('q')
        authors = AuthorService.get_all_authors(self.db, search=search)
        return {'data': authors_schema.dump(authors), 'count': len(authors)}

    @view_config(route_name='api_v1.authors', request_method='POST')
    def create_author(self):
        """POST /api/v1/authors - tambah penulis (201)."""
        data = create_schema.load(get_json_body(self.request))
        author = AuthorService.create_author(self.db, data)
        self.request.response.status = 201
        return {'message': 'Penulis berhasil ditambahkan',
                'data': author_schema.dump(author)}

    @view_config(route_name='api_v1.author', request_method='GET')
    def get_author(self):
        """GET /api/v1/authors/{id} - detail penulis beserta bukunya."""
        author = AuthorService.get_author_by_id(self.db, self.author_id)
        result = author_schema.dump(author)
        result['books'] = books_schema.dump(author.active_books)
        return {'data': result}

    @view_config(route_name='api_v1.author', request_method='PUT')
    def update_author(self):
        """PUT /api/v1/authors/{id} - partial update penulis."""
        data = update_schema.load(get_json_body(self.request), partial=True)
        author = AuthorService.update_author(self.db, self.author_id, data)
        return {'message': 'Penulis berhasil diperbarui',
                'data': author_schema.dump(author)}

    @view_config(route_name='api_v1.author', request_method='DELETE')
    def delete_author(self):
        """DELETE /api/v1/authors/{id} - soft delete (204)."""
        AuthorService.delete_author(self.db, self.author_id)
        return HTTPNoContent()

    @view_config(route_name='api_v1.author_books', request_method='GET')
    def author_books(self):
        """GET /api/v1/authors/{id}/books - buku milik seorang penulis."""
        AuthorService.get_author_by_id(self.db, self.author_id)
        books = BookService.get_all_books(self.db, author_id=self.author_id)
        return {'data': books_schema.dump(books), 'count': len(books)}
