from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Return generic 404 responses without exposing internal model names."""
    response = exception_handler(exc, context)

    if (
        response is not None
        and response.status_code == status.HTTP_404_NOT_FOUND
        and isinstance(exc, (Http404, NotFound))
    ):
        response.data = {"detail": "Not found."}

    return response
