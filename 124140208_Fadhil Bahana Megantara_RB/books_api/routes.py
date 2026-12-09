def includeme(config):
    # Preflight CORS untuk semua URL. Didaftarkan paling awal agar
    # request OPTIONS tidak tertangkap route API di bawahnya.
    config.add_route('cors_preflight', '/{catch_all:.*}',
                     request_method='OPTIONS')

    config.add_route('home', '/')

    # Penulis
    config.add_route('api_v1.authors', '/api/v1/authors')
    config.add_route('api_v1.author', r'/api/v1/authors/{id:\d+}')
    config.add_route('api_v1.author_books', r'/api/v1/authors/{id:\d+}/books')

    # Buku
    config.add_route('api_v1.books', '/api/v1/books')
    config.add_route('api_v1.book', r'/api/v1/books/{id:\d+}')
