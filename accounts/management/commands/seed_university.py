import random
from django.core.management.base import BaseCommand
from django.db import transaction
from accounts.models import User, Student
from course.models import Program, Course

FIRST_NAMES = [
    "Mohamed", "Ahmed", "Youssef", "Ali", "Hichem",
    "Sarra", "Fatma", "Aicha", "Amira", "Mariem"
]
LAST_NAMES = [
    "Ben Salah", "Trabelsi", "Hassine", "Khlifi", "Ayari",
    "Jaballah", "Mansouri", "Gharbi", "Fakhfakh", "Cherif"
]
LEVELS = ["L1", "L2", "L3", "M1", "M2"]

COURSES = [
    {"title": "Introduction to Programming",  "code": "CS101"},
    {"title": "Data Structures",              "code": "CS102"},
    {"title": "Algorithms",                   "code": "CS103"},
    {"title": "Databases",                    "code": "CS104"},
    {"title": "Web Development",              "code": "CS105"},
    {"title": "Mobile App Development",       "code": "CS106"},
    {"title": "Operating Systems",            "code": "CS107"},
    {"title": "Computer Networks",            "code": "CS108"},
    {"title": "Software Engineering",         "code": "CS109"},
    {"title": "Artificial Intelligence",      "code": "CS110"},
    {"title": "Machine Learning",             "code": "CS111"},
    {"title": "Data Science",                 "code": "CS112"},
    {"title": "Human-Computer Interaction",   "code": "CS113"},
    {"title": "Cybersecurity",                "code": "CS114"},
    {"title": "Cloud Computing",              "code": "CS115"},
    {"title": "Embedded Systems",             "code": "CS116"},
    {"title": "Digital Signal Processing",    "code": "CS117"},
    {"title": "Computer Graphics",            "code": "CS118"},
    {"title": "Parallel Computing",           "code": "CS119"},
    {"title": "Project Management",           "code": "CS120"},
]


class Command(BaseCommand):
    help = "Seed Students, Lecturers, and Courses (idempotent)"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        program = Program.objects.first()
        if not program:
            self.stdout.write(self.style.ERROR(
                "No Program found! Run seed_programs first."
            ))
            return

        # ── Lecturers ──────────────────────────────────────────
        lec_created = 0
        for i in range(20):
            username   = f"lecturer{i + 1}"
            first_name = random.choice(FIRST_NAMES)
            last_name  = random.choice(LAST_NAMES)

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name":  first_name,
                    "last_name":   last_name,
                    "email":       f"{username}@univ.tn",
                    "is_lecturer": True,
                    "gender":      random.choice(["M", "F"]),
                },
            )
            if created:
                user.set_password("password123")
                user.save()
                lec_created += 1
                self.stdout.write(f"  ✓ Lecturer : {user.get_full_name()}")
            else:
                self.stdout.write(f"  — Exists   : {username}")

        # ── Students ───────────────────────────────────────────
        stu_created = 0
        for i in range(20):
            username   = f"student{i + 1}"
            first_name = random.choice(FIRST_NAMES)
            last_name  = random.choice(LAST_NAMES)

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name":  last_name,
                    "email":      f"{username}@student.univ.tn",
                    "is_student": True,
                    "gender":     random.choice(["M", "F"]),
                },
            )
            if created:
                user.set_password("password123")
                user.save()
                Student.objects.get_or_create(
                    student=user,
                    defaults={
                        "program": program,
                        "level":   random.choice(LEVELS),
                    },
                )
                stu_created += 1
                self.stdout.write(f"  ✓ Student  : {user.get_full_name()}")
            else:
                self.stdout.write(f"  — Exists   : {username}")

        # ── Courses ────────────────────────────────────────────
        crs_created = 0
        for data in COURSES:
            _, created = Course.objects.get_or_create(
                code=data["code"],          # guard on UNIQUE field, not translated title
                defaults={
                    "title":   data["title"],
                    "program": program,
                },
            )
            if created:
                crs_created += 1
                self.stdout.write(f"  ✓ Course   : {data['title']} ({data['code']})")
            else:
                self.stdout.write(f"  — Exists   : {data['code']}")

        # ── Summary ────────────────────────────────────────────
        self.stdout.write(self.style.SUCCESS(
            f"\nDone — {lec_created} lecturers, {stu_created} students, "
            f"{crs_created} courses created."
        ))