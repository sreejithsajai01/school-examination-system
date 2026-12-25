"""Grading business logic."""
from decimal import Decimal
from typing import Optional
from .models import GradingVersion, GradeRange

# Boundary tolerance for percentages that fall in gaps between whole-number ranges.
# Example: with 50-59 and 60-69 ranges, 59.60 and 59.80 resolve to the higher grade (B)
# because they are within 0.5 of 60, while 59.40 resolves to the lower grade (C+).
GRADE_BOUNDARY_TOLERANCE = Decimal('0.50')


class GradingService:

    @staticmethod
    def get_grade_for_percentage(
        grading_version: GradingVersion,
        percentage: Decimal,
        ranges=None,
    ) -> str:
        """Return the grade letter for a given percentage, or 'N/A' if no range matches.

        Pass preloaded ``ranges`` to avoid a database query per grade lookup
        during bulk result calculations.
        """
        if ranges is None:
            ranges = GradeRange.objects.filter(
                grading_version=grading_version
            ).order_by('-minimum_percentage')
        else:
            ranges = sorted(
                ranges,
                key=lambda grade_range: grade_range.minimum_percentage,
                reverse=True,
            )

        for grade_range in ranges:
            if (
                percentage >= grade_range.minimum_percentage
                and percentage <= grade_range.maximum_percentage
            ):
                return grade_range.grade

        # No matching range — fall back to lowest grade
        lowest = min(
            ranges,
            key=lambda grade_range: grade_range.minimum_percentage,
            default=None,
        )
        if lowest and percentage < lowest.minimum_percentage:
            return lowest.grade

        # Percentage falls in a decimal gap between two adjacent ranges.
        # Pick the nearest range within half a point; on a 0.50 tie choose the
        # higher range (standard round-half-up behavior).
        nearest_grade = None
        nearest_distance = None
        for grade_range in ranges:
            if percentage > grade_range.maximum_percentage:
                distance = percentage - grade_range.maximum_percentage
            elif percentage < grade_range.minimum_percentage:
                distance = grade_range.minimum_percentage - percentage
            else:
                continue
            if distance > GRADE_BOUNDARY_TOLERANCE:
                continue
            if nearest_distance is None or distance < nearest_distance:
                nearest_grade = grade_range.grade
                nearest_distance = distance
        if nearest_grade:
            return nearest_grade

        return 'N/A'

    @staticmethod
    def get_grade_points(grading_version: GradingVersion, grade: str) -> Optional[Decimal]:
        """Return grade points for a grade letter."""
        try:
            gr = GradeRange.objects.get(grading_version=grading_version, grade=grade)
            return gr.grade_points
        except GradeRange.DoesNotExist:
            return None
