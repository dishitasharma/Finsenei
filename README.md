# FinSensei — Personal Finance Intelligence Platform

<p align="center">
  <strong>Turn financial data into financial intelligence.</strong>
</p>

<p align="center">
  An AI-powered personal finance platform combining financial analytics, machine learning, intelligent budgeting, and a locally running AI financial copilot.
</p>

<p align="center">
  <img src="docs/screenshots/dashboard.webp" alt="FinSensei Dashboard" width="100%">
</p>

---

## Overview

FinSensei is a full-stack personal finance intelligence platform designed to help users understand, track, and manage their finances.

Instead of simply recording transactions, FinSensei transforms financial data into actionable insights through transaction analytics, machine learning models, budgeting tools, savings goals, and an AI-powered financial copilot.

The platform brings together traditional financial management and intelligent data-driven analysis in one application.

## Features

### 1. Financial Dashboard
- Overview of total income, expenses, net savings, and savings rate.
- Monthly cash-flow visualization.
- Spending breakdown by category.
- Recent transaction overview.

### 2. Transaction Management
- View and search financial transactions.
- Filter by transaction type, category, and date range.
- Sort and paginate transaction records.
- Import transactions from CSV bank statements.

### 3. Financial Analytics
- Monthly income and expense trends.
- Category-wise spending analysis.
- Spending distribution visualizations.
- Financial performance summaries.

### 4. Budget Management
- Create, update, and delete budgets.
- Monitor spending against budget limits.
- Track budget utilization and spending status.

### 5. Savings Goals
- Create and manage savings goals.
- Record contributions toward financial targets.
- Track savings progress.
- View contribution history.

### 6. AI Financial Copilot
- Ask natural-language questions about financial activity.
- Retrieve insights using financial data tools.
- Explore spending patterns and financial summaries.
- Get AI-generated explanations using a locally running Ollama model.

### 7. Machine Learning
- Transaction classification.
- Anomaly detection to identify unusual spending.
- Expense forecasting.
- Spending segmentation and clustering.

## Application Screenshots

### Dashboard
A consolidated view of income, expenses, net savings, savings rate, and spending patterns.

![FinSensei Dashboard](docs/screenshots/dashboard.webp)

### Transaction Management
Search, filter, sort, and manage financial transactions with category, type, and date filters.

![FinSensei Transactions](docs/screenshots/transactions.webp)

### Financial Analytics
Visualize income and expenses, explore monthly trends, and understand category-wise spending.

![FinSensei Analytics](docs/screenshots/analytics.webp)

### Budget Management
Create category-based budgets, monitor spending progress, and track remaining balances.

![FinSensei Budgets](docs/screenshots/budgets.webp)

### Savings Goals
Set financial targets, record contributions, and monitor progress toward savings milestones.

![FinSensei Savings Goals](docs/screenshots/savings-goals.webp)

### AI Financial Copilot
Interact with an AI-powered assistant to explore spending patterns and get insights from financial data.

![FinSensei AI Copilot](docs/screenshots/ai-copilot.webp)

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI and Charts | Lucide React, Recharts |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM and Migrations | SQLAlchemy, Alembic |
| Authentication | JWT, Argon2 |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, Joblib |
| AI Integration | Ollama |

## Architecture

FinSensei follows a modular full-stack architecture:

- **Frontend:** React application responsible for the user interface, financial dashboards, visualizations, and API communication.
- **Backend:** FastAPI application providing REST APIs, authentication, financial operations, and business logic.
- **Database:** PostgreSQL for persistent storage of users, transactions, categories, budgets, and savings goals.
- **Machine Learning:** Independent Python modules for classification, anomaly detection, forecasting, and spending segmentation.
- **AI Integration:** Ollama-powered local language model integration for the AI Financial Copilot.

## Project Structure

```text
FinSensei/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   ├── scripts/
│   ├── requirements.txt
│   └── alembic.ini
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
│
├── ml/
│   ├── data/
│   ├── models/
│   ├── notebooks/
│   ├── src/
│   ├── tests/
│   └── requirements.txt
│
├── docs/
│   └── screenshots/
│
├── pytest.ini
└── README.md
```

## Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.14.3
- Node.js and npm
- PostgreSQL
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/dishitasharma/Finsenei.git
cd Finsenei
```

### 2. Backend Setup

Navigate to the backend directory:

```powershell
cd backend

python -m venv venv
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
pip install -r ..\ml\requirements.txt
```

Create a `.env` file inside the `backend` directory:

```env
APP_NAME=FinSensei

DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/finsensei_db

JWT_SECRET_KEY=REPLACE_WITH_A_SECURE_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_TIMEOUT_SECONDS=120
```

Replace the database credentials and JWT secret with your own values.

### 3. Database Setup

Create the PostgreSQL database:

```sql
CREATE DATABASE finsensei_db;
```

Apply the database migrations from the backend directory:

```powershell
alembic upgrade head
```

### 4. Start the Backend

From the backend directory:

```powershell
python -m uvicorn app.main:app --reload
```

Backend API:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 5. Ollama Setup

Install Ollama from [ollama.com](https://ollama.com).

Pull the configured model:

```bash
ollama pull qwen2.5:3b
```

Ensure Ollama is running locally before using the AI Copilot.

### 6. Frontend Setup

Open a separate terminal and navigate to the frontend directory:

```powershell
cd frontend

npm install
npm run dev
```

Frontend:

`http://localhost:5173`

### 7. Build and Lint

From the frontend directory:

```powershell
npm run lint
npm run build
```

## Testing

FinSensei includes machine learning tests and frontend code-quality checks.

Install the backend development dependencies:

```powershell
cd backend

pip install -r requirements-dev.txt
```

Run the machine learning tests from the project root:

```powershell
cd ..

.\backend\venv\Scripts\python.exe -m pytest -v
```

Run frontend linting:

```powershell
cd frontend
npm run lint
```

Build the frontend:

```powershell
npm run build
```

## API Modules

The backend provides REST API modules for:

- Authentication
- Transactions
- Categories
- CSV imports
- Analytics
- Budgets
- Savings goals
- Machine learning
- AI Copilot

Explore available endpoints through the FastAPI Swagger documentation at `/docs`.

## Security

- Password hashing using Argon2.
- JWT-based authentication.
- Environment-based configuration for secrets and database credentials.
- User-scoped financial data access.

Never commit your `.env` file or expose database credentials and JWT secrets.

## Future Improvements

- Enhanced AI response performance and date-aware financial queries.
- More advanced personalized financial recommendations.
- Additional financial forecasting and analytical capabilities.
- Expanded testing and deployment support.


- GitHub: [@dishitasharma](https://github.com/dishitasharma)
- Project Repository: [FinSensei](https://github.com/dishitasharma/Finsenei)

---

<p align="center">
  <strong>FinSensei — Turning financial data into financial intelligence.</strong>
</p>