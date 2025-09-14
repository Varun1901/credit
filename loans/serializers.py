from rest_framework import serializers
from .models import Loan
from customers.serializers import CustomerDetailSerializer

class LoanEligibilitySerializer(serializers.Serializer):
    customer_id = serializers.IntegerField(min_value=1)
    loan_amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=1000)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=50)
    tenure = serializers.IntegerField(min_value=1, max_value=60)
    
    def validate_loan_amount(self, value):
        """Validate loan amount"""
        if value <= 0:
            raise serializers.ValidationError("Loan amount must be positive")
        if value > 10000000:  # 1 crore limit
            raise serializers.ValidationError("Loan amount cannot exceed 1 crore")
        return value
    
    def validate_tenure(self, value):
        """Validate tenure"""
        if value <= 0:
            raise serializers.ValidationError("Tenure must be positive")
        if value > 60:  # 5 years maximum
            raise serializers.ValidationError("Tenure cannot exceed 60 months")
        return value

class LoanEligibilityResponseSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    approval = serializers.BooleanField()
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    corrected_interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure = serializers.IntegerField()
    monthly_installment = serializers.DecimalField(max_digits=12, decimal_places=2)

class LoanCreateSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField(min_value=1)
    loan_amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=1000)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2, min_value=0, max_value=50)
    tenure = serializers.IntegerField(min_value=1, max_value=60)
    
    def validate_loan_amount(self, value):
        """Validate loan amount"""
        if value <= 0:
            raise serializers.ValidationError("Loan amount must be positive")
        if value > 10000000:  # 1 crore limit
            raise serializers.ValidationError("Loan amount cannot exceed 1 crore")
        return value
    
    def validate_tenure(self, value):
        """Validate tenure"""
        if value <= 0:
            raise serializers.ValidationError("Tenure must be positive")
        if value > 60:  # 5 years maximum
            raise serializers.ValidationError("Tenure cannot exceed 60 months")
        return value

class LoanCreateResponseSerializer(serializers.Serializer):
    loan_id = serializers.IntegerField(allow_null=True)
    customer_id = serializers.IntegerField()
    loan_approved = serializers.BooleanField()
    message = serializers.CharField()
    monthly_installment = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)

class LoanDetailSerializer(serializers.ModelSerializer):
    loan_id = serializers.IntegerField(read_only=True)
    customer = CustomerDetailSerializer(read_only=True)
    monthly_installment = serializers.DecimalField(max_digits=12, decimal_places=2, source='monthly_repayment', read_only=True)
    
    class Meta:
        model = Loan
        fields = ['loan_id', 'customer', 'loan_amount', 'interest_rate', 'monthly_installment', 'tenure']

class CustomerLoanSerializer(serializers.ModelSerializer):
    loan_id = serializers.IntegerField(read_only=True)
    monthly_installment = serializers.DecimalField(max_digits=12, decimal_places=2, source='monthly_repayment', read_only=True)
    repayments_left = serializers.SerializerMethodField()
    
    class Meta:
        model = Loan
        fields = ['loan_id', 'loan_amount', 'interest_rate', 'monthly_installment', 'repayments_left']
    
    def get_repayments_left(self, obj):
        return obj.repayments_left