# accounts/management/commands/seed_courses.py
from django.core.management.base import BaseCommand
from course.models import Course, Program
from accounts.models import User
import random

COURSES_DATA = [
    {"title": "Introduction to Programming",   "code": "CS101", "credit": 3},
    {"title": "Data Structures & Algorithms",  "code": "CS201", "credit": 3},
    {"title": "Database Systems",              "code": "CS301", "credit": 3},
    {"title": "Web Development",               "code": "CS302", "credit": 3},
    {"title": "Operating Systems",             "code": "CS303", "credit": 3},
    {"title": "Software Engineering",          "code": "CS401", "credit": 3},
    {"title": "Computer Networks",             "code": "CS402", "credit": 3},
    {"title": "Artificial Intelligence",       "code": "CS403", "credit": 3},
    {"title": "Mobile Development",            "code": "CS404", "credit": 3},
    {"title": "Cybersecurity Fundamentals",    "code": "CS405", "credit": 3},
]

LEVELS   = ["100", "200", "300", "400", "500"]
SEMESTERS = ["First", "Second"]
YEARS    = ["2023", "2024", "2025"]

class Command(BaseCommand):
    help = "Seed courses into the database"

    def handle(self, *args, **kwargs):
        program = Program.objects.first()
        if not program:
            self.stdout.write(self.style.ERROR(
                "No Program found — run seed_programs first."
            ))
            return

        lecturers = list(User.objects.filter(is_lecturer=True))
        if not lecturers:
            self.stdout.write(self.style.ERROR(
                "No lecturers found — run seed_users first."
            ))
            return

        created_count = 0
        for data in COURSES_DATA:
            # ✅ FIX: use `title=` not `name=`
            course, created = Course.objects.get_or_create(
                code=data["code"],
                defaults={
                    "title":    data["title"],
                    "credit":   data["credit"],
                    "program":  program,
                    "level":    random.choice(LEVELS),
                    "semester": random.choice(SEMESTERS),
                    "year":     random.choice(YEARS),
                    "summary":  f"This course covers {data['title'].lower()} fundamentals.",
                },
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done — {created_count} courses created, "
            f"{len(COURSES_DATA) - created_count} already existed."
        ))