import pandas as pd
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation
from celery import shared_task
from customers.models import Customer
from loans.models import Loan

def get_data_file_path(filename):
    """Get the correct path for data files, works both locally and in Docker"""
    # Try local path first
    local_path = os.path.join('data', filename)
    if os.path.exists(local_path):
        return local_path
    
    # Try Docker path
    docker_path = os.path.join('/app', 'data', filename)
    if os.path.exists(docker_path):
        return docker_path
    
    # If neither exists, return local path for error handling
    return local_path

@shared_task
def ingest_customer_data():
    """Background task to ingest customer data from Excel file"""
    try:
        file_path = get_data_file_path('customer_data.xlsx')
        
        if not os.path.exists(file_path):
            return f"Error: Data file not found at {file_path}"
        
        df = pd.read_excel(file_path)
        
        if df.empty:
            return "Error: Excel file is empty"
        
        customers_created = 0
        customers_updated = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Validate required fields
                if pd.isna(row.get('Customer ID')) or pd.isna(row.get('First Name')) or pd.isna(row.get('Last Name')):
                    errors.append(f"Row {index + 2}: Missing required fields")
                    continue
                
                # Convert and validate numeric fields
                try:
                    customer_id = int(row['Customer ID'])
                    monthly_salary = Decimal(str(row.get('Monthly Salary', 0)))
                    approved_limit = Decimal(str(row.get('Approved Limit', 0)))
                    current_debt = Decimal(str(row.get('Current Debt', 0)))
                except (ValueError, InvalidOperation) as e:
                    errors.append(f"Row {index + 2}: Invalid numeric data - {str(e)}")
                    continue
                
                # Validate positive values
                if monthly_salary < 0 or approved_limit < 0 or current_debt < 0:
                    errors.append(f"Row {index + 2}: Negative values not allowed")
                    continue
                
                customer, created = Customer.objects.get_or_create(
                    customer_id=customer_id,
                    defaults={
                        'first_name': str(row.get('First Name', '')).strip(),
                        'last_name': str(row.get('Last Name', '')).strip(),
                        'phone_number': str(row.get('Phone Number', '')).strip(),
                        'monthly_salary': monthly_salary,
                        'approved_limit': approved_limit,
                        'current_debt': current_debt,
                    }
                )
                
                if created:
                    customers_created += 1
                else:
                    customers_updated += 1
                    
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
                continue
        
        result = f"Successfully ingested {customers_created} customers, updated {customers_updated} customers"
        if errors:
            result += f". Errors: {len(errors)} rows failed"
        
        return result
    
    except Exception as e:
        return f"Error ingesting customer data: {str(e)}"

@shared_task
def ingest_loan_data():
    """Background task to ingest loan data from Excel file"""
    try:
        file_path = get_data_file_path('loan_data.xlsx')
        
        if not os.path.exists(file_path):
            return f"Error: Data file not found at {file_path}"
        
        df = pd.read_excel(file_path)
        
        if df.empty:
            return "Error: Excel file is empty"
        
        loans_created = 0
        loans_updated = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Validate required fields
                if pd.isna(row.get('Customer ID')) or pd.isna(row.get('Loan ID')):
                    errors.append(f"Row {index + 2}: Missing required fields")
                    continue
                
                # Convert and validate numeric fields
                try:
                    customer_id = int(row.get('Customer ID', 0))
                    loan_id = int(row.get('Loan ID', 0))
                    loan_amount = Decimal(str(row.get('Loan Amount', 0)))
                    tenure = int(row.get('Tenure', 0))
                    interest_rate = Decimal(str(row.get('Interest Rate', 0)))
                    monthly_repayment = Decimal(str(row.get('Monthly payment', 0)))
                    emis_paid_on_time = int(row.get('EMIs paid on Time', 0))
                except (ValueError, InvalidOperation) as e:
                    errors.append(f"Row {index + 2}: Invalid numeric data - {str(e)}")
                    continue
                
                # Validate positive values
                if loan_amount < 0 or tenure < 0 or interest_rate < 0 or monthly_repayment < 0 or emis_paid_on_time < 0:
                    errors.append(f"Row {index + 2}: Negative values not allowed")
                    continue
                
                # Validate tenure
                if tenure > 60:  # Maximum 5 years
                    errors.append(f"Row {index + 2}: Tenure cannot exceed 60 months")
                    continue
                
                try:
                    customer = Customer.objects.get(customer_id=customer_id)
                except Customer.DoesNotExist:
                    errors.append(f"Row {index + 2}: Customer with ID {customer_id} not found")
                    continue
                
                # Parse dates with validation
                try:
                    start_date = pd.to_datetime(row.get('Date of Approval', '')).date()
                    end_date = pd.to_datetime(row.get('End Date', '')).date()
                    
                    if start_date > end_date:
                        errors.append(f"Row {index + 2}: Start date cannot be after end date")
                        continue
                        
                except (ValueError, TypeError) as e:
                    errors.append(f"Row {index + 2}: Invalid date format - {str(e)}")
                    continue
                
                loan, created = Loan.objects.get_or_create(
                    loan_id=loan_id,
                    defaults={
                        'customer': customer,
                        'loan_amount': loan_amount,
                        'tenure': tenure,
                        'interest_rate': interest_rate,
                        'monthly_repayment': monthly_repayment,
                        'emis_paid_on_time': emis_paid_on_time,
                        'start_date': start_date,
                        'end_date': end_date,
                    }
                )
                
                if created:
                    loans_created += 1
                else:
                    loans_updated += 1
                    
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
                continue
        
        result = f"Successfully ingested {loans_created} loans, updated {loans_updated} loans"
        if errors:
            result += f". Errors: {len(errors)} rows failed"
        
        return result
    
    except Exception as e:
        return f"Error ingesting loan data: {str(e)}"

def run_data_ingestion():
    """Run both ingestion tasks"""
    customer_result = ingest_customer_data.delay()
    loan_result = ingest_loan_data.delay()
    
    return {
        'customer_task': customer_result.id,
        'loan_task': loan_result.id
    }