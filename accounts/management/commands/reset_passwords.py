"""
Management command to reset all non-superuser passwords to their username.

Usage:
    python manage.py reset_passwords
    python manage.py reset_passwords --password MyNewPass123
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = "Reset all non-superuser passwords to their username (or a given default)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default=None,
            help="Set this fixed password for all users instead of username",
        )

    def handle(self, *args, **options):
        fixed = options["password"]
        users = User.objects.filter(is_superuser=False)
        count = 0
        for user in users:
            pwd = fixed if fixed else user.username
            user.set_password(pwd)
            user.save(update_fields=["password"])
            count += 1
            label = f"fixed:{fixed}" if fixed else f"= username ({user.username})"
            self.stdout.write(f"  {user.username} -> password {label}")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {count} user password(s) reset."
            + ("\n\nNew password for everyone: " + fixed if fixed else
               "\n\nEach user's new password equals their username.")
        ))
