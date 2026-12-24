"""Validation functions for marks."""
from decimal import Decimal
from common.exceptions import ServiceError


def validate_marks_within_range(marks, maximum_marks):
    """Raise ServiceError if marks exceed maximum_marks."""
    if marks is None:
        return
    marks = Decimal(str(marks))
    maximum_marks = Decimal(str(maximum_marks))
    if marks < 0:
        raise ServiceError('Marks cannot be negative.')
    if marks > maximum_marks:
        raise ServiceError(
            f'Marks ({marks}) cannot exceed maximum marks ({maximum_marks}).'
        )


def validate_grace_marks(original_marks, grace_marks, maximum_marks):
    """Ensure grace marks don't push total above maximum."""
    original = Decimal(str(original_marks or 0))
    grace = Decimal(str(grace_marks))
    maximum = Decimal(str(maximum_marks))
    if grace < 0:
        raise ServiceError('Grace marks cannot be negative.')
    total = original + grace
    if total > maximum:
        raise ServiceError(
            f'Applying grace marks ({grace}) would exceed maximum marks ({maximum}). '
            f'Current: {original}, Total would be: {total}.'
        )
