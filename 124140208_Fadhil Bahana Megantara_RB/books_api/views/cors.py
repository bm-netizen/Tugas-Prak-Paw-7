from pyramid.response import Response
from pyramid.view import view_config


@view_config(route_name='cors_preflight')
def cors_preflight(request):
    """Menjawab preflight OPTIONS; header CORS ditambahkan subscriber."""
    return Response(status=204)
