from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Author(BaseModel):
    """Penulis. Satu penulis memiliki banyak buku (one-to-many)."""

    __tablename__ = 'authors'

    name = Column(String(100), nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=True)
    bio = Column(Text, nullable=True)

    books = relationship(
        'Book',
        back_populates='author',
        order_by='Book.title',
    )

    @property
    def active_books(self):
        """list[Book]: Buku milik penulis yang belum dihapus."""
        return [book for book in self.books if book.is_active]

    @property
    def book_count(self):
        """int: Jumlah buku aktif."""
        return len(self.active_books)

    def __repr__(self):
        return f'<Author id={self.id} name={self.name!r}>'
