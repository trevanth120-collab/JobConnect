import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('jobs', '0002_application'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.AddField(
                    model_name='application',
                    name='candidate',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='applications',
                        to=settings.AUTH_USER_MODEL,
                        db_constraint=False,
                    ),
                ),
                migrations.RunSQL(
                    sql=(
                        "ALTER TABLE jobs_application "
                        "ADD CONSTRAINT jobs_application_candidate_id_4a66020b_fk_auth_user_id "
                        "FOREIGN KEY (candidate_id) REFERENCES auth_user (id)"
                    ),
                    reverse_sql=(
                        "ALTER TABLE jobs_application "
                        "DROP FOREIGN KEY jobs_application_candidate_id_4a66020b_fk_auth_user_id"
                    ),
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='application',
                    name='candidate',
                    field=models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='applications',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),
    ]