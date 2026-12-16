from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction, IntegrityError
from django.core.exceptions import ValidationError

from .forms import (
    StudentProfileEditForm,
    StudentRegistrationForm,
    TeacherCreationForm,
    AttendanceForm,
    TeacherProfileEditForm
)

from .models import (
    Attendance,
    StudentFee,
    FeePayment
)


# ==============================
# ADMIN CHECK
# ==============================

def is_admin(user):

    return user.is_authenticated and user.is_superuser


# ==============================
# STUDENT MODULE
# ==============================

# Student Registration

def student_register(request):

    if request.method == 'POST':

        form = StudentRegistrationForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():

                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password']
                    )

                    student = form.save(commit=False)
                    student.user = user
                    student.save()

            except ValidationError as e:

                form.add_error(None, e)

            except IntegrityError:

                form.add_error(
                    None,
                    "Registration failed. Please check your details."
                )

            else:

                messages.success(
                    request,
                    "Registration successful!"
                )

                return redirect('student_login')

    else:

        form = StudentRegistrationForm()

    return render(
        request,
        'student_register.html',
        {'form': form}
    )


# Student Login

def student_login(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            if hasattr(user, 'student'):

                login(request, user)

                return redirect('student_dashboard')

            else:

                messages.error(
                    request,
                    "This account is not a student account."
                )

    else:

        form = AuthenticationForm()

    return render(
        request,
        'student_login.html',
        {'form': form}
    )


# Student Dashboard

@login_required
def student_dashboard(request):

    if not hasattr(request.user, 'student'):

        return redirect('student_login')

    student = request.user.student

    return render(
        request,
        'student_dashboard.html',
        {'student': student}
    )


# Student Logout

@login_required
def student_logout(request):

    if request.method == 'POST':

        logout(request)

        return redirect('student_login')

    return redirect('student_dashboard')


# Student Profile Edit

@login_required
def student_profile_edit(request):

    if not hasattr(request.user, 'student'):

        return redirect('student_login')

    student = request.user.student

    if request.method == 'POST':

        form = StudentProfileEditForm(
            request.POST,
            instance=student
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Profile updated successfully!"
            )

            return redirect('student_dashboard')

    else:

        form = StudentProfileEditForm(
            instance=student
        )

    return render(
        request,
        'student_profile_edit.html',
        {'form': form}
    )


# Student Fee Details

@login_required
def student_fee_details(request):

    if not hasattr(request.user, 'student'):

        return redirect('student_login')

    student = request.user.student

    student_fees = StudentFee.objects.filter(
        student=student
    ).select_related(
        'fee_structure'
    )

    payments = FeePayment.objects.filter(
        student_fee__student=student
    ).select_related(
        'student_fee',
        'student_fee__fee_structure'
    ).order_by(
        '-payment_date'
    )

    return render(
        request,
        'student_fee_details.html',
        {
            'student_fees': student_fees,
            'payments': payments
        }
    )


# Student Attendance History

@login_required
def student_attendance_history(request):

    if not hasattr(request.user, 'student'):

        return redirect('student_login')

    student = request.user.student

    attendance_records = Attendance.objects.filter(
        student=student
    ).order_by(
        '-date'
    )

    return render(
        request,
        'student_attendance_history.html',
        {
            'attendance_records': attendance_records
        }
    )


# ==============================
# ADMIN MODULE
# ==============================

# Teacher Creation

@user_passes_test(
    is_admin,
    login_url='admin:login'
)
def teacher_create(request):

    if request.method == 'POST':

        form = TeacherCreationForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():

                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password']
                    )

                    teacher = form.save(commit=False)
                    teacher.user = user
                    teacher.save()

            except ValidationError as e:

                form.add_error(None, e)

            except IntegrityError:

                form.add_error(
                    None,
                    "Teacher creation failed. Please check the details."
                )

            else:

                messages.success(
                    request,
                    "Teacher account created successfully!"
                )

                return redirect('teacher_create')

    else:

        form = TeacherCreationForm()

    return render(
        request,
        'teacher_create.html',
        {'form': form}
    )


# ==============================
# TEACHER MODULE
# ==============================

# Teacher Login

def teacher_login(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            if hasattr(user, 'teacher'):

                login(request, user)

                return redirect('teacher_dashboard')

            else:

                messages.error(
                    request,
                    "This account is not a teacher account."
                )

    else:

        form = AuthenticationForm()

    return render(
        request,
        'teacher_login.html',
        {'form': form}
    )


# Teacher Dashboard

@login_required
def teacher_dashboard(request):

    if not hasattr(request.user, 'teacher'):

        return redirect('teacher_login')

    teacher = request.user.teacher

    return render(
        request,
        'teacher_dashboard.html',
        {'teacher': teacher}
    )


# Teacher Profile Edit

@login_required
def teacher_profile_edit(request):

    if not hasattr(request.user, 'teacher'):

        return redirect('teacher_login')

    teacher = request.user.teacher

    if request.method == 'POST':

        form = TeacherProfileEditForm(
            request.POST,
            instance=teacher
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Profile updated successfully!"
            )

            return redirect('teacher_dashboard')

    else:

        form = TeacherProfileEditForm(
            instance=teacher
        )

    return render(
        request,
        'teacher_profile_edit.html',
        {'form': form}
    )


# Teacher Logout

@login_required
def teacher_logout(request):

    if request.method == 'POST':

        logout(request)

        return redirect('teacher_login')

    return redirect('teacher_dashboard')


# ==============================
# ATTENDANCE MODULE
# ==============================

# Mark Student Attendance

@login_required
def mark_attendance(request):

    if not hasattr(request.user, 'teacher'):

        return redirect('teacher_login')

    teacher = request.user.teacher

    if request.method == 'POST':

        form = AttendanceForm(
            request.POST,
            teacher=teacher
        )

        if form.is_valid():

            try:

                with transaction.atomic():

                    attendance = form.save(commit=False)

                    attendance.teacher = teacher

                    attendance.save()

            except ValidationError as e:

                form.add_error(None, e)

            except IntegrityError:

                form.add_error(
                    None,
                    "Attendance already exists for this student and date."
                )

            else:

                messages.success(
                    request,
                    "Attendance marked successfully!"
                )

                return redirect('mark_attendance')

    else:

        form = AttendanceForm(
            teacher=teacher
        )

    return render(
        request,
        'mark_attendance.html',
        {'form': form}
    )
