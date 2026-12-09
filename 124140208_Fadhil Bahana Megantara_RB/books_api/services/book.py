from sqlalchemy.orm import joinedload

from ..models import Book
from .author import AuthorService
from .exceptions import ConflictError, NotFoundError


class BookService:
    """Logika bisnis untuk Buku (terpisah dari views)."""

    @staticmethod
    def get_all_books(dbsession, author_id=None, search=None):
        """Daftar buku aktif dengan filter opsional.

        Args:
            dbsession: Session SQLAlchemy.
            author_id (int | None): Filter berdasarkan penulis.
            search (str | None): Cari di judul (case-insensitive).
        """
        query = (dbsession.query(Book)
                 .options(joinedload(Book.author))
                 .filter(Book.is_active.is_(True)))
        if author_id is not None:
            query = query.filter(Book.author_id == author_id)
        if search:
            query = query.filter(Book.title.ilike(f'%{search}%'))
        return query.order_by(Book.title).all()

    @staticmethod
    def get_book_by_id(dbsession, book_id):
        """Mengambil buku aktif; raise NotFoundError jika tidak ada."""
        book = dbsession.get(Book, book_id)
        if book is None or not book.is_active:
            raise NotFoundError(f'Buku dengan id {book_id} tidak ditemukan')
        return book

    @staticmethod
    def get_book_by_isbn(dbsession, isbn):
        return dbsession.query(Book).filter(Book.isbn == isbn).first()

    @staticmethod
    def _ensure_isbn_unique(dbsession, isbn, exclude_id=None):
        existing = BookService.get_book_by_isbn(dbsession, isbn)
        if existing is not None and existing.id != exclude_id:
            raise ConflictError(f'ISBN {isbn} sudah terdaftar')

    @staticmethod
    def _ensure_author_exists(dbsession, author_id):
        try:
            AuthorService.get_author_by_id(dbsession, author_id)
        except NotFoundError as exc:
            # author_id yang salah adalah kesalahan input -> 400
            raise ConflictError(
                exc.message, details={'author_id': [exc.message]}) from exc

    @staticmethod
    def create_book(dbsession, data):
        """Membuat buku baru dari data yang sudah divalidasi schema."""
        BookService._ensure_author_exists(dbsession, data['author_id'])
        BookService._ensure_isbn_unique(dbsession, data['isbn'])
        book = Book(**data)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)  # muat relasi author
        return book

    @staticmethod
    def update_book(dbsession, book_id, data):
        """Partial update buku."""
        book = BookService.get_book_by_id(dbsession, book_id)
        if 'author_id' in data:
            BookService._ensure_author_exists(dbsession, data['author_id'])
        if 'isbn' in data:
            BookService._ensure_isbn_unique(
                dbsession, data['isbn'], exclude_id=book.id)
        for key, value in data.items():
            setattr(book, key, value)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def delete_book(dbsession, book_id):
        """Soft delete: tandai is_active = False."""
        book = BookService.get_book_by_id(dbsession, book_id)
        book.is_active = False
        dbsession.flush()
        return book
