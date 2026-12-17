from django.test import TestCase
from django.urls import reverse

from .models import Student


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

    def test_add_and_edit_student(self):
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
            },
        )
        self.assertRedirects(add_response, reverse("student_list"))
        added_student = Student.objects.get(roll_number="STU-002")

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
