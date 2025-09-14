# Credit Approval System

A comprehensive Django-based credit approval system that handles customer registration, loan eligibility checking, and loan management with automated credit scoring.

## 🚀 Features

- **Customer Management**: Register and manage customer information
- **Loan Eligibility**: Automated credit scoring and loan eligibility checking
- **Loan Management**: Create, view, and manage loans
- **Credit Scoring**: Advanced algorithm considering multiple factors
- **Data Ingestion**: Bulk data import from Excel files
- **Background Tasks**: Asynchronous processing with Celery
- **RESTful API**: Complete API endpoints for all operations

## 🏗️ Architecture

- **Backend**: Django 4.2.7 with Django REST Framework
- **Database**: PostgreSQL (production) / SQLite (development)
- **Task Queue**: Celery with Redis
- **API**: RESTful API with comprehensive validation
- **Deployment**: Docker support with docker-compose

## 📋 Prerequisites

- Python 3.9+
- PostgreSQL (for production)
- Redis (for Celery)
- Docker (optional)

## 🛠️ Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/Varun1901/credit.git
   cd credit
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DB_NAME=credit_system
   DB_USER=postgres
   DB_PASSWORD=postgres
   DB_HOST=localhost
   DB_PORT=5432
   REDIS_URL=redis://localhost:6379/0
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Start the development server**
   ```bash
   python manage.py runserver
   ```

7. **Start Celery worker** (in another terminal)
   ```bash
   celery -A credit_system worker --loglevel=info
   ```

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Run data ingestion**
   ```bash
   docker-compose exec web python manage.py ingest_data
   ```

## 📚 API Endpoints

### Customer Management
- `POST /api/register` - Register a new customer
- `GET /api/customers/{id}` - Get customer details

### Loan Management
- `POST /api/check-eligibility` - Check loan eligibility
- `POST /api/create-loan` - Create a new loan
- `GET /api/view-loan/{loan_id}` - View loan details
- `GET /api/view-loans/{customer_id}` - View customer's loans

## 🔧 API Usage Examples

### Register a Customer
```bash
curl -X POST http://127.0.0.1:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "age": 30,
    "monthly_income": 50000,
    "phone_number": "1234567890"
  }'
```

### Check Loan Eligibility
```bash
curl -X POST http://127.0.0.1:8000/api/check-eligibility \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12.0,
    "tenure": 24
  }'
```

### Create a Loan
```bash
curl -X POST http://127.0.0.1:8000/api/create-loan \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12.0,
    "tenure": 24
  }'
```

## 🧮 Credit Scoring Algorithm

The system uses a comprehensive credit scoring algorithm that considers:

1. **Past Loans Paid on Time** (35% weight)
2. **Number of Loans Taken** (20% weight)
3. **Loan Activity in Current Year** (20% weight)
4. **Loan Approved Volume vs Limit** (15% weight)
5. **Current EMI Burden** (10% weight)

### Credit Score Ranges
- **0-10**: Very Poor (Loan not approved)
- **11-30**: Poor (Minimum 16% interest rate)
- **31-50**: Fair (Minimum 12% interest rate)
- **51-100**: Good (Minimum 6% interest rate)

## 📊 Data Ingestion

The system supports bulk data import from Excel files:

1. **Customer Data**: `data/customer_data.xlsx`
2. **Loan Data**: `data/loan_data.xlsx`

### Run Data Ingestion
```bash
python manage.py ingest_data
```

## 🐳 Docker Configuration

The project includes complete Docker support:

- **Web Service**: Django application
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Worker**: Celery worker for background tasks

## 🧪 Testing

Run the test suite:
```bash
python manage.py test
```

## 📁 Project Structure

```
credit_approval_system/
├── credit_system/          # Django project settings
├── customers/              # Customer management app
├── loans/                  # Loan management app
├── utils/                  # Utility functions
├── data/                   # Sample data files
├── requirements.txt        # Python dependencies
├── docker-compose.yml      # Docker configuration
├── Dockerfile             # Docker image definition
└── README.md              # This file
```

## 🔒 Security Features

- Input validation and sanitization
- SQL injection protection
- CSRF protection
- Secure password handling
- Environment variable configuration

## 🚀 Deployment

### Production Checklist

1. Set `DEBUG=False` in environment variables
2. Use a secure `SECRET_KEY`
3. Configure proper database credentials
4. Set up Redis for Celery
5. Configure static file serving
6. Set up proper logging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- **Varun** - [GitHub](https://github.com/Varun1901)

## 📞 Support

For support and questions, please open an issue on GitHub.

## 🔄 Version History

- **v1.0.0** - Initial release with core functionality
  - Customer registration and management
  - Loan eligibility checking
  - Credit scoring algorithm
  - RESTful API endpoints
  - Data ingestion capabilities
  - Docker support
