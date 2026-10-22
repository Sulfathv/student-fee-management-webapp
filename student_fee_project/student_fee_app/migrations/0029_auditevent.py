from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


def copy_deletion_history(apps, schema_editor):
    DeletionAudit = apps.get_model("student_fee_app", "DeletionAudit")
    AuditEvent = apps.get_model("student_fee_app", "AuditEvent")
    db = schema_editor.connection.alias
    AuditEvent.objects.using(db).bulk_create([
        AuditEvent(
            actor_id=entry.actor_id,
            actor_username=entry.actor_username,
            action="deleted",
            object_type=entry.object_type,
            object_id=entry.object_id,
            object_label=entry.object_label,
            changes={},
            reason=entry.reason,
            occurred_at=entry.deleted_at,
        )
        for entry in DeletionAudit.objects.using(db).all().iterator()
    ])


class Migration(migrations.Migration):
    dependencies = [
        ("student_fee_app", "0028_merge_0025_courseoffer_offer_name_0027_adminprofilesetup"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="AuditEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("actor_username", models.CharField(max_length=150)),
                ("action", models.CharField(choices=[("created", "Created"), ("updated", "Updated"), ("deleted", "Deleted"), ("login", "Signed in"), ("login_failed", "Failed sign-in"), ("logout", "Signed out"), ("security", "Security setting changed")], max_length=20)),
                ("object_type", models.CharField(max_length=80)),
                ("object_id", models.CharField(blank=True, max_length=80)),
                ("object_label", models.CharField(max_length=255)),
                ("changes", models.JSONField(blank=True, default=dict)),
                ("reason", models.TextField(blank=True)),
                ("occurred_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="audit_events", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-occurred_at", "-id"]},
        ),
        migrations.AddIndex(model_name="auditevent", index=models.Index(fields=["action", "occurred_at"], name="audit_action_time_idx")),
        migrations.AddIndex(model_name="auditevent", index=models.Index(fields=["object_type", "object_id"], name="audit_object_idx")),
        migrations.RunPython(copy_deletion_history, migrations.RunPython.noop),
    ]
