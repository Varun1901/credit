from django.db import models
from customers.models import Customer

class Loan(models.Model):
    loan_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='loans')
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    tenure = models.IntegerField()  # in months
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    monthly_repayment = models.DecimalField(max_digits=12, decimal_places=2)
    emis_paid_on_time = models.IntegerField(default=0)
    start_date = models.DateField()
    end_date = models.DateField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Loan {self.loan_id} - {self.customer.name}"
    
    @property
    def repayments_left(self):
        """Calculate remaining EMIs"""
        from datetime import date
        today = date.today()
        
        # If loan has ended, no repayments left
        if today >= self.end_date:
            return 0
        
        # If loan hasn't started yet, return full tenure
        if today < self.start_date:
            return self.tenure
        
        # Calculate months passed since start date
        months_passed = (today.year - self.start_date.year) * 12 + (today.month - self.start_date.month)
        
        # If we're in the same month as start date, no months have passed yet
        if today.day < self.start_date.day:
            months_passed = max(0, months_passed - 1)
        
        # Ensure we don't go negative
        months_passed = max(0, months_passed)
        
        # Return remaining months, but not more than total tenure
        return max(0, min(self.tenure - months_passed, self.tenure))
    
    @property
    def is_active(self):
        """Check if loan is currently active"""
        from datetime import date
        return self.repayments_left > 0
    
    class Meta:
        db_table = 'loans'