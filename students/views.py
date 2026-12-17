from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import StudentForm
from .models import Student


def student_list(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.all()
    if query:
        students = students.filter(
            Q(student_name__icontains=query) | Q(roll_number__icontains=query)
        )
    return render(
        request,
        "student_list.html",
        {
            "students": students,
            "query": query,
            "total_students": Student.objects.count(),
        },
    )


def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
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
        form = StudentForm(request.POST, instance=student)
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
