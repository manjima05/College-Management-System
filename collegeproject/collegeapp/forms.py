from django import forms
from django.contrib.auth.models import User

from .models import (
    Student,
    Teacher,
    Attendance
)


# ==============================
# 1. STUDENT REGISTRATION FORM
# ==============================

class StudentRegistrationForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150
    )

    email = forms.EmailField()

    password = forms.CharField(
        min_length=8,
        strip=False,
        widget=forms.PasswordInput
    )

    class Meta:

        model = Student

        fields = [
            'full_name',
            'date_of_birth',
            'gender',
            'phone_number',
            'address',
            'admission_number',
            'department',
            'course',
            'semester',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

    def clean_username(self):

        username = self.cleaned_data['username']

        if User.objects.filter(
            username=username
        ).exists():

            raise forms.ValidationError(
                "Username already exists."
            )

        return username

    def clean_email(self):

        email = self.cleaned_data['email'].lower()

        if User.objects.filter(
            email__iexact=email
        ).exists():

            raise forms.ValidationError(
                "Email already exists."
            )

        return email


# ==============================
# 2. TEACHER CREATION FORM
# ==============================

class TeacherCreationForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150
    )

    email = forms.EmailField()

    password = forms.CharField(
        min_length=8,
        strip=False,
        widget=forms.PasswordInput
    )

    class Meta:

        model = Teacher

        fields = [
            'employee_id',
            'full_name',
            'date_of_birth',
            'gender',
            'phone_number',
            'address',
            'department',
            'joining_date',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'joining_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

    def clean_username(self):

        username = self.cleaned_data['username']

        if User.objects.filter(
            username=username
        ).exists():

            raise forms.ValidationError(
                "Username already exists."
            )

        return username

    def clean_email(self):

        email = self.cleaned_data['email'].lower()

        if User.objects.filter(
            email__iexact=email
        ).exists():

            raise forms.ValidationError(
                "Email already exists."
            )

        return email


# ==============================
# 3. ATTENDANCE FORM
# ==============================

class AttendanceForm(forms.ModelForm):

    class Meta:

        model = Attendance

        fields = [
            'student',
            'date',
            'status',
        ]

        widgets = {
            'date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

    def __init__(self, *args, **kwargs):

        teacher = kwargs.pop('teacher', None)

        super().__init__(*args, **kwargs)

        # Show only students from teacher's department

        if teacher:

            self.fields['student'].queryset = (
                Student.objects.filter(
                    department=teacher.department
                )
            )

        else:

            self.fields['student'].queryset = (
                Student.objects.none()
            )


# ==============================
# 4. STUDENT PROFILE EDIT FORM
# ==============================

class StudentProfileEditForm(forms.ModelForm):

    class Meta:

        model = Student

        fields = [
            'full_name',
            'date_of_birth',
            'gender',
            'phone_number',
            'address',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }


# ==============================
# 5. TEACHER PROFILE EDIT FORM
# ==============================

class TeacherProfileEditForm(forms.ModelForm):

    class Meta:

        model = Teacher

        fields = [
            'full_name',
            'date_of_birth',
            'gender',
            'phone_number',
            'address',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }
