import random
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model

from course.models import Course, CourseAllocation
from core.models import Session

User = get_user_model()


class Command(BaseCommand):
    help = "Seed CourseAllocation — assign courses to lecturers (idempotent)"

    @transaction.atomic
    def handle(self, *args, **kwargs):

        # ── Guards ────────────────────────────────────────────
        lecturers = list(User.objects.filter(is_lecturer=True))
        if not lecturers:
            self.stdout.write(self.style.ERROR("No lecturers found. Run seed_users first."))
            return

        courses = list(Course.objects.all())
        if not courses:
            self.stdout.write(self.style.ERROR("No courses found. Run seed_courses first."))
            return

        session = Session.objects.filter(is_current_session=True).first()
        if not session:
            session = Session.objects.first()
        if not session:
            self.stdout.write(self.style.WARNING(
                "No Session found — allocations will be created without a session."
            ))

        # ── Distribute courses across lecturers ───────────────
        created_count = 0
        skipped_count = 0

        for lecturer in lecturers:
            n                = random.randint(2, min(4, len(courses)))
            assigned_courses = random.sample(courses, n)

            allocation, created = CourseAllocation.objects.get_or_create(
                lecturer=lecturer,
                session=session,
            )

            before = allocation.courses.count()
            allocation.courses.add(*assigned_courses)
            after  = allocation.courses.count()
            added  = after - before

            # ✅ FIX: get_full_name is a property — no ()
            display_name = lecturer.get_full_name or lecturer.username

            if created:
                created_count += 1
                self.stdout.write(f"  ✓ Created  : {display_name} → {after} course(s)")
            elif added:
                self.stdout.write(f"  + Updated  : {display_name} → added {added} (total: {after})")
            else:
                skipped_count += 1
                self.stdout.write(f"  — Unchanged: {display_name} already has {after} course(s)")

        total = CourseAllocation.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f"\nDone — {created_count} allocations created, "
            f"{skipped_count} unchanged. "
            f"Total allocations in DB: {total}"
        ))