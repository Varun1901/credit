from django.core.management.base import BaseCommand
from utils.data_ingestion import run_data_ingestion

class Command(BaseCommand):
    help = 'Ingest customer and loan data from Excel files'
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting data ingestion...'))
        
        try:
            result = run_data_ingestion()
            self.stdout.write(
                self.style.SUCCESS(
                    f'Data ingestion started. Customer task: {result["customer_task"]}, '
                    f'Loan task: {result["loan_task"]}'
                )
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error starting data ingestion: {str(e)}')
            )