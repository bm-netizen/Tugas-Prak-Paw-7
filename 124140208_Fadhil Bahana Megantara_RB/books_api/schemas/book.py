from datetime import date

from marshmallow import (EXCLUDE, Schema, ValidationError, fields, pre_load,
                         validate, validates)

from .author import AuthorSummarySchema

ISBN_PATTERN = r'^(97[89])?\d{9}[\dX]$'


def _current_year_plus_one():
    return date.today().year + 1


class BookSchema(Schema):
    """Validasi input & serialisasi output Buku."""

    class Meta:
        unknown = EXCLUDE
        ordered = True

    id = fields.Int(dump_only=True)
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200),
        error_messages={'required': 'Judul buku wajib diisi.'},
    )
    isbn = fields.Str(
        required=True,
        validate=validate.Regexp(
            ISBN_PATTERN,
            error='ISBN harus 10 atau 13 digit (tanda hubung diperbolehkan).',
        ),
        error_messages={'required': 'ISBN wajib diisi.'},
    )
    year = fields.Int(required=True, strict=True)
    price = fields.Float(
        required=True,
        validate=validate.Range(min=0, error='Harga tidak boleh negatif.'),
    )
    stock = fields.Int(
        load_default=0,
        strict=True,
        validate=validate.Range(min=0, error='Stok tidak boleh negatif.'),
    )
    description = fields.Str(allow_none=True,
                             validate=validate.Length(max=2000))
    author_id = fields.Int(
        required=True,
        strict=True,
        load_only=True,
        error_messages={'required': 'author_id wajib diisi.'},
    )
    author = fields.Nested(AuthorSummarySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def normalize(self, data, **kwargs):
        """Rapikan input: trim string dan hapus tanda hubung pada ISBN."""
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        # bool adalah turunan int di Python (True == 1). Ubah ke string
        # agar ditolak oleh validasi angka bersama error field lain.
        for key in ('year', 'price', 'stock', 'author_id'):
            if isinstance(cleaned.get(key), bool):
                cleaned[key] = str(cleaned[key])
        for key in ('title', 'description'):
            if isinstance(cleaned.get(key), str):
                cleaned[key] = cleaned[key].strip()
        if isinstance(cleaned.get('isbn'), str):
            cleaned['isbn'] = (cleaned['isbn'].replace('-', '')
                               .replace(' ', '').upper())
        return cleaned

    @validates('year')
    def validate_year(self, value, **kwargs):
        maks = _current_year_plus_one()
        if value < 1450 or value > maks:
            raise ValidationError(f'Tahun terbit harus antara 1450-{maks}.')


class BookCreateSchema(BookSchema):
    """Schema untuk POST."""


class BookUpdateSchema(BookSchema):
    """Schema untuk PUT: semua field opsional (partial update)."""

    title = fields.Str(validate=validate.Length(min=1, max=200))
    isbn = fields.Str(validate=validate.Regexp(
        ISBN_PATTERN,
        error='ISBN harus 10 atau 13 digit (tanda hubung diperbolehkan).'))
    year = fields.Int(strict=True)
    price = fields.Float(
        validate=validate.Range(min=0, error='Harga tidak boleh negatif.'))
    stock = fields.Int(
        strict=True,
        validate=validate.Range(min=0, error='Stok tidak boleh negatif.'))
    author_id = fields.Int(strict=True, load_only=True)
