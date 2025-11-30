from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("account", "0088_user_user_date_joined_idx"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="phone_number",
            field=models.CharField(default="", max_length=32, blank=True, db_index=True),
        ),
        migrations.AddField(
            model_name="user",
            name="otp_code",
            field=models.CharField(default="", max_length=6, blank=True),
        ),
        migrations.AddField(
            model_name="user",
            name="otp_created_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="user",
            name="otp_verified",
            field=models.BooleanField(default=False),
        ),
    ]
