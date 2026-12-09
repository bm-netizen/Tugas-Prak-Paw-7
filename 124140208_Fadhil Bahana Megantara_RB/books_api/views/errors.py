"""Exception views: mengubah error menjadi respons JSON yang konsisten."""
from marshmallow import ValidationError
from pyramid.view import exception_view_config, notfound_view_config

from ..services import ServiceError


class InvalidJSONError(Exception):
    """Body request bukan objek JSON yang valid."""


def get_json_body(request):
    """Membaca body JSON berupa objek; raise InvalidJSONError jika gagal."""
    try:
        data = request.json_body
    except ValueError as exc:
        raise InvalidJSONError() from exc
    if not isinstance(data, dict):
        raise InvalidJSONError()
    return data


@exception_view_config(ValidationError, renderer='json')
def validation_error_view(exc, request):
    request.response.status = 400
    return {'error': 'Validasi gagal', 'details': exc.messages}


@exception_view_config(InvalidJSONError, renderer='json')
def invalid_json_view(exc, request):
    request.response.status = 400
    return {'error': 'Body request harus berupa objek JSON yang valid'}


@exception_view_config(ServiceError, renderer='json')
def service_error_view(exc, request):
    request.response.status = exc.status_code
    body = {'error': exc.message}
    if exc.details:
        body['details'] = exc.details
    return body


@notfound_view_config(renderer='json')
def notfound_view(exc, request):
    request.response.status = 404
    return {'error': 'Endpoint tidak ditemukan'}
