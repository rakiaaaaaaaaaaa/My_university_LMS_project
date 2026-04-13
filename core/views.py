from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count

from accounts.decorators import admin_required, lecturer_required, student_required
from accounts.models import User, Student
from .forms import SessionForm, SemesterForm, NewsAndEventsForm
from .models import NewsAndEvents, ActivityLog, Session, Semester
from result.models import TakenCourse, Result, GRADE_CHOICES
from course.models import Course, CourseAllocation, Program


# ########################################################
# News & Events
# ########################################################
@login_required
def home_view(request):
    if request.user.is_student:
        return redirect("student_dashboard")
    if request.user.is_lecturer:
        return redirect("lecturer_dashboard")
    items = NewsAndEvents.objects.all().order_by("-updated_date")
    context = {
        "title": "News & Events",
        "items": items,
    }
    return render(request, "core/index.html", context)


@login_required
@student_required
def student_dashboard(request):
    student = get_object_or_404(Student, student__pk=request.user.id)
    current_session = Session.objects.filter(is_current_session=True).first()
    current_semester = Semester.objects.filter(
        is_current_semester=True, session=current_session
    ).first()
    taken_courses = TakenCourse.objects.filter(student=student).select_related("course")
    result = Result.objects.filter(student=student, session=current_session).first()

    # Courses available for this student's program+level but not yet enrolled
    enrolled_course_ids = taken_courses.values_list("course_id", flat=True)
    available_courses = Course.objects.filter(
        program=student.program, level=student.level
    ).exclude(id__in=enrolled_course_ids)

    context = {
        "title": "Student Dashboard",
        "student": student,
        "current_session": current_session,
        "current_semester": current_semester,
        "taken_courses": taken_courses,
        "available_courses": available_courses,
        "result": result,
        "courses_count": taken_courses.count(),
    }
    return render(request, "core/student_dashboard.html", context)


@login_required
@lecturer_required
def lecturer_dashboard(request):
    current_session = Session.objects.filter(is_current_session=True).first()
    current_semester = Semester.objects.filter(
        is_current_semester=True, session=current_session
    ).first()
    allocation = CourseAllocation.objects.filter(
        lecturer=request.user, session=current_session
    ).first()
    courses = Course.objects.filter(
        allocated_course__lecturer=request.user, semester=current_semester
    )
    student_count = TakenCourse.objects.filter(
        course__in=courses
    ).values("student").distinct().count()
    context = {
        "title": "Lecturer Dashboard",
        "current_session": current_session,
        "current_semester": current_semester,
        "courses": courses,
        "courses_count": courses.count(),
        "student_count": student_count,
        "allocation": allocation,
    }
    return render(request, "core/lecturer_dashboard.html", context)


@login_required
@admin_required
def dashboard_view(request):
    logs = ActivityLog.objects.all().order_by("-created_at")[:10]
    gender_count = Student.get_gender_count()

    # Students per program (only programs that have students)
    programs = (
        Program.objects.annotate(num_students=Count("student"))
        .filter(num_students__gt=0)
        .order_by("-num_students")
    )
    program_labels = [p.title for p in programs]
    program_counts = [p.num_students for p in programs]

    # Students by level
    bachelor_count = Student.objects.filter(level="Bachelor").count()
    master_count = Student.objects.filter(level="Master").count()

    # Grade distribution across all taken courses
    grade_distribution = (
        TakenCourse.objects.exclude(grade="")
        .values("grade")
        .annotate(count=Count("id"))
    )
    grade_map = {item["grade"]: item["count"] for item in grade_distribution}
    grade_labels = [label for _, label in GRADE_CHOICES]
    grade_codes = [code for code, _ in GRADE_CHOICES]
    grade_counts = [grade_map.get(code, 0) for code in grade_codes]

    context = {
        "student_count": User.objects.get_student_count(),
        "lecturer_count": User.objects.get_lecturer_count(),
        "superuser_count": User.objects.get_superuser_count(),
        "course_count": Course.objects.count(),
        "program_count": Program.objects.count(),
        "males_count": gender_count["M"],
        "females_count": gender_count["F"],
        "bachelor_count": bachelor_count,
        "master_count": master_count,
        "program_labels": program_labels,
        "program_counts": program_counts,
        "grade_labels": grade_labels,
        "grade_counts": grade_counts,
        "logs": logs,
    }
    return render(request, "core/dashboard.html", context)


@login_required
@admin_required
def post_add(request):
    if request.method == "POST":
        form = NewsAndEventsForm(request.POST)
        title = form.cleaned_data.get("title", "Post") if form.is_valid() else None
        if form.is_valid():
            form.save()
            messages.success(request, f"{title} has been uploaded.")
            return redirect("home")
        messages.error(request, "Please correct the error(s) below.")
    else:
        form = NewsAndEventsForm()
    return render(request, "core/post_add.html", {"title": "Add Post", "form": form})


@login_required
@lecturer_required
def edit_post(request, pk):
    instance = get_object_or_404(NewsAndEvents, pk=pk)
    if request.method == "POST":
        form = NewsAndEventsForm(request.POST, instance=instance)
        title = form.cleaned_data.get("title", "Post") if form.is_valid() else None
        if form.is_valid():
            form.save()
            messages.success(request, f"{title} has been updated.")
            return redirect("home")
        messages.error(request, "Please correct the error(s) below.")
    else:
        form = NewsAndEventsForm(instance=instance)
    return render(request, "core/post_add.html", {"title": "Edit Post", "form": form})


@login_required
@admin_required
def delete_post(request, pk):
    post = get_object_or_404(NewsAndEvents, pk=pk)
    if request.method == "POST":
        post_title = post.title
        post.delete()
        messages.success(request, f"{post_title} has been deleted.")
    return redirect("home")


# ########################################################
# Session
# ########################################################
@login_required
@lecturer_required
def session_list_view(request):
    """Show list of all sessions"""
    sessions = Session.objects.all().order_by("-is_current_session", "-session")
    return render(request, "core/session_list.html", {"sessions": sessions})


@login_required
@lecturer_required
def session_add_view(request):
    """Add a new session"""
    if request.method == "POST":
        form = SessionForm(request.POST)
        if form.is_valid():
            if form.cleaned_data.get("is_current_session"):
                unset_current_session()
            form.save()
            messages.success(request, "Session added successfully.")
            return redirect("session_list")
    else:
        form = SessionForm()
    return render(request, "core/session_update.html", {"form": form})


@login_required
@lecturer_required
def session_update_view(request, pk):
    session = get_object_or_404(Session, pk=pk)
    if request.method == "POST":
        form = SessionForm(request.POST, instance=session)
        if form.is_valid():
            if form.cleaned_data.get("is_current_session"):
                unset_current_session()
            form.save()
            messages.success(request, "Session updated successfully.")
            return redirect("session_list")
    else:
        form = SessionForm(instance=session)
    return render(request, "core/session_update.html", {"form": form})


@login_required
@lecturer_required
def session_delete_view(request, pk):
    session = get_object_or_404(Session, pk=pk)
    if session.is_current_session:
        messages.error(request, "You cannot delete the current session.")
    else:
        session.delete()
        messages.success(request, "Session successfully deleted.")
    return redirect("session_list")


def unset_current_session():
    """Unset current session"""
    current_session = Session.objects.filter(is_current_session=True).first()
    if current_session:
        current_session.is_current_session = False
        current_session.save()


# ########################################################
# Semester
# ########################################################
@login_required
@lecturer_required
def semester_list_view(request):
    semesters = Semester.objects.all().order_by("-is_current_semester", "-semester")
    return render(request, "core/semester_list.html", {"semesters": semesters})


@login_required
@lecturer_required
def semester_add_view(request):
    if request.method == "POST":
        form = SemesterForm(request.POST)
        if form.is_valid():
            if form.cleaned_data.get("is_current_semester"):
                unset_current_semester()
                unset_current_session()
            form.save()
            messages.success(request, "Semester added successfully.")
            return redirect("semester_list")
    else:
        form = SemesterForm()
    return render(request, "core/semester_update.html", {"form": form})


@login_required
@lecturer_required
def semester_update_view(request, pk):
    semester = get_object_or_404(Semester, pk=pk)
    if request.method == "POST":
        form = SemesterForm(request.POST, instance=semester)
        if form.is_valid():
            if form.cleaned_data.get("is_current_semester"):
                unset_current_semester()
                unset_current_session()
            form.save()
            messages.success(request, "Semester updated successfully!")
            return redirect("semester_list")
    else:
        form = SemesterForm(instance=semester)
    return render(request, "core/semester_update.html", {"form": form})


@login_required
@lecturer_required
def semester_delete_view(request, pk):
    semester = get_object_or_404(Semester, pk=pk)
    if semester.is_current_semester:
        messages.error(request, "You cannot delete the current semester.")
    else:
        semester.delete()
        messages.success(request, "Semester successfully deleted.")
    return redirect("semester_list")


def unset_current_semester():
    """Unset current semester"""
    current_semester = Semester.objects.filter(is_current_semester=True).first()
    if current_semester:
        current_semester.is_current_semester = False
        current_semester.save()
