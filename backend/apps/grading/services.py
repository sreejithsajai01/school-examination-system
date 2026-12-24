"""Grading business logic."""
from decimal import Decimal
from typing import Optional
from .models import GradingVersion, GradeRange


class GradingService:

    @staticmethod
    def get_grade_for_percentage(grading_version: GradingVersion, percentage: Decimal) -> str:
        """Return the grade letter for a given percentage, or 'N/A' if no range matches."""
        ranges = GradeRange.objects.filter(
            grading_version=grading_version
        ).order_by('-minimum_percentage')

        for grade_range in ranges:
            if (
                percentage >= grade_range.minimum_percentage
                and percentage <= grade_range.maximum_percentage
            ):
                return grade_range.grade

        # No matching range — fall back to lowest grade
        lowest = GradeRange.objects.filter(
            grading_version=grading_version
        ).order_by('minimum_percentage').first()
        if lowest and percentage < lowest.minimum_percentage:
            return lowest.grade

        return 'N/A'

    @staticmethod
    def get_grade_points(grading_version: GradingVersion, grade: str) -> Optional[Decimal]:
        """Return grade points for a grade letter."""
        try:
            gr = GradeRange.objects.get(grading_version=grading_version, grade=grade)
            return gr.grade_points
        except GradeRange.DoesNotExist:
            return None
