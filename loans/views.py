from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import date, timedelta
from decimal import Decimal
from django.shortcuts import get_object_or_404

from customers.models import Customer
from .models import Loan
from .serializers import (
    LoanEligibilitySerializer, LoanEligibilityResponseSerializer,
    LoanCreateSerializer, LoanCreateResponseSerializer,
    LoanDetailSerializer, CustomerLoanSerializer
)
from utils.credit_score import check_loan_eligibility, calculate_monthly_installment

@api_view(['POST'])
def check_eligibility(request):
    """
    Check loan eligibility for a customer
    """
    serializer = LoanEligibilitySerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid data', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    try:
        customer = Customer.objects.get(customer_id=data['customer_id'])
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check eligibility
    eligibility = check_loan_eligibility(
        customer=customer,
        loan_amount=data['loan_amount'],
        interest_rate=data['interest_rate'],
        tenure=data['tenure']
    )
    
    response_data = {
        'customer_id': data['customer_id'],
        'approval': eligibility['approval'],
        'interest_rate': data['interest_rate'],
        'corrected_interest_rate': eligibility['corrected_interest_rate'] or data['interest_rate'],
        'tenure': data['tenure'],
        'monthly_installment': eligibility['monthly_installment'] or Decimal('0.00')
    }
    
    response_serializer = LoanEligibilityResponseSerializer(data=response_data)
    if response_serializer.is_valid():
        return Response(response_serializer.data, status=status.HTTP_200_OK)
    
    return Response(
        {'error': 'Serialization error', 'details': response_serializer.errors},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )

@api_view(['POST'])
def create_loan(request):
    """
    Create a new loan if customer is eligible
    """
    serializer = LoanCreateSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid data', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    try:
        customer = Customer.objects.get(customer_id=data['customer_id'])
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check eligibility first
    eligibility = check_loan_eligibility(
        customer=customer,
        loan_amount=data['loan_amount'],
        interest_rate=data['interest_rate'],
        tenure=data['tenure']
    )
    
    if not eligibility['approval']:
        response_data = {
            'loan_id': None,
            'customer_id': data['customer_id'],
            'loan_approved': False,
            'message': eligibility['message'],
            'monthly_installment': None
        }
        
        response_serializer = LoanCreateResponseSerializer(data=response_data)
        if response_serializer.is_valid():
            return Response(response_serializer.data, status=status.HTTP_200_OK)
    
    # Create the loan
    start_date = date.today()
    end_date = start_date + timedelta(days=30 * data['tenure'])
    
    loan = Loan.objects.create(
        customer=customer,
        loan_amount=data['loan_amount'],
        tenure=data['tenure'],
        interest_rate=eligibility['corrected_interest_rate'],
        monthly_repayment=eligibility['monthly_installment'],
        emis_paid_on_time=0,
        start_date=start_date,
        end_date=end_date
    )
    
    # Update customer's current debt
    customer.current_debt += data['loan_amount']
    customer.save()
    
    response_data = {
        'loan_id': loan.loan_id,
        'customer_id': data['customer_id'],
        'loan_approved': True,
        'message': 'Loan approved successfully',
        'monthly_installment': eligibility['monthly_installment']
    }
    
    response_serializer = LoanCreateResponseSerializer(data=response_data)
    if response_serializer.is_valid():
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    return Response(
        {'error': 'Serialization error', 'details': response_serializer.errors},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )

@api_view(['GET'])
def view_loan(request, loan_id):
    """
    View details of a specific loan
    """
    try:
        loan = Loan.objects.select_related('customer').get(loan_id=loan_id)
    except Loan.DoesNotExist:
        return Response(
            {'error': 'Loan not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    serializer = LoanDetailSerializer(loan)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def view_customer_loans(request, customer_id):
    """
    View all loans for a specific customer
    """
    try:
        customer = Customer.objects.get(customer_id=customer_id)
    except Customer.DoesNotExist:
        return Response(
            {'error': 'Customer not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get only active loans
    loans = Loan.objects.filter(
        customer=customer,
        end_date__gte=date.today()
    )
    
    serializer = CustomerLoanSerializer(loans, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)