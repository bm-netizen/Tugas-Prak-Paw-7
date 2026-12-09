from sqlalchemy import func

from ..models import Author
from .exceptions import ConflictError, NotFoundError


class AuthorService:
    """Logika bisnis untuk Penulis (terpisah dari views)."""

    @staticmethod
    def get_all_authors(dbsession, search=None):
        """Daftar penulis aktif, opsional difilter nama (case-insensitive)."""
        query = dbsession.query(Author).filter(Author.is_active.is_(True))
        if search:
            query = query.filter(Author.name.ilike(f'%{search}%'))
        return query.order_by(Author.name).all()

    @staticmethod
    def get_author_by_id(dbsession, author_id):
        """Mengambil penulis aktif; raise NotFoundError jika tidak ada."""
        author = dbsession.get(Author, author_id)
        if author is None or not author.is_active:
            raise NotFoundError(
                f'Penulis dengan id {author_id} tidak ditemukan')
        return author

    @staticmethod
    def _ensure_email_unique(dbsession, email, exclude_id=None):
        if not email:
            return
        query = dbsession.query(Author).filter(
            func.lower(Author.email) == email.lower())
        if exclude_id is not None:
            query = query.filter(Author.id != exclude_id)
        if query.first() is not None:
            raise ConflictError(f'Email {email} sudah digunakan penulis lain')

    @staticmethod
    def create_author(dbsession, data):
        """Membuat penulis baru dari data yang sudah divalidasi schema."""
        AuthorService._ensure_email_unique(dbsession, data.get('email'))
        author = Author(**data)
        dbsession.add(author)
        dbsession.flush()
        return author

    @staticmethod
    def update_author(dbsession, author_id, data):
        """Partial update penulis."""
        author = AuthorService.get_author_by_id(dbsession, author_id)
        if 'email' in data:
            AuthorService._ensure_email_unique(
                dbsession, data['email'], exclude_id=author.id)
        for key, value in data.items():
            setattr(author, key, value)
        dbsession.flush()
        return author

    @staticmethod
    def delete_author(dbsession, author_id):
        """Soft delete penulis. Ditolak jika masih punya buku aktif."""
        author = AuthorService.get_author_by_id(dbsession, author_id)
        if author.book_count > 0:
            raise ConflictError(
                f'Penulis masih memiliki {author.book_count} buku aktif. '
                'Hapus atau pindahkan bukunya terlebih dahulu.')
        author.is_active = False
        dbsession.flush()
        return author
