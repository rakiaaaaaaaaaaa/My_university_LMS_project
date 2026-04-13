from django.core.management.base import BaseCommand
from course.models import Program


PROGRAMS = [
    {"title": "Computer Science",                    "summary": "Core CS fundamentals, algorithms and software engineering."},
    {"title": "Software Engineering",                "summary": "Software design, development and project management."},
    {"title": "Artificial Intelligence",             "summary": "Machine learning, neural networks and data science."},
    {"title": "Cybersecurity",                       "summary": "Network security, cryptography and ethical hacking."},
    {"title": "Computer Networks & Telecom",         "summary": "Network architecture, protocols and telecommunications."},
    {"title": "Information Systems",                 "summary": "Business information systems and database management."},
]


class Command(BaseCommand):
    help = "Seed university programs (idempotent)"

    def handle(self, *args, **kwargs):
        created_count = 0
        for data in PROGRAMS:
            program, created = Program.objects.get_or_create(
                title=data["title"],
                defaults={"summary": data["summary"]},
            )
            if created:
                created_count += 1
                self.stdout.write(f"  ✓ Created: {program.title}")
            else:
                self.stdout.write(f"  — Exists : {program.title}")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone — {created_count} programs created, "
            f"{len(PROGRAMS) - created_count} already existed."
        ))