# BooksAPI — Tugas Pertemuan 7 (SQLAlchemy, Alembic & Pyramid)

**Nama:** Fadhil Bahana Megantara
**NIM:** 124140208
**Kelas:** RB

REST API untuk mengelola **Penulis (Author)** dan **Buku (Book)**. Strukturnya mengikuti studi kasus ProductsAPI di modul: Pyramid, SQLAlchemy ORM, PostgreSQL, Alembic, Marshmallow, dan service layer.

## Relasi Model

```
authors (1) ───────< (N) books
  id  PK                id         PK
  name                  title
  email  UNIQUE         isbn       UNIQUE
  bio                   year, price, stock, description
  is_active             author_id  FK → authors.id (ON DELETE RESTRICT)
  created_at            is_active
  updated_at            created_at, updated_at
```

- **One-to-many:** satu `Author` memiliki banyak `Book`. Foreign key `books.author_id` mengarah ke `authors.id`.
- Relasi dua arah dengan `relationship(..., back_populates=...)`: `author.books` dan `book.author`.
- Kedua model mewarisi `BaseModel` (abstrak) yang berisi `id`, `is_active`, `created_at`, dan `updated_at` (UTC).
- **Soft delete:** data tidak benar-benar dihapus, hanya ditandai `is_active = False`.
- **Aturan bisnis:**
  - Penulis yang masih punya buku aktif tidak bisa dihapus (400).
  - Buku hanya bisa dibuat untuk penulis yang ada (400).
  - ISBN dan email harus unik (400).

## Arsitektur & Struktur Folder

```
124140208_Fadhil Bahana Megantara_RB/
├── development.ini / production.ini / testing.ini
├── pytest.ini, setup.py, MANIFEST.in
├── .env.example                 # contoh konfigurasi (.env tidak di-commit)
├── books_api/
│   ├── __init__.py              # app factory: JSON renderer, CORS, include
│   ├── config.py                # get_database_url() dari .env (URL.create)
│   ├── routes.py
│   ├── models/                  # meta.py, base.py, author.py, book.py
│   ├── schemas/                 # validasi Marshmallow (author.py, book.py)
│   ├── services/                # logika bisnis (author.py, book.py, exceptions.py)
│   ├── views/                   # author.py, book.py, errors.py, cors.py, default.py
│   ├── scripts/initialize_db.py # seeding data awal
│   └── alembic/                 # env.py + versions/ (migrasi)
└── tests/                       # pytest (model, schema, endpoint)
```

Alur request: **View** (menerima HTTP) → **Schema** (validasi input) → **Service** (logika bisnis dan query database) → **Schema** (serialisasi output) → JSON.

Error ditangani terpusat oleh exception view di `views/errors.py`:

| Error | Status |
|---|---|
| `ValidationError` (Marshmallow) | 400 |
| Body bukan JSON | 400 |
| `ConflictError` | 400 |
| `NotFoundError` | 404 |

Dengan begitu, view tetap ringkas.

## Endpoint

| Method | URL | Keterangan | Status |
|---|---|---|---|
| GET | `/api/v1/authors?q=` | Daftar penulis aktif (cari nama) | 200 |
| POST | `/api/v1/authors` | Tambah penulis | 201 / 400 |
| GET | `/api/v1/authors/{id}` | Detail penulis + daftar bukunya | 200 / 404 |
| PUT | `/api/v1/authors/{id}` | Update sebagian | 200 / 400 / 404 |
| DELETE | `/api/v1/authors/{id}` | Soft delete (ditolak jika masih punya buku) | 204 / 400 / 404 |
| GET | `/api/v1/authors/{id}/books` | Buku milik penulis | 200 / 404 |
| GET | `/api/v1/books?author_id=&q=` | Daftar buku aktif (filter penulis / cari judul) | 200 |
| POST | `/api/v1/books` | Tambah buku | 201 / 400 |
| GET | `/api/v1/books/{id}` | Detail buku (beserta penulis) | 200 / 404 |
| PUT | `/api/v1/books/{id}` | Update sebagian | 200 / 400 / 404 |
| DELETE | `/api/v1/books/{id}` | Soft delete | 204 / 404 |

### Validasi (Marshmallow)

- **Author:** `name` 2–100 karakter (wajib), `email` harus format email valid (disimpan huruf kecil), `bio` maksimal 1000 karakter.
- **Book:**
  - `title` 1–200 karakter
  - `isbn` 10/13 digit (tanda hubung otomatis dihapus)
  - `year` 1450 s.d. tahun depan
  - `price` ≥ 0, `stock` ≥ 0 (default 0)
  - `author_id` wajib, berupa integer
- Field read-only (`id`, `created_at`, `updated_at`, `book_count`, `author`) bersifat `dump_only`. Field tak dikenal diabaikan (`EXCLUDE`).
- Schema `...UpdateSchema` dipakai dengan `partial=True` untuk PUT.

## Instalasi & Konfigurasi

### 1. Buat database PostgreSQL

```sql
CREATE USER pyramid_user WITH PASSWORD 'pyramid_pass';
CREATE DATABASE books_db OWNER pyramid_user;
```

Atau dengan Docker:

```bash
docker run --name books-postgres -e POSTGRES_USER=pyramid_user -e POSTGRES_PASSWORD=pyramid_pass -e POSTGRES_DB=books_db -p 5432:5432 -d postgres:16
```

### 2. Virtual environment & dependensi

```bash
python -m venv venv
# Windows: venv\Scripts\activate    Linux/macOS: source venv/bin/activate
pip install --upgrade pip setuptools
pip install -e ".[testing]"
```

### 3. Konfigurasi `.env`

```bash
cp .env.example .env     # Windows: copy .env.example .env
```

Isi `.env`:

```env
DB_USER=pyramid_user
DB_PASSWORD=pyramid_pass
DB_HOST=localhost
DB_PORT=5432
DB_NAME=books_db
APP_SECRET=ganti-dengan-string-acak
DEBUG=true
```

URL database dibangun oleh `books_api/config.py` dengan `URL.create`, sehingga password yang mengandung karakter khusus tetap aman.

### 4. Migrasi Alembic

```bash
alembic -c development.ini upgrade head
```

File migrasi sudah tersedia di `books_api/alembic/versions/`. Migrasi itu dibuat dengan:

```bash
alembic -c development.ini revision --autogenerate -m "create authors and books tables"
```

Perintah berguna lainnya: `alembic -c development.ini current`, `alembic -c development.ini history`, dan `alembic -c development.ini downgrade -1`.

### 5. Data awal

```bash
python -m books_api.scripts.initialize_db development.ini
```

Script ini menambahkan 3 penulis dan 4 buku. Data yang sudah ada dilewati.

### 6. Jalankan server

```bash
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`.

### 7. Jalankan unit test

```bash
pytest
```

Test memakai SQLite sementara, jadi tidak perlu PostgreSQL dan tidak mengubah data asli. Ada 28 test:

- `test_books.py` (13): seluruh endpoint buku, termasuk 400/404 dan CORS
- `test_authors.py` (7): seluruh endpoint penulis dan aturan hapus
- `test_models.py` (3): default model, relasi, dan foreign key
- `test_schemas.py` (5): validasi Marshmallow

```
============================== 28 passed in 0.85s ==============================
```

## Contoh Pengujian cURL

```bash
curl http://localhost:6543/api/v1/books
curl "http://localhost:6543/api/v1/books?author_id=1"
curl http://localhost:6543/api/v1/authors/1

curl -X POST http://localhost:6543/api/v1/books -H "Content-Type: application/json" \
  -d '{"title": "Pulang", "isbn": "978-602-0822-12-9", "year": 2015, "price": 95000, "stock": 5, "author_id": 2}'

curl -X PUT http://localhost:6543/api/v1/books/5 -H "Content-Type: application/json" -d '{"stock": 7}'
curl -X DELETE http://localhost:6543/api/v1/books/5 -i

curl -X POST http://localhost:6543/api/v1/authors -H "Content-Type: application/json" \
  -d '{"name": "Dee Lestari", "email": "dee@example.com"}'
```

Contoh respons:

```json
// POST /api/v1/books -> 201
{"message": "Buku berhasil ditambahkan",
 "data": {"id": 5, "title": "Pulang", "isbn": "9786020822129", "year": 2015, "price": 95000.0,
          "stock": 5, "description": null, "author": {"id": 2, "name": "Tere Liye"}, "...": "..."}}

// POST /api/v1/books dengan data salah -> 400
{"error": "Validasi gagal",
 "details": {"isbn": ["ISBN harus 10 atau 13 digit (tanda hubung diperbolehkan)."],
             "price": ["Harga tidak boleh negatif."]}}

// DELETE /api/v1/authors/1 (masih punya buku) -> 400
{"error": "Penulis masih memiliki 2 buku aktif. Hapus atau pindahkan bukunya terlebih dahulu."}
```

## Frontend React (Bonus)

Bonus frontend React tidak dikerjakan. CORS sudah diaktifkan di backend (subscriber `NewResponse` dan route preflight `OPTIONS`), jadi API siap dipakai frontend.

## Screenshot

### Server berjalan

![pserve berjalan](screenshots/pserve.png)

### Pengujian endpoint (cURL)

**GET** — daftar buku, filter `author_id`, dan detail penulis:

![GET](screenshots/curl_get.png)

**POST, PUT, DELETE** — tambah buku, ubah stok, dan hapus buku (soft delete, `204 No Content`):

![POST, PUT, DELETE](screenshots/curl_crud.png)

**Validasi gagal (400)** — ISBN tidak valid, field wajib kosong, dan harga negatif:

![Validasi gagal](screenshots/curl_validasi.png)

### Hasil pytest

28 test lulus.

![Daftar test](screenshots/pytest_daftar.png)
![Ringkasan pytest](screenshots/pytest_ringkasan.png)
