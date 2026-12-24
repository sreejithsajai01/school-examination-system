"""Utility functions."""
import uuid
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional


def generate_uuid() -> str:
    return str(uuid.uuid4())


def round_decimal(value: Decimal, places: int = 2) -> Decimal:
    """Round a Decimal to the specified number of decimal places using ROUND_HALF_UP."""
    quantize_str = Decimal('0.' + '0' * places)
    return value.quantize(quantize_str, rounding=ROUND_HALF_UP)


def calculate_percentage(obtained: Decimal, maximum: Decimal) -> Optional[Decimal]:
    """Return percentage rounded to 2dp, or None if maximum is zero."""
    if maximum == 0:
        return None
    result = (obtained / maximum) * Decimal('100')
    return round_decimal(result)


def get_client_ip(request) -> Optional[str]:
    """Extract client IP from request headers."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def success_response(data=None, message: str = 'Success', status_code: int = 200) -> dict:
    """Build a standard success payload."""
    payload = {'success': True, 'message': message}
    if data is not None:
        payload['data'] = data
    return payload
