"""Test endpoint /api/v1/books."""
BASE = '/api/v1/books'


def test_list_books(testapp):
    res = testapp.get(BASE, status=200)
    assert res.json['count'] == 4
    assert res.json['data'][0]['author']['name']


def test_list_books_filter(testapp):
    res = testapp.get(BASE, params={'author_id': 1}, status=200)
    assert {b['title'] for b in res.json['data']} == {'Laskar Pelangi',
                                                      'Sang Pemimpi'}
    res = testapp.get(BASE, params={'q': 'clean'}, status=200)
    assert res.json['count'] == 1


def test_get_book(testapp):
    res = testapp.get(f'{BASE}/1', status=200)
    assert res.json['data']['title'] == 'Laskar Pelangi'
    assert res.json['data']['author'] == {'id': 1, 'name': 'Andrea Hirata'}


def test_get_book_404(testapp):
    res = testapp.get(f'{BASE}/999', status=404)
    assert 'tidak ditemukan' in res.json['error']


def test_create_book(testapp, valid_book):
    res = testapp.post_json(BASE, valid_book, status=201)
    data = res.json['data']
    assert data['isbn'] == '9786020822129'
    assert data['author']['name'] == 'Tere Liye'
    assert testapp.get(BASE).json['count'] == 5


def test_create_book_validasi_400(testapp):
    res = testapp.post_json(BASE, {'title': 'X', 'price': -1}, status=400)
    assert 'price' in res.json['details']
    assert 'isbn' in res.json['details']


def test_create_book_isbn_duplikat_400(testapp, valid_book):
    valid_book['isbn'] = '9789793062792'
    res = testapp.post_json(BASE, valid_book, status=400)
    assert 'sudah terdaftar' in res.json['error']


def test_create_book_author_tidak_ada_400(testapp, valid_book):
    valid_book['author_id'] = 99
    testapp.post_json(BASE, valid_book, status=400)


def test_create_book_body_bukan_json(testapp):
    testapp.post(BASE, 'bukan json', content_type='application/json',
                 status=400)


def test_update_book(testapp):
    res = testapp.put_json(f'{BASE}/1', {'stock': 99, 'price': 90000},
                           status=200)
    assert res.json['data']['stock'] == 99
    assert testapp.get(f'{BASE}/1').json['data']['price'] == 90000


def test_update_book_pindah_author(testapp):
    res = testapp.put_json(f'{BASE}/1', {'author_id': 2}, status=200)
    assert res.json['data']['author']['id'] == 2


def test_delete_book_soft_delete(testapp):
    testapp.delete(f'{BASE}/1', status=204)
    testapp.get(f'{BASE}/1', status=404)
    assert testapp.get(BASE).json['count'] == 3
    testapp.delete(f'{BASE}/1', status=404)


def test_cors_preflight(testapp):
    res = testapp.options(BASE, status=204)
    assert res.headers['Access-Control-Allow-Origin'] == '*'
