from django.urls import path
from . import views


urlpatterns = [

    # ==============================
    # STUDENT URLS
    # ==============================

    path(
        'student/register/',
        views.student_register,
        name='student_register'
    ),

    path(
        'student/login/',
        views.student_login,
        name='student_login'
    ),

    path(
        'student/dashboard/',
        views.student_dashboard,
        name='student_dashboard'
    ),

    path(
        'student/logout/',
        views.student_logout,
        name='student_logout'
    ),

    path(
        'student/profile/edit/',
        views.student_profile_edit,
        name='student_profile_edit'
    ),

    path(
        'student/fees/',
        views.student_fee_details,
        name='student_fee_details'
    ),

    path(
        'student/attendance/',
        views.student_attendance_history,
        name='student_attendance_history'
    ),


    # ==============================
    # ADMIN URLS
    # ==============================

    path(
        'admin/teacher/create/',
        views.teacher_create,
        name='teacher_create'
    ),


    # ==============================
    # TEACHER URLS
    # ==============================

    path(
        'teacher/login/',
        views.teacher_login,
        name='teacher_login'
    ),

    path(
        'teacher/dashboard/',
        views.teacher_dashboard,
        name='teacher_dashboard'
    ),

    path(
        'teacher/logout/',
        views.teacher_logout,
        name='teacher_logout'
    ),

    path(
        'teacher/profile/edit/',
        views.teacher_profile_edit,
        name='teacher_profile_edit'
    ),


    # ==============================
    # ATTENDANCE URLS
    # ==============================

    path(
        'teacher/attendance/mark/',
        views.mark_attendance,
        name='mark_attendance'
    ),

]
