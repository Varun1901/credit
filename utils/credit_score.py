from datetime import date, timedelta
from decimal import Decimal
import math

def calculate_monthly_installment(loan_amount, interest_rate, tenure):
    """Calculate monthly installment using compound interest formula"""
    monthly_rate = Decimal(interest_rate) / Decimal(100) / Decimal(12)
    
    if monthly_rate == 0:
        return Decimal(loan_amount) / Decimal(tenure)
    
    # EMI = P * [r(1+r)^n] / [(1+r)^n - 1]
    factor = (1 + monthly_rate) ** tenure
    emi = Decimal(loan_amount) * monthly_rate * factor / (factor - 1)
    
    return round(emi, 2)

def calculate_credit_score(customer):
    """
    Calculate credit score based on:
    i. Past Loans paid on time (35%)
    ii. Number of loans taken in past (20%)
    iii. Loan activity in current year (20%)
    iv. Loan approved volume (15%)
    v. If sum of current loans > approved limit, score = 0 (10%)
    """
    from loans.models import Loan
    
    loans = Loan.objects.filter(customer=customer)
    
    if not loans.exists():
        return 50  # Default score for new customers
    
    # Check if current debt exceeds approved limit
    current_active_loans = loans.filter(end_date__gte=date.today())
    current_debt_sum = sum(loan.loan_amount for loan in current_active_loans)
    
    if current_debt_sum > customer.approved_limit:
        return 0
    
    # Calculate each component
    score = 0
    
    # 1. Past Loans paid on time (35% weight)
    total_loans = loans.count()
    if total_loans > 0:
        total_emis = sum(loan.tenure for loan in loans)
        emis_paid_on_time = sum(loan.emis_paid_on_time for loan in loans)
        
        if total_emis > 0:
            on_time_ratio = emis_paid_on_time / total_emis
            score += 35 * on_time_ratio
    
    # 2. Number of loans taken in past (20% weight) - fewer loans is better
    if total_loans <= 2:
        score += 20
    elif total_loans <= 5:
        score += 15
    elif total_loans <= 10:
        score += 10
    else:
        score += 5
    
    # 3. Loan activity in current year (20% weight)
    current_year = date.today().year
    current_year_loans = loans.filter(start_date__year=current_year).count()
    
    if current_year_loans == 0:
        score += 20
    elif current_year_loans <= 2:
        score += 15
    elif current_year_loans <= 4:
        score += 10
    else:
        score += 5
    
    # 4. Loan approved volume vs limit (15% weight)
    total_approved_volume = sum(loan.loan_amount for loan in loans)
    volume_ratio = float(total_approved_volume) / float(customer.approved_limit)
    
    if volume_ratio <= 0.5:
        score += 15
    elif volume_ratio <= 1.0:
        score += 10
    else:
        score += 5
    
    # 5. Current EMI burden (10% weight)
    current_emis_sum = sum(loan.monthly_repayment for loan in current_active_loans)
    
    # Check for division by zero
    if customer.monthly_salary > 0:
        emi_burden_ratio = float(current_emis_sum) / float(customer.monthly_salary)
        
        if emi_burden_ratio <= 0.3:
            score += 10
        elif emi_burden_ratio <= 0.5:
            score += 7
        else:
            score += 3
    else:
        # If monthly salary is 0 or negative, give minimum score
        score += 0
    
    return min(100, max(0, round(score)))

def get_corrected_interest_rate(credit_score, requested_rate):
    """Get corrected interest rate based on credit score"""
    if credit_score > 50:
        return max(requested_rate, Decimal('6.0'))  # Minimum 6% for good credit
    elif credit_score > 30:
        return max(requested_rate, Decimal('12.0'))  # Minimum 12%
    elif credit_score > 10:
        return max(requested_rate, Decimal('16.0'))  # Minimum 16%
    else:
        return None  # Loan not approved

def check_loan_eligibility(customer, loan_amount, interest_rate, tenure):
    """Check if customer is eligible for loan"""
    from loans.models import Loan
    
    # Calculate credit score
    credit_score = calculate_credit_score(customer)
    
    # Check if sum of current EMIs > 50% of monthly salary
    current_active_loans = Loan.objects.filter(
        customer=customer,
        end_date__gte=date.today()
    )
    current_emis_sum = sum(loan.monthly_repayment for loan in current_active_loans)
    
    # Calculate new EMI
    corrected_rate = get_corrected_interest_rate(credit_score, Decimal(interest_rate))
    if corrected_rate is None:
        return {
            'approval': False,
            'credit_score': credit_score,
            'corrected_interest_rate': None,
            'monthly_installment': None,
            'message': 'Credit score too low for loan approval'
        }
    
    monthly_installment = calculate_monthly_installment(loan_amount, corrected_rate, tenure)
    total_emi_burden = current_emis_sum + monthly_installment
    
    # Check for division by zero
    if customer.monthly_salary <= 0:
        return {
            'approval': False,
            'credit_score': credit_score,
            'corrected_interest_rate': corrected_rate,
            'monthly_installment': monthly_installment,
            'message': 'Invalid monthly salary'
        }
    
    emi_burden_ratio = float(total_emi_burden) / float(customer.monthly_salary)
    
    if emi_burden_ratio > 0.5:
        return {
            'approval': False,
            'credit_score': credit_score,
            'corrected_interest_rate': corrected_rate,
            'monthly_installment': monthly_installment,
            'message': 'Total EMI burden exceeds 50% of monthly salary'
        }
    
    # Check approval based on credit score
    approval = credit_score > 10
    
    return {
        'approval': approval,
        'credit_score': credit_score,
        'corrected_interest_rate': corrected_rate,
        'monthly_installment': monthly_installment,
        'message': 'Loan approved' if approval else 'Credit score too low'
    }