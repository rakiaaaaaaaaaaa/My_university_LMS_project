from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("result", "0003_tunisian_grading_system"),
    ]

    operations = [
        # Remove point from TakenCourse
        migrations.RemoveField(
            model_name="takencourse",
            name="point",
        ),
        # Remove gpa and cgpa from Result, add moyenne
        migrations.RemoveField(
            model_name="result",
            name="gpa",
        ),
        migrations.RemoveField(
            model_name="result",
            name="cgpa",
        ),
        migrations.AddField(
            model_name="result",
            name="moyenne",
            field=models.DecimalField(decimal_places=2, max_digits=5, null=True),
        ),
    ]
