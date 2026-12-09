from marshmallow import EXCLUDE, Schema, fields, pre_load, validate


class AuthorSchema(Schema):
    """Validasi input & serialisasi output Penulis."""

    class Meta:
        unknown = EXCLUDE  # field tak dikenal diabaikan
        ordered = True

    id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
        error_messages={'required': 'Nama penulis wajib diisi.'},
    )
    email = fields.Email(allow_none=True, validate=validate.Length(max=120))
    bio = fields.Str(allow_none=True, validate=validate.Length(max=1000))
    book_count = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def strip_strings(self, data, **kwargs):
        """Hapus spasi di awal/akhir string; string kosong -> None."""
        if not isinstance(data, dict):
            return data
        cleaned = dict(data)
        for key in ('name', 'email', 'bio'):
            value = cleaned.get(key)
            if isinstance(value, str):
                value = value.strip()
                cleaned[key] = value if value or key == 'name' else None
        if isinstance(cleaned.get('email'), str):
            cleaned['email'] = cleaned['email'].lower()
        return cleaned


class AuthorCreateSchema(AuthorSchema):
    """Schema untuk POST (name wajib)."""


class AuthorUpdateSchema(AuthorSchema):
    """Schema untuk PUT: semua field opsional (partial update)."""

    name = fields.Str(validate=validate.Length(min=2, max=100))


class AuthorSummarySchema(Schema):
    """Ringkasan penulis untuk ditampilkan di dalam data buku."""

    id = fields.Int()
    name = fields.Str()
