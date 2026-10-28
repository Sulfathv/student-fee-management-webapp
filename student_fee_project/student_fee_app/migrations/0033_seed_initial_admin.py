from django.conf import settings
from django.db import migrations


def create_initial_admin(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    AdminProfileSetup = apps.get_model("student_fee_app", "AdminProfileSetup")
    manager = User._default_manager.db_manager(schema_editor.connection.alias)

    # Existing installations keep their current accounts and credentials.
    if manager.exists():
        return

    username = getattr(settings, "INITIAL_ADMIN_USERNAME", "admin")
    password = getattr(settings, "INITIAL_ADMIN_PASSWORD", "admin@123")
    user = manager.create_superuser(username=username, password=password)
    AdminProfileSetup.objects.using(schema_editor.connection.alias).get_or_create(
        user_id=user.pk,
        defaults={"completed": False},
    )


class Migration(migrations.Migration):
    dependencies = [
        ("student_fee_app", "0032_expand_division_names"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(create_initial_admin, migrations.RunPython.noop),
    ]
