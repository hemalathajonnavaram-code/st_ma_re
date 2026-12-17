from django.contrib import messages
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import StudentFilterForm, StudentForm
from .models import Student


def student_list(request):
    departments = list(
        Student.objects.order_by("department")
        .values_list("department", flat=True)
        .distinct()
    )
    filter_form = StudentFilterForm(request.GET, departments=departments)
    students = Student.objects.all()
    if filter_form.is_valid():
        filters = filter_form.cleaned_data
        query = filters["q"].strip()
        if query:
            students = students.filter(
                Q(student_name__icontains=query) | Q(roll_number__icontains=query)
            )
        if filters["department"]:
            students = students.filter(department=filters["department"])
        if filters["gender"]:
            students = students.filter(gender=filters["gender"])
        if filters["minimum_marks"] is not None:
            students = students.filter(marks__gte=filters["minimum_marks"])
        if filters["maximum_marks"] is not None:
            students = students.filter(marks__lte=filters["maximum_marks"])

    summary = Student.objects.aggregate(
        average_marks=Avg("marks"),
    )
    return render(
        request,
        "student_list.html",
        {
            "students": students,
            "filter_form": filter_form,
            "total_students": Student.objects.count(),
            "average_marks": summary["average_marks"],
            "department_count": Student.objects.values("department").distinct().count(),
            "result_count": students.count(),
            "departments": departments,
        },
    )


def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Student record added successfully.")
            return redirect("student_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm()
    return render(request, "add_student.html", {"form": form})


def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student record updated successfully.")
            return redirect("student_list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm(instance=student)
    return render(
        request,
        "edit_student.html",
        {"form": form, "student": student},
    )


@require_POST
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    student.delete()
    messages.success(request, "Student record deleted successfully.")
    return redirect("student_list")
