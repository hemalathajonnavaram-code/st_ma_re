from django import forms

from .models import Student


class StudentFilterForm(forms.Form):
    q = forms.CharField(required=False)
    department = forms.ChoiceField(required=False)
    gender = forms.ChoiceField(
        required=False,
        choices=[("", "All genders"), *Student.Gender.choices],
    )
    minimum_marks = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=100,
        widget=forms.NumberInput(attrs={"min": 0, "max": 100, "step": "0.01"}),
    )
    maximum_marks = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=100,
        widget=forms.NumberInput(attrs={"min": 0, "max": 100, "step": "0.01"}),
    )

    def __init__(self, *args, departments=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["department"].choices = [
            ("", "All departments"),
            *((department, department) for department in departments),
        ]

    def clean(self):
        cleaned_data = super().clean()
        minimum_marks = cleaned_data.get("minimum_marks")
        maximum_marks = cleaned_data.get("maximum_marks")
        if (
            minimum_marks is not None
            and maximum_marks is not None
            and minimum_marks > maximum_marks
        ):
            raise forms.ValidationError(
                "Minimum marks cannot be greater than maximum marks."
            )
        return cleaned_data


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "roll_number",
            "student_name",
            "age",
            "gender",
            "department",
            "email",
            "phone",
            "marks",
            "photo",
        ]
        labels = {
            "roll_number": "Roll number",
            "student_name": "Student name",
            "age": "Age",
            "gender": "Gender",
            "department": "Department",
            "email": "Email address",
            "phone": "Phone number",
            "marks": "Marks",
            "photo": "Student photo",
        }
        help_texts = {
            "photo": "Optional. Choose an image up to 5 MB.",
        }
        widgets = {
            "roll_number": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. STU-2026-001"}
            ),
            "student_name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Enter student's full name"}
            ),
            "age": forms.NumberInput(
                attrs={"class": "form-control", "placeholder": "Enter age", "min": 0}
            ),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "department": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. Computer Science"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "form-control", "placeholder": "student@example.com"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Enter phone number"}
            ),
            "marks": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "0.00 - 100.00",
                    "min": 0,
                    "max": 100,
                    "step": "0.01",
                }
            ),
            "photo": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if photo and photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("The photo must be 5 MB or smaller.")
        return photo
