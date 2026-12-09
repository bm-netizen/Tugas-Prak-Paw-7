from pyramid.view import view_config


@view_config(route_name='home', renderer='json')
def home(request):
    """Info API dan daftar endpoint."""
    return {
        'app': 'BooksAPI',
        'version': 'v1',
        'endpoints': {
            'authors': '/api/v1/authors',
            'author_books': '/api/v1/authors/{id}/books',
            'books': '/api/v1/books',
        },
    }
