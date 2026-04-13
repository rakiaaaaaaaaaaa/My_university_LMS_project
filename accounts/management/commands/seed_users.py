from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Student
from course.models import Program
import random

User = get_user_model()

FIRST_NAMES_M = ["Ahmed", "Mohamed", "Ali", "Houssem", "Omar",
                 "Anis", "Firas", "Nizar", "Walid", "Khalil"]
FIRST_NAMES_F = ["Amel", "Salma", "Samar", "Amina", "Meriem",
                 "Rym", "Ines", "Nada", "Sonia", "Leila"]
LAST_NAMES    = ["Ben Ali", "Trabelsi", "Ayari", "Masmoudi", "Jaziri",
                 "Kooli", "Gharbi", "Chouchene", "Haddad", "Bensaid"]
LEVELS = ["100", "200", "300", "400", "500"]


class Command(BaseCommand):
    help = "Seed 20 lecturers and 20 students (idempotent)"

    def handle(self, *args, **kwargs):
        program = Program.objects.first()
        lecturers_created = 0
        students_created  = 0

        for i in range(20):
            user, created = User.objects.get_or_create(
                username=f"lecturer{i + 1}",
                defaults={
                    "first_name":  random.choice(FIRST_NAMES_M),
                    "last_name":   random.choice(LAST_NAMES),
                    "email":       f"lecturer{i + 1}@university.tn",
                    "is_lecturer": True,
                    "phone":       f"20{i + 1:03d}00",
                    "address":     "Tunis, Tunisia",
                    "gender":      "M",
                },
            )
            if created:
                user.set_password("Test1234!")
                user.save()
                lecturers_created += 1

        for i in range(20):
            gender = random.choice(["M", "F"])
            user, created = User.objects.get_or_create(
                username=f"student{i + 1}",
                defaults={
                    "first_name":  random.choice(FIRST_NAMES_M if gender == "M" else FIRST_NAMES_F),
                    "last_name":   random.choice(LAST_NAMES),
                    "email":       f"student{i + 1}@student.tn",
                    "is_student":  True,
                    "phone":       f"50{i + 1:03d}00",
                    "address":     "Sidi Bouzid, Tunisia",
                    "gender":      gender,
                },
            )
            if created:
                user.set_password("Test1234!")
                user.save()
                Student.objects.get_or_create(
                    user=user,
                    defaults={
                        "level":   random.choice(LEVELS),
                        "program": program,
                    },
                )
                students_created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done — {lecturers_created} lecturers and {students_created} students created."
        ))