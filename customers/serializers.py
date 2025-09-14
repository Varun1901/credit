from rest_framework import serializers
from .models import Customer

class CustomerRegistrationSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(max_length=100, min_length=1)
    last_name = serializers.CharField(max_length=100, min_length=1)
    age = serializers.IntegerField(min_value=18, max_value=100)
    monthly_income = serializers.DecimalField(max_digits=12, decimal_places=2, source='monthly_salary', min_value=0)
    phone_number = serializers.CharField(max_length=15, min_length=10)
    
    class Meta:
        model = Customer
        fields = ['first_name', 'last_name', 'age', 'monthly_income', 'phone_number']
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        import re
        # Remove all non-digit characters
        phone_digits = re.sub(r'\D', '', value)
        
        # Check if it's a valid length (10-15 digits)
        if not (10 <= len(phone_digits) <= 15):
            raise serializers.ValidationError("Phone number must be between 10 and 15 digits")
        
        return value
    
    def validate_first_name(self, value):
        """Validate first name"""
        if not value.strip():
            raise serializers.ValidationError("First name cannot be empty")
        return value.strip()
    
    def validate_last_name(self, value):
        """Validate last name"""
        if not value.strip():
            raise serializers.ValidationError("Last name cannot be empty")
        return value.strip()
    
    def create(self, validated_data):
        # Calculate approved limit: 36 * monthly_salary (rounded to nearest lakh)
        monthly_salary = validated_data['monthly_salary']
        approved_limit = round((36 * monthly_salary) / 100000) * 100000
        
        customer = Customer.objects.create(
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            age=validated_data['age'],
            phone_number=validated_data['phone_number'],
            monthly_salary=monthly_salary,
            approved_limit=approved_limit,
            current_debt=0
        )
        return customer

class CustomerResponseSerializer(serializers.ModelSerializer):
    customer_id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    monthly_income = serializers.DecimalField(max_digits=12, decimal_places=2, source='monthly_salary', read_only=True)
    
    class Meta:
        model = Customer
        fields = ['customer_id', 'name', 'age', 'monthly_income', 'approved_limit', 'phone_number']

class CustomerDetailSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='customer_id', read_only=True)
    
    class Meta:
        model = Customer
        fields = ['id', 'first_name', 'last_name', 'phone_number', 'age']