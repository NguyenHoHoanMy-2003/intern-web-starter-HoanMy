from common.constants import Gender
from base.models import TimeStampedModel
from oauth.constants import AccountStatus
from oauth.models import User, Role
from django.db import models
from django.utils import timezone
from django.core.validators import RegexValidator, EmailValidator
from django.core.exceptions import ValidationError
from datetime import date

def validate_birth_date(value):
    if value and value > date.today():
        raise ValidationError('Date of birth cannot be in the future')

def avatar_file(instance, filename):
    return "\\".join(['employees', str(instance.id), filename])

class Employee(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="employees")
    first_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    office = models.ForeignKey('hr.Office', on_delete=models.CASCADE, blank=True, related_name="employees", null=True)
    work_mail = models.EmailField(
        max_length=255, 
        null=True,
        validators=[EmailValidator()]
    )
    personal_mail = models.EmailField(max_length=255, null=True)
    date_of_birth = models.DateField(null=True, validators=[validate_birth_date])
    phone = models.CharField(
        max_length=15, 
        null=True, 
        blank=True,
        validators=[
            RegexValidator(
                regex=r'^\d{10,15}$',
                message="Phone number must be between 10 and 15 digits"
            )
        ]
    )
    gender = models.CharField(max_length=20, choices=Gender.CHOICES, default=Gender.MALE, blank=True, null=True)
    avatar = models.ImageField(upload_to=avatar_file, max_length=255, blank=True, null=True)
    join_date = models.DateField(default=timezone.now)
    roles = models.ManyToManyField(Role, related_name="employees", blank=True)
    status = models.SmallIntegerField(choices=AccountStatus.CHOICES, default=AccountStatus.DEACTIVE, blank=True)

    class Meta:
        db_table = "employees"

    @property
    def photo_value(self):
        return self.avatar

    @property
    def image_attr(self):
        return self.avatar