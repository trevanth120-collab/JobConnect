import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('jobs', '0005_candidateprofile'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.AddField(
                    model_name='job',
                    name='posted_by',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='posted_jobs',
                        to=settings.AUTH_USER_MODEL,
                        db_constraint=False,
                    ),
                ),
                migrations.RunSQL(
                    sql=(
                        "ALTER TABLE jobs_job "
                        "ADD CONSTRAINT jobs_job_posted_by_id_9b3eb7ca_fk_auth_user_id "
                        "FOREIGN KEY (posted_by_id) REFERENCES auth_user (id)"
                    ),
                    reverse_sql=(
                        "ALTER TABLE jobs_job "
                        "DROP FOREIGN KEY jobs_job_posted_by_id_9b3eb7ca_fk_auth_user_id"
                    ),
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='job',
                    name='posted_by',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='posted_jobs',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),
    ]