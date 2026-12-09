from sqlalchemy import Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Book(BaseModel):
    """Buku. Setiap buku dimiliki satu penulis (many-to-one)."""

    __tablename__ = 'books'

    title = Column(String(200), nullable=False, index=True)
    isbn = Column(String(20), unique=True, nullable=False)
    year = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    description = Column(Text, nullable=True)
    author_id = Column(
        Integer,
        ForeignKey('authors.id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )

    author = relationship('Author', back_populates='books')

    def __repr__(self):
        return f'<Book id={self.id} title={self.title!r}>'
