from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"
        OTHER = "Other", "Other"

    roll_number = models.CharField(max_length=30, unique=True)
    student_name = models.CharField(max_length=150)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=Gender.choices)
    department = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    photo = models.ImageField(upload_to="student_photos/", blank=True)

    class Meta:
        ordering = ["student_name", "roll_number"]

    def __str__(self):
        return f"{self.student_name} ({self.roll_number})"
