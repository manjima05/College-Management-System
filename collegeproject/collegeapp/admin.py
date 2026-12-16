from django.contrib import admin
from django.urls import path, reverse
from django.http import JsonResponse

from .models import (
    Department,
    Course,
    Student,
    Teacher,
    Attendance,
    FeeStructure,
    StudentFee,
    FeePayment
)


# ==============================
# 1. DEPARTMENT ADMIN
# ==============================

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'department_name'
    )

    search_fields = (
        'department_name',
    )


# ==============================
# 2. COURSE ADMIN
# ==============================

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'course_name',
        'department',
        'duration'
    )

    list_filter = (
        'department',
    )

    search_fields = (
        'course_name',
    )


# ==============================
# 3. STUDENT ADMIN
# ==============================

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'admission_number',
        'full_name',
        'department',
        'course',
        'semester'
    )

    list_filter = (
        'department',
        'course',
        'semester'
    )

    search_fields = (
        'full_name',
        'admission_number',
        'phone_number'
    )


# ==============================
# 4. TEACHER ADMIN
# ==============================

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'employee_id',
        'full_name',
        'department',
        'joining_date'
    )

    list_filter = (
        'department',
    )

    search_fields = (
        'full_name',
        'employee_id'
    )


# ==============================
# 5. ATTENDANCE ADMIN
# ==============================

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'student',
        'teacher',
        'date',
        'status'
    )

    list_filter = (
        'date',
        'status'
    )

    search_fields = (
        'student__full_name',
        'teacher__full_name'
    )


# ==============================
# 6. FEE STRUCTURE ADMIN
# ==============================

@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'course',
        'fee_name',
        'amount',
        'academic_year'
    )

    list_filter = (
        'course',
        'academic_year'
    )

    search_fields = (
        'fee_name',
    )


# ==============================
# 7. STUDENT FEE ADMIN
# ==============================

@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'student',
        'fee_structure',
        'total_amount',
        'paid_amount',
        'pending_amount',
        'payment_status'
    )

    list_filter = (
        'fee_structure',
        'student__department'
    )

    search_fields = (
        'student__full_name',
        'student__admission_number',
        'fee_structure__fee_name'
    )

    readonly_fields = (
        'total_amount',
        'paid_amount',
        'pending_amount',
        'payment_status'
    )

    # Prevent changing existing fee assignment

    def get_readonly_fields(self, request, obj=None):

        readonly = list(
            super().get_readonly_fields(request, obj)
        )

        if obj:

            readonly.extend([
                'student',
                'fee_structure'
            ])

        return readonly

    # Custom AJAX URL

    def get_urls(self):

        urls = super().get_urls()

        custom_urls = [
            path(
                'fee-structure-options/',
                self.admin_site.admin_view(
                    self.fee_structure_options
                ),
                name='collegeapp_studentfee_fee_structure_options'
            ),
        ]

        return custom_urls + urls

    # Return fee structures based on student's course

    def fee_structure_options(self, request):

        student_id = request.GET.get('student_id')

        fee_structures = []

        if student_id:

            student = Student.objects.filter(
                pk=student_id
            ).first()

            if student:

                fee_structures = list(
                    FeeStructure.objects.filter(
                        course_id=student.course_id
                    ).order_by(
                        'fee_name'
                    ).values(
                        'id',
                        'fee_name',
                        'academic_year',
                        'amount'
                    )
                )

        return JsonResponse({
            'fee_structures': fee_structures
        })

    # Add AJAX URL to student dropdown

    def formfield_for_foreignkey(
        self,
        db_field,
        request,
        **kwargs
    ):

        field = super().formfield_for_foreignkey(
            db_field,
            request,
            **kwargs
        )

        if db_field.name == 'student' and field:

            field.widget.attrs[
                'data-fee-structures-url'
            ] = reverse(
                'admin:collegeapp_studentfee_fee_structure_options'
            )

        return field

    # Load JavaScript

    class Media:

        js = (
            'admin/js/student_fee.js',
        )


# ==============================
# 8. FEE PAYMENT ADMIN
# ==============================

@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'student_fee',
        'amount',
        'payment_date',
        'transaction_id',
        'is_cancelled'
    )

    list_filter = (
        'payment_date',
        'is_cancelled'
    )

    search_fields = (
        'transaction_id',
        'student_fee__student__full_name'
    )

    # Existing payment records cannot be edited

    def get_readonly_fields(self, request, obj=None):

        if obj:

            return [
                field.name
                for field in self.model._meta.fields
            ]

        return super().get_readonly_fields(
            request,
            obj
        )

    # Prevent payment deletion

    def has_delete_permission(self, request, obj=None):

        return False
