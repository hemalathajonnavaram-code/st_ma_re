import io
import os

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Student


def create_png(size=(1, 1), noise=False):
    image = Image.frombytes(
        "RGB",
        size,
        os.urandom(size[0] * size[1] * 3) if noise else bytes(size[0] * size[1] * 3),
    )
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


class StudentManagementTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            roll_number="STU-001",
            student_name="Avery Carter",
            age=20,
            gender=Student.Gender.OTHER,
            department="Computer Science",
            email="avery@example.com",
            phone="555-0101",
            marks="87.50",
        )

    def test_dashboard_shows_count_and_searches_name_and_roll_number(self):
        response = self.client.get(reverse("student_list"))
        self.assertContains(response, "Avery Carter")
        self.assertContains(response, "Total students")
        self.assertEqual(response.context["total_students"], 1)

        self.assertContains(
            self.client.get(reverse("student_list"), {"q": "avery"}), "Avery Carter"
        )
        self.assertContains(
            self.client.get(reverse("student_list"), {"q": "stu-001"}), "Avery Carter"
        )
        self.assertNotContains(
            self.client.get(reverse("student_list"), {"q": "not found"}), "Avery Carter"
        )
        self.assertContains(response, "Average marks")
        self.assertContains(response, "Departments")

    def test_add_and_edit_student_with_photo(self):
        image = SimpleUploadedFile(
            "student.png",
            create_png(),
            content_type="image/png",
        )
        add_response = self.client.post(
            reverse("add_student"),
            {
                "roll_number": "STU-002",
                "student_name": "Jordan Lee",
                "age": 19,
                "gender": "Female",
                "department": "Mathematics",
                "email": "jordan@example.com",
                "phone": "555-0102",
                "marks": "92.00",
                "photo": image,
            },
        )
        self.assertRedirects(add_response, reverse("student_list"))
        added_student = Student.objects.get(roll_number="STU-002")
        self.assertTrue(added_student.photo.name.startswith("student_photos/"))

        edit_response = self.client.post(
            reverse("edit_student", args=[added_student.pk]),
            {
                "roll_number": "STU-002",
                "student_name": "Jordan Lee Updated",
                "age": 20,
                "gender": "Female",
                "department": "Mathematics",
                "email": "jordan@example.com",
                "phone": "555-0102",
                "marks": "92.00",
            },
        )
        self.assertRedirects(edit_response, reverse("student_list"))
        added_student.refresh_from_db()
        self.assertEqual(added_student.student_name, "Jordan Lee Updated")
        added_student.photo.delete()

    def test_dashboard_filters_by_department_gender_and_marks(self):
        Student.objects.create(
            roll_number="STU-002",
            student_name="Jordan Lee",
            age=19,
            gender=Student.Gender.MALE,
            department="Mathematics",
            email="jordan@example.com",
            phone="555-0102",
            marks="92.00",
        )
        response = self.client.get(
            reverse("student_list"),
            {
                "department": "Mathematics",
                "gender": Student.Gender.MALE,
                "minimum_marks": "90",
                "maximum_marks": "95",
            },
        )
        self.assertContains(response, "Jordan Lee")
        self.assertContains(response, "Male students")
        self.assertNotContains(response, "Avery Carter")
        self.assertEqual(response.context["result_count"], 1)

    def test_invalid_mark_filter_shows_validation_message(self):
        response = self.client.get(
            reverse("student_list"),
            {"minimum_marks": "95", "maximum_marks": "90"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Minimum marks cannot be greater than maximum marks.")

    def test_rejects_oversized_student_photo(self):
        image = SimpleUploadedFile(
            "large.png",
            create_png((1400, 1400), noise=True),
            content_type="image/png",
        )
        response = self.client.post(
            reverse("add_student"),
            {
                "roll_number": "STU-002",
                "student_name": "Jordan Lee",
                "age": 19,
                "gender": "Female",
                "department": "Mathematics",
                "email": "jordan@example.com",
                "phone": "555-0102",
                "marks": "92.00",
                "photo": image,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The photo must be 5 MB or smaller.")
        self.assertFalse(Student.objects.filter(roll_number="STU-002").exists())

    def test_rejects_duplicate_roll_number_and_marks_outside_range(self):
        invalid_response = self.client.post(
            reverse("add_student"),
            {
                "roll_number": "STU-001",
                "student_name": "Another Student",
                "age": 18,
                "gender": "Male",
                "department": "Physics",
                "email": "another@example.com",
                "phone": "555-0103",
                "marks": "101",
            },
        )
        self.assertEqual(invalid_response.status_code, 200)
        self.assertEqual(Student.objects.count(), 1)
        self.assertContains(invalid_response, "already exists")
        self.assertContains(invalid_response, "less than or equal to 100")

    def test_delete_requires_post_and_removes_record(self):
        delete_url = reverse("delete_student", args=[self.student.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 405)
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("student_list"))
        self.assertFalse(Student.objects.filter(pk=self.student.pk).exists())
