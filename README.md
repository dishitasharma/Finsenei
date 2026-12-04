
# FinSensei — Personal Finance Intelligence Platform

FinSensei is a full-stack personal finance intelligence platform that helps users understand, track, and manage their finances through transaction analytics, machine learning, budgeting tools, savings goals, and an AI-powered financial copilot.

Rather than simply recording transactions, FinSensei transforms financial data into actionable insights.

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
- Record contributions.
- Track savings progress.
- View contribution history.

### 6. AI Financial Copilot
- Ask natural-language questions about financial activity.
- Retrieve insights using financial data tools.
- Explore spending patterns and financial summaries.
- Get AI-generated explanations using a locally running Ollama model.

### 7. Machine Learning
- Transaction classification.
- Anomaly detection.
- Expense forecasting.
- Spending segmentation and clustering.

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
└── README.md
```

## Getting Started

### Prerequisites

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

Create the PostgreSQL database:

```sql
CREATE DATABASE finsensei_db;
```

Apply database migrations:

```powershell
alembic upgrade head
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

Backend API: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

### 3. Ollama Setup

Install Ollama from [ollama.com](https://ollama.com).

Pull the configured model:

```bash
ollama pull qwen2.5:3b
```

Ensure Ollama is running locally before using the AI Copilot.

### 4. Frontend Setup

Open a separate terminal:

```powershell
cd frontend

npm install
npm run dev
```

Frontend: `http://localhost:5173`

### 5. Build and Lint

```powershell
npm run lint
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

Explore available endpoints through FastAPI Swagger documentation at `/docs`.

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

## Author

**Dishita Sharma**

GitHub: [@dishitasharma](https://github.com/dishitasharma)

---

*FinSensei — Turning financial data into financial intelligence.*
