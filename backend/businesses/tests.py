from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from datetime import date
from businesses.models.employee import Employee
from businesses.serializers.employee import EmployeeSerializer
from rest_framework.validators import UniqueValidator, UniqueTogetherValidator

class EmployeeValidatorTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        self.valid_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'work_mail': 'john.doe@company.com',
            'personal_mail': 'john.doe@gmail.com',
            'date_of_birth': '1990-01-01',
            'phone': '1234567890',
            'gender': 'Male',
            'join_date': '2023-01-01',
            'status': 1,
            'office_id': 'OFF001',
            'user_id': str(self.user.id),
            'created_by': self.user.id,
            'updated_by': self.user.id
        }

    def test_unique_work_mail_validator(self):
        """Test UniqueValidator for work_mail field"""
        # Create first employee
        Employee.objects.create(**self.valid_data)
        
        # Try to create second employee with same work_mail
        duplicate_employee = Employee(**self.valid_data)
        with self.assertRaises(ValidationError) as context:
            duplicate_employee.full_clean()
        
        self.assertTrue('work_mail' in str(context.exception))

    def test_phone_number_validator(self):
        """Test custom validator for phone number format"""
        self.valid_data['phone'] = 'abc123'  # Invalid phone format
        employee = Employee(**self.valid_data)
        
        with self.assertRaises(ValidationError) as context:
            employee.full_clean()
        
        self.assertTrue('phone' in str(context.exception))

    def test_date_of_birth_validator(self):
        """Test date_of_birth is not in future"""
        self.valid_data['date_of_birth'] = '2025-01-01'  # Future date
        employee = Employee(**self.valid_data)
        
        with self.assertRaises(ValidationError) as context:
            employee.full_clean()
        
        self.assertTrue('date_of_birth' in str(context.exception))

class EmployeeSerializerTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        
        self.valid_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'work_mail': 'john.doe@company.com',
            'personal_mail': 'john.doe@gmail.com',
            'date_of_birth': '1990-01-01',
            'phone': '1234567890',
            'gender': 'Male',
            'join_date': '2023-01-01',
            'status': 1,
            'office_id': 'OFF001',
            'user_id': str(self.user.id),
            'created_by': self.user.id,
            'updated_by': self.user.id
        }

    def test_serializer_validation(self):
        """Test serializer field validation"""
        serializer = EmployeeSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())

    def test_required_fields(self):
        """Test required fields validation"""
        invalid_data = self.valid_data.copy()
        required_fields = ['first_name', 'work_mail', 'phone']
        
        for field in required_fields:
            del invalid_data[field]
            serializer = EmployeeSerializer(data=invalid_data)
            self.assertFalse(serializer.is_valid())
            self.assertIn(field, serializer.errors)
            invalid_data[field] = self.valid_data[field]  # restore field for next iteration

    def test_email_format_validator(self):
        """Test email format validation"""
        invalid_data = self.valid_data.copy()
        invalid_data['work_mail'] = 'invalid-email'
        
        serializer = EmployeeSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('work_mail', serializer.errors)