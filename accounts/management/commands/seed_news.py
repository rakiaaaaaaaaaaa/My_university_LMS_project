from django.core.management.base import BaseCommand
from core.models import NewsAndEvents


SAMPLE_POSTS = [
    {
        "title": "Welcome to the New Academic Year 2024/2025",
        "summary": (
            "We are pleased to welcome all students and staff to the new academic year. "
            "Registration is now open. Please ensure your course selections are completed "
            "before the deadline at the end of this week."
        ),
        "posted_as": "News",
    },
    {
        "title": "Annual University Science Fair",
        "summary": (
            "The annual Science Fair will be held on the 15th of next month in the main hall. "
            "All departments are invited to present their research projects. "
            "Registration closes two weeks before the event."
        ),
        "posted_as": "Event",
    },
    {
        "title": "Library Extended Hours During Exam Period",
        "summary": (
            "The university library will extend its opening hours during the upcoming exam period. "
            "The library will be open from 7:00 AM to midnight every day, including weekends."
        ),
        "posted_as": "News",
    },
    {
        "title": "Student Career Fair",
        "summary": (
            "Join us for the annual Career Fair where over 50 companies will be present. "
            "Bring your CV and meet recruiters from top companies in technology, finance, "
            "and engineering. Open to all students."
        ),
        "posted_as": "Event",
    },
    {
        "title": "New Research Grant Opportunities Available",
        "summary": (
            "The university has announced new research grant opportunities for graduate students "
            "and faculty. Applications are open until the end of the month. "
            "Visit the Research Office for details."
        ),
        "posted_as": "News",
    },
    {
        "title": "Guest Lecture: Artificial Intelligence in Healthcare",
        "summary": (
            "Dr. Sarah Johnson from MIT will deliver a guest lecture on AI applications "
            "in modern healthcare. The lecture is open to all students and will be held "
            "in Auditorium A at 2:00 PM on Friday."
        ),
        "posted_as": "Event",
    },
]


class Command(BaseCommand):
    help = "Seed sample News and Events posts (idempotent)"

    def handle(self, *args, **kwargs):
        created_count = 0
        skipped_count = 0

        for data in SAMPLE_POSTS:
            _, created = NewsAndEvents.objects.get_or_create(
                title=data["title"],
                defaults={
                    "summary": data["summary"],
                    "posted_as": data["posted_as"],
                },
            )
            if created:
                created_count += 1
                self.stdout.write(f"  + Created: [{data['posted_as']}] {data['title']}")
            else:
                skipped_count += 1
                self.stdout.write(f"  - Exists : [{data['posted_as']}] {data['title']}")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone — {created_count} posts created, {skipped_count} already existed."
        ))
