from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('student_fee_app', '0031_merge_20261022_1224'),
    ]

    operations = [
        migrations.AlterField(
            model_name='course',
            name='division',
            field=models.CharField(blank=True, max_length=30, null=True),
        ),
        migrations.AlterField(
            model_name='enrollment',
            name='division',
            field=models.CharField(blank=True, max_length=30),
        ),
        migrations.AlterField(
            model_name='student_details',
            name='division',
            field=models.CharField(blank=True, max_length=30, null=True),
        ),
    ]
