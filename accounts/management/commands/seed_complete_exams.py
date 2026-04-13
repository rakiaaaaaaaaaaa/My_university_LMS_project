"""
Seed sample completed exams (Sitting records with complete=True) so the
"Complete Exams" section has data to display.
"""
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from course.models import Course, Program
from quiz.models import Quiz, Sitting, MCQuestion, Choice


SAMPLE_QUIZZES = [
    ("Midterm Quiz",    "exam",     "Multiple choice midterm assessment."),
    ("Module 1 Test",   "exam",     "Test your knowledge of the first module."),
    ("Final Practice",  "practice", "Practice before the final exam."),
]

SAMPLE_QUESTIONS = [
    ("What is a variable?",                    "A named storage location", "A function",            "A loop",                  "A comment",          0),
    ("Which keyword defines a function in Python?", "func",                "def",                   "function",                "define",             1),
    ("What does CPU stand for?",               "Central Processing Unit",  "Computer Personal Unit","Central Program Utility",  "Core Processing Unit",0),
    ("What is an algorithm?",                  "A set of steps to solve a problem","A programming language","A type of hardware","An operating system",0),
    ("Which data structure uses LIFO?",        "Queue",                    "Stack",                 "Array",                   "List",               1),
]


class Command(BaseCommand):
    help = "Seed sample completed exams for the Complete Exams section"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count", type=int, default=25,
            help="Number of completed exam sittings to create (default: 25)",
        )
        parser.add_argument(
            "--skip-quiz-creation", action="store_true",
            help="Only use existing quizzes; do not create sample ones",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        count              = max(1, min(options["count"], 200))
        skip_quiz_creation = options["skip_quiz_creation"]

        # ── Guards ────────────────────────────────────────────
        program = Program.objects.first()
        if not program:
            self.stdout.write(self.style.ERROR("No Program found. Run seed_programs first."))
            return

        courses = list(Course.objects.filter(program=program)[:10])
        if not courses:
            self.stdout.write(self.style.ERROR("No courses found. Run seed_courses first."))
            return

        students = list(User.objects.filter(is_student=True))
        if not students:
            self.stdout.write(self.style.ERROR("No students found. Run seed_users first."))
            return

        # ── Collect quizzes that have at least one question ───
        # ✅ FIX: related name is `question`, not `question_set`
        quizzes_with_questions = list(
            Quiz.objects
            .filter(course__program=program)
            .filter(question__isnull=False)      # ← was question_set__isnull=True
            .distinct()
        )
        # double-check via get_questions() in case the reverse name differs per version
        quizzes_with_questions = [q for q in quizzes_with_questions if q.get_questions().exists()]

        # ── Create sample quizzes if none found ───────────────
        if not quizzes_with_questions and not skip_quiz_creation:
            self.stdout.write("No quizzes with questions found — creating sample quizzes...")

            for title, category, description in SAMPLE_QUIZZES:
                course = random.choice(courses)
                quiz, created = Quiz.objects.get_or_create(
                    title=title,
                    course=course,
                    defaults={
                        "description": description,
                        "category":    category,
                        "exam_paper":  True,
                        "draft":       False,
                        "pass_mark":   50,
                    },
                )
                if created:
                    for row in random.sample(SAMPLE_QUESTIONS, min(3, len(SAMPLE_QUESTIONS))):
                        q_content   = row[0]
                        choice_texts = list(row[1:5])
                        correct_idx  = row[5]

                        mc = MCQuestion.objects.create(
                            content=q_content,
                            choice_order="random",
                        )
                        mc.quiz.add(quiz)
                        for i, text in enumerate(choice_texts):
                            Choice.objects.create(
                                question=mc,
                                choice_text=text,
                                correct=(i == correct_idx),
                            )
                    quizzes_with_questions.append(quiz)
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Quiz: {quiz.title} — {course.title}"))

        if not quizzes_with_questions:
            self.stdout.write(self.style.ERROR(
                "No quizzes with questions available. "
                "Add questions in admin or run without --skip-quiz-creation."
            ))
            return

        # ── Create completed Sitting records ──────────────────
        now     = timezone.now()
        created = 0

        for _ in range(count):
            quiz      = random.choice(quizzes_with_questions)
            questions = list(quiz.get_questions().values_list("id", flat=True))
            if not questions:
                continue

            question_order = ",".join(map(str, questions)) + ","
            max_score      = len(questions)
            current_score  = random.randint(0, max_score)
            user           = random.choice(students)
            days_ago       = random.randint(1, 90)
            end_time       = now - timedelta(days=days_ago, hours=random.randint(0, 23))

            sitting = Sitting.objects.create(
                user=user,
                quiz=quiz,
                course=quiz.course,
                question_order=question_order,
                question_list="",
                incorrect_questions="",
                current_score=current_score,
                complete=True,
                user_answers="{}",
                end=end_time,
            )
            # set start slightly before end
            Sitting.objects.filter(pk=sitting.pk).update(
                start=end_time - timedelta(minutes=random.randint(5, 60))
            )
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"\nDone — {created} completed sitting(s) created."
        ))