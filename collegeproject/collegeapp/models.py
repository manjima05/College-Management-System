from decimal import Decimal

from django.db import models, transaction
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.utils import timezone

# ==============================
# 1. DEPARTMENT MODEL
# ==============================

class Department(models.Model):

    department_name = models.CharField(
        max_length=100,
        unique=True
    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.department_name

# ==============================
# 2. COURSE MODEL
# ==============================

class Course(models.Model):

    course_name = models.CharField(max_length=100)

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='courses'
    )

    duration = models.CharField(max_length=50)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['course_name', 'department'],
                name='unique_course_in_department'
            )
        ]

    def clean(self):
        super().clean()

        if self.pk:
            old = Course.objects.get(pk=self.pk)

            if (
                old.department_id != self.department_id
                and (
                    self.students.exists()
                    or self.fee_structures.exists()
                )
            ):
                raise ValidationError({
                    'department': (
                        'Department cannot be changed after '
                        'students or fee structures are assigned.'
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.course_name

# ==============================
# 3. STUDENT MODEL
# ==============================

class Student(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student'
    )

    full_name = models.CharField(max_length=100)

    # Student profile photo
    photo = models.ImageField(
        upload_to='students/',
        blank=True,
        null=True
    )

    date_of_birth = models.DateField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    phone_number = models.CharField(max_length=15)

    address = models.TextField()

    admission_number = models.CharField(
        max_length=30,
        unique=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='students'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='students'
    )

    semester = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)]
    )

    admission_date = models.DateField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(semester__gte=1),
                name='student_semester_at_least_one'
            )
        ]

    def clean(self):
        super().clean()

        # One user cannot be both student and teacher.
        if self.user_id and Teacher.objects.filter(
            user_id=self.user_id
        ).exists():
            raise ValidationError({
                'user': 'This user is already registered as a teacher.'
            })

        # Course must belong to selected department.
        if self.course_id and self.department_id:

            course_department = Course.objects.filter(
                pk=self.course_id
            ).values_list('department_id', flat=True).first()

            if (
                course_department is not None
                and course_department != self.department_id
            ):
                raise ValidationError({
                    'course': (
                        'Selected course does not belong '
                        'to this department.'
                    )
                })

        # Protect existing academic records.
        if self.pk:
            old = Student.objects.get(pk=self.pk)

            changed = (
                old.department_id != self.department_id
                or old.course_id != self.course_id
            )

            if changed and (
                self.attendance.exists()
                or self.fees.exists()
            ):
                raise ValidationError(
                    'Department or course cannot be changed '
                    'after attendance or fee records exist.'
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name

# ==============================
# 4. TEACHER MODEL
# ==============================

class Teacher(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher'
    )

    employee_id = models.CharField(
        max_length=30,
        unique=True
    )

    full_name = models.CharField(max_length=100)

    # Teacher profile photo
    photo = models.ImageField(
        upload_to='teachers/',
        blank=True,
        null=True
    )

    date_of_birth = models.DateField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    phone_number = models.CharField(max_length=15)

    address = models.TextField()

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='teachers'
    )

    joining_date = models.DateField()

    def clean(self):
        super().clean()

        # One user cannot be both student and teacher.
        if self.user_id and Student.objects.filter(
            user_id=self.user_id
        ).exists():
            raise ValidationError({
                'user': 'This user is already registered as a student.'
            })

        if self.pk:
            old = Teacher.objects.get(pk=self.pk)

            if (
                old.department_id != self.department_id
                and self.attendance.exists()
            ):
                raise ValidationError({
                    'department': (
                        'Department cannot be changed after '
                        'attendance records exist.'
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name

# ==============================
# 5. ATTENDANCE MODEL
# ==============================

class Attendance(models.Model):

    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Leave', 'Leave'),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='attendance'
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.PROTECT,
        related_name='attendance'
    )

    date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'date'],
                name='unique_student_attendance_per_day'
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=['Present', 'Absent', 'Leave']
                ),
                name='valid_attendance_status'
            )
        ]

    def clean(self):
        super().clean()

        if self.student_id and self.teacher_id:

            student_department = Student.objects.filter(
                pk=self.student_id
            ).values_list('department_id', flat=True).first()

            teacher_department = Teacher.objects.filter(
                pk=self.teacher_id
            ).values_list('department_id', flat=True).first()

            if (
                student_department is not None
                and teacher_department is not None
                and student_department != teacher_department
            ):
                raise ValidationError({
                    'teacher': (
                        'Teacher can mark attendance only '
                        'for students in their department.'
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f'{self.student.full_name} - '
            f'{self.date} - {self.status}'
        )

# ==============================
# 6. FEE STRUCTURE MODEL
# ==============================

class FeeStructure(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='fee_structures'
    )

    fee_name = models.CharField(max_length=100)

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    academic_year = models.CharField(max_length=20)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['course', 'fee_name', 'academic_year'],
                name='unique_course_fee_academic_year'
            ),
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name='fee_structure_amount_positive'
            )
        ]

    def clean(self):
        super().clean()

        if self.pk:
            old = FeeStructure.objects.get(pk=self.pk)

            if (
                old.course_id != self.course_id
                and self.student_fees.exists()
            ):
                raise ValidationError({
                    'course': (
                        'Course cannot be changed after '
                        'this fee is assigned to students.'
                    )
                })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.course.course_name} - {self.fee_name}'

# ==============================
# 7. STUDENT FEE MODEL
# ==============================

class StudentFee(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='fees'
    )

    fee_structure = models.ForeignKey(
        FeeStructure,
        on_delete=models.PROTECT,
        related_name='student_fees'
    )

    # Snapshot of assigned fee amount.
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'fee_structure'],
                name='unique_student_fee'
            ),
            models.CheckConstraint(
                condition=models.Q(total_amount__gt=0),
                name='student_fee_amount_positive'
            )
        ]

    def clean(self):
        super().clean()

        if self.student_id and self.fee_structure_id:

            student_course = Student.objects.filter(
                pk=self.student_id
            ).values_list('course_id', flat=True).first()

            fee_course = FeeStructure.objects.filter(
                pk=self.fee_structure_id
            ).values_list('course_id', flat=True).first()

            if (
                student_course is not None
                and fee_course is not None
                and student_course != fee_course
            ):
                raise ValidationError({
                    'fee_structure': (
                        'This fee structure does not belong '
                        'to the student course.'
                    )
                })

        if self.pk:
            old = StudentFee.objects.get(pk=self.pk)

            if (
                old.student_id != self.student_id
                or old.fee_structure_id != self.fee_structure_id
            ):
                raise ValidationError(
                    'Student and fee structure cannot be changed '
                    'after fee assignment.'
                )

            if old.total_amount != self.total_amount:
                raise ValidationError(
                    'Assigned fee amount cannot be changed.'
                )

    def save(self, *args, **kwargs):

        with transaction.atomic():

            if not self.pk and self.fee_structure_id:

                fee_structure = FeeStructure.objects.get(
                    pk=self.fee_structure_id
                )

                self.total_amount = fee_structure.amount

            self.full_clean()
            super().save(*args, **kwargs)

    @property
    def paid_amount(self):

        return self.payments.filter(
            is_cancelled=False
        ).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

    @property
    def pending_amount(self):
        return self.total_amount - self.paid_amount

    @property
    def payment_status(self):

        if self.paid_amount == Decimal('0.00'):
            return 'Unpaid'

        if self.pending_amount > Decimal('0.00'):
            return 'Partially Paid'

        return 'Paid'

    def __str__(self):
        return (
            f'{self.student.full_name} - '
            f'{self.fee_structure.fee_name}'
        )

# ==============================
# 8. FEE PAYMENT MODEL
# ==============================

class FeePayment(models.Model):

    student_fee = models.ForeignKey(
        StudentFee,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    payment_date = models.DateField(auto_now_add=True)

    transaction_id = models.CharField(
        max_length=100,
        unique=True
    )

    is_cancelled = models.BooleanField(default=False)

    cancelled_at = models.DateTimeField(
        null=True,
        blank=True
    )

    cancellation_reason = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name='fee_payment_amount_positive'
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(is_cancelled=False)
                    | (
                        models.Q(cancelled_at__isnull=False)
                        & ~models.Q(cancellation_reason='')
                    )
                ),
                name='cancelled_payment_requires_details'
            )
        ]

    def clean(self):
        super().clean()

        if self.is_cancelled:

            if not self.cancellation_reason.strip():
                raise ValidationError({
                    'cancellation_reason': (
                        'Cancellation reason is required.'
                    )
                })

            if not self.cancelled_at:
                raise ValidationError({
                    'cancelled_at': (
                        'Cancellation date and time are required.'
                    )
                })

            return

        if self.student_fee_id and self.amount is not None:

            student_fee = StudentFee.objects.filter(
                pk=self.student_fee_id
            ).first()

            if student_fee:

                previous_payments = student_fee.payments.filter(
                    is_cancelled=False
                ).exclude(
                    pk=self.pk
                ).aggregate(
                    total=Sum('amount')
                )

                already_paid = (
                    previous_payments['total']
                    or Decimal('0.00')
                )

                if (
                    already_paid + self.amount
                    > student_fee.total_amount
                ):
                    raise ValidationError({
                        'amount': (
                            'Payment exceeds the pending fee amount.'
                        )
                    })

    def save(self, *args, **kwargs):

        with transaction.atomic():

            if self.pk:

                old = FeePayment.objects.get(pk=self.pk)

                if old.is_cancelled:
                    raise ValidationError(
                        'Cancelled payment cannot be modified.'
                    )

                if (
                    old.student_fee_id != self.student_fee_id
                    or old.amount != self.amount
                    or old.transaction_id != self.transaction_id
                    or old.payment_date != self.payment_date
                ):
                    raise ValidationError(
                        'Existing payment details cannot be changed.'
                    )

                if self.is_cancelled and not self.cancelled_at:
                    self.cancelled_at = timezone.now()

            elif self.is_cancelled:
                raise ValidationError(
                    'New payment cannot be created as cancelled.'
                )

            self.full_clean()
            super().save(*args, **kwargs)

    def cancel(self, reason):

        if not reason or not reason.strip():
            raise ValidationError(
                'Cancellation reason is required.'
            )

        with transaction.atomic():

            payment = FeePayment.objects.get(pk=self.pk)

            if payment.is_cancelled:
                raise ValidationError(
                    'This payment is already cancelled.'
                )

            payment.is_cancelled = True
            payment.cancelled_at = timezone.now()
            payment.cancellation_reason = reason.strip()

            payment.save()

        self.refresh_from_db()

    def delete(self, *args, **kwargs):
        raise ValidationError(
            'Payment cannot be deleted. Cancel it with a reason instead.'
        )

    def __str__(self):
        return (
            f'{self.student_fee.student.full_name} - '
            f'{self.amount}'
        )