"""Custom exception handler for consistent API error responses."""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """Return a consistent JSON error structure for all exceptions."""
    response = exception_handler(exc, context)

    if response is not None:
        error_data = {
            'success': False,
            'message': _extract_message(response.data),
            'errors': response.data,
            'status_code': response.status_code,
        }
        response.data = error_data
    else:
        # Unhandled exception — return 500
        response = Response(
            {
                'success': False,
                'message': 'An unexpected error occurred.',
                'errors': str(exc),
                'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response


def _extract_message(data) -> str:
    """Pull a human-readable message from DRF error data."""
    if isinstance(data, dict):
        if 'detail' in data:
            return str(data['detail'])
        # Return first field's first error
        for key, value in data.items():
            if isinstance(value, list) and value:
                return f"{key}: {value[0]}"
            if isinstance(value, str):
                return f"{key}: {value}"
        return 'Validation error.'
    if isinstance(data, list) and data:
        return str(data[0])
    return str(data)


class ServiceError(Exception):
    """Raised by service layer for domain-logic failures."""

    def __init__(self, message: str, code: str = 'service_error'):
        self.message = message
        self.code = code
        super().__init__(message)
