"""Normalize publication statuses after fixing recalculation versioning."""
from django.db import migrations


def normalize_publication_statuses(apps, schema_editor):
    ResultPublication = apps.get_model('results', 'ResultPublication')
    exam_ids = (
        ResultPublication.objects
        .values_list('examination_id', flat=True)
        .distinct()
    )
    for exam_id in exam_ids:
        publications = list(
            ResultPublication.objects
            .filter(examination_id=exam_id)
            .order_by('-version_number')
        )
        if not publications:
            continue
        # Only the latest version may remain active/requiring recalculation.
        for publication in publications[1:]:
            if publication.publication_status in ('PUBLISHED', 'REQUIRES_RECALCULATION'):
                publication.publication_status = 'SUPERSEDED'
                publication.save(update_fields=['publication_status'])


class Migration(migrations.Migration):

    dependencies = [
        ('results', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(normalize_publication_statuses, migrations.RunPython.noop),
    ]
