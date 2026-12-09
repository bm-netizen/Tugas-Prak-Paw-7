"""Test endpoint /api/v1/authors."""
BASE = '/api/v1/authors'


def test_list_authors(testapp):
    res = testapp.get(BASE, status=200)
    assert res.json['count'] == 3
    andrea = next(a for a in res.json['data'] if a['id'] == 1)
    assert andrea['book_count'] == 2


def test_get_author_dengan_buku(testapp):
    res = testapp.get(f'{BASE}/1', status=200)
    assert len(res.json['data']['books']) == 2


def test_author_books_endpoint(testapp):
    res = testapp.get(f'{BASE}/2/books', status=200)
    assert [b['title'] for b in res.json['data']] == ['Bumi']
    testapp.get(f'{BASE}/999/books', status=404)


def test_create_update_delete_author(testapp):
    res = testapp.post_json(BASE, {'name': 'Dee Lestari',
                                   'email': 'dee@example.com'}, status=201)
    author_id = res.json['data']['id']

    res = testapp.put_json(f'{BASE}/{author_id}', {'bio': 'Supernova'},
                           status=200)
    assert res.json['data']['bio'] == 'Supernova'

    testapp.delete(f'{BASE}/{author_id}', status=204)
    testapp.get(f'{BASE}/{author_id}', status=404)


def test_create_author_email_duplikat(testapp):
    testapp.post_json(BASE, {'name': 'Andrea', 'email': 'ANDREA@example.com'},
                      status=400)


def test_create_author_validasi(testapp):
    res = testapp.post_json(BASE, {'name': 'X'}, status=400)
    assert 'name' in res.json['details']


def test_delete_author_yang_masih_punya_buku_ditolak(testapp):
    res = testapp.delete(f'{BASE}/1', status=400)
    assert 'buku aktif' in res.json['error']
    # setelah semua bukunya dihapus, penulis boleh dihapus
    testapp.delete('/api/v1/books/1', status=204)
    testapp.delete('/api/v1/books/2', status=204)
    testapp.delete(f'{BASE}/1', status=204)
