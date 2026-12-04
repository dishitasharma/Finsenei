
const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface FinancialSummary {
  total_income: number;
  total_expenses: number;
  net_savings: number;
  savings_rate: number;
  transaction_count: number;
}

export async function login(
  username: string,
  password: string
): Promise<LoginResponse> {
  const formData = new URLSearchParams();

  formData.append("username", username);
  formData.append("password", password);

  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: formData,
  });

  if (!response.ok) {
    throw new Error(
      response.status === 401
        ? "Invalid username or password."
        : "Login failed. Please try again."
    );
  }

  const data: LoginResponse = await response.json();

  localStorage.setItem("access_token", data.access_token);

  return data;
}

export async function getFinancialSummary(): Promise<FinancialSummary> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(`${API_BASE_URL}/analytics/summary`, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    if (response.status === 401) {
      localStorage.removeItem("access_token");
      throw new Error("Session expired. Please log in again.");
    }

    throw new Error("Unable to fetch financial summary.");
  }

  return response.json();
}

export function logout(): void {
  localStorage.removeItem("access_token");
}


export interface MonthlyTrend {
  month: string;
  income: number;
  expenses: number;
  net_savings: number;
}

export interface CategoryBreakdown {
  category: string;
  amount: number;
  percentage: number;
}

export async function getMonthlyTrends(): Promise<MonthlyTrend[]> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(`${API_BASE_URL}/analytics/monthly-trends`, {
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error("Unable to fetch monthly trends.");
  }

  return response.json();
}

export async function getCategoryBreakdown(): Promise<CategoryBreakdown[]> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(`${API_BASE_URL}/analytics/categories`, {
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error("Unable to fetch category breakdown.");
  }

  return response.json();
}


export interface Transaction {
  id: number;
  user_id: number;
  category_id: number;
  amount: string;
  description: string;
  transaction_date: string;
  type: "income" | "expense";
  source: string;
  created_at: string;
}

export interface TransactionListResponse {
  items: Transaction[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface Category {
  id: number;
  name: string;
  type: "income" | "expense";
}

export async function getRecentTransactions(): Promise<TransactionListResponse> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const params = new URLSearchParams({
    page: "1",
    page_size: "5",
    sort_order: "desc",
  });

  const response = await fetch(
    `${API_BASE_URL}/transactions/?${params.toString()}`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
      },
    }
  );

  if (!response.ok) {
    throw new Error("Unable to fetch recent transactions.");
  }

  return response.json();
}

export async function getCategories(): Promise<Category[]> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(`${API_BASE_URL}/categories/`, {
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error("Unable to fetch categories.");
  }

  return response.json();
}


export interface TransactionFilters {
  page?: number;
  page_size?: number;
  search?: string;
  transaction_type?: "income" | "expense" | "";
  category_id?: number;
  start_date?: string;
  end_date?: string;
  sort_order?: "asc" | "desc";
}

export async function getTransactions(
  filters: TransactionFilters = {}
): Promise<TransactionListResponse> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const params = new URLSearchParams();

  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? 10));
  params.set("sort_order", filters.sort_order ?? "desc");

  if (filters.search) params.set("search", filters.search);
  if (filters.transaction_type) {
    params.set("transaction_type", filters.transaction_type);
  }
  if (filters.category_id) {
    params.set("category_id", String(filters.category_id));
  }
  if (filters.start_date) params.set("start_date", filters.start_date);
  if (filters.end_date) params.set("end_date", filters.end_date);

  const response = await fetch(
    `${API_BASE_URL}/transactions/?${params.toString()}`,
    {
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
      },
    }
  );

  if (!response.ok) {
    throw new Error("Unable to fetch transactions.");
  }

  return response.json();
}


// ---------------- BUDGETS ----------------

export interface Budget {
  id: number;
  category_id: number;
  amount: string;
  period_start: string;
  period_end: string;
  created_at: string;
  updated_at: string;
}

export interface BudgetProgress {
  budget_id: number;
  category_id: number;
  category_name: string;
  budget_amount: string;
  spent_amount: string;
  remaining_amount: string;
  usage_percentage: number;
  status: "healthy" | "warning" | "critical" | "exceeded";
  period_start: string;
  period_end: string;
}

export interface BudgetCreate {
  category_id: number;
  amount: number;
  period_start: string;
  period_end: string;
}

export interface BudgetUpdate {
  amount?: number;
  period_start?: string;
  period_end?: string;
}

async function budgetRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(`${API_BASE_URL}/budgets/${endpoint}`, {
    ...options,
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });

  if (!response.ok) {
    let message = "Budget request failed.";

    try {
      const data = await response.json();
      message = data.detail || message;
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}

export async function getBudgets(): Promise<Budget[]> {
  return budgetRequest<Budget[]>("");
}

export async function getBudgetProgress(
  budgetId: number
): Promise<BudgetProgress> {
  return budgetRequest<BudgetProgress>(`${budgetId}/progress`);
}

export async function createBudget(
  data: BudgetCreate
): Promise<Budget> {
  return budgetRequest<Budget>("", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function updateBudget(
  budgetId: number,
  data: BudgetUpdate
): Promise<Budget> {
  return budgetRequest<Budget>(`${budgetId}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteBudget(budgetId: number): Promise<void> {
  return budgetRequest<void>(`${budgetId}`, {
    method: "DELETE",
  });
}


// ---------------- SAVINGS GOALS ----------------

export interface SavingsGoal {
  id: number;
  name: string;
  description: string | null;
  target_amount: string;
  current_amount: string;
  target_date: string | null;
  status: "active" | "completed" | "cancelled";
  created_at: string;
  updated_at: string;
}

export interface SavingsGoalProgress {
  goal_id: number;
  name: string;
  target_amount: string;
  current_amount: string;
  remaining_amount: string;
  progress_percentage: number;
  target_date: string | null;
  days_remaining: number | null;
  status: "active" | "completed" | "cancelled";
}

export interface SavingsGoalCreate {
  name: string;
  description?: string | null;
  target_amount: number;
  target_date?: string | null;
}

export interface SavingsGoalUpdate {
  name?: string;
  description?: string | null;
  target_amount?: number;
  target_date?: string | null;
}

export interface SavingsContribution {
  amount: number;
  note?: string | null;
}

export interface SavingsContributionRecord {
  id: number;
  goal_id: number;
  amount: string;
  note: string | null;
  contributed_at: string;
}

export async function getSavingsGoals(): Promise<SavingsGoal[]> {
  return budgetRequestForGoals<SavingsGoal[]>("");
}

export async function getSavingsGoalProgress(
  goalId: number
): Promise<SavingsGoalProgress> {
  return budgetRequestForGoals<SavingsGoalProgress>(
    `${goalId}/progress`
  );
}

export async function createSavingsGoal(
  data: SavingsGoalCreate
): Promise<SavingsGoal> {
  return budgetRequestForGoals<SavingsGoal>("", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function updateSavingsGoal(
  goalId: number,
  data: SavingsGoalUpdate
): Promise<SavingsGoal> {
  return budgetRequestForGoals<SavingsGoal>(`${goalId}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export async function deleteSavingsGoal(goalId: number): Promise<void> {
  return budgetRequestForGoals<void>(`${goalId}`, {
    method: "DELETE",
  });
}

export async function addSavingsContribution(
  goalId: number,
  data: SavingsContribution
): Promise<SavingsGoal> {
  return budgetRequestForGoals<SavingsGoal>(`${goalId}/contribute`, {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getSavingsContributionHistory(
  goalId: number
): Promise<SavingsContributionRecord[]> {
  return budgetRequestForGoals<SavingsContributionRecord[]>(
    `${goalId}/contributions`
  );
}

async function budgetRequestForGoals<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(
    `${API_BASE_URL}/savings-goals/${endpoint}`,
    {
      ...options,
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: "application/json",
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...options.headers,
      },
    }
  );

  if (!response.ok) {
    let message = "Savings goal request failed.";

    try {
      const data = await response.json();
      message = data.detail || message;
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json();
}

// ---------------- AI COPILOT ----------------

export interface CopilotChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface CopilotResponse {
  answer: string;
  model: string;
  tools_used: string[];
}

export async function sendCopilotMessage(
  message: string,
  history: CopilotChatMessage[] = []
): Promise<CopilotResponse> {
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Please log in first.");
  }

  const response = await fetch(`${API_BASE_URL}/copilot/chat`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({
      message,
      history: history.slice(-10),
    }),
  });

  if (!response.ok) {
    let errorMessage = "Unable to get a response from AI Copilot.";

    try {
      const data = await response.json();
      errorMessage = data.detail || errorMessage;
    } catch {
      // Keep the default error message.
    }

    if (response.status === 503) {
      throw new Error(
        "AI service is currently unavailable. Please check that Ollama is running."
      );
    }

    if (response.status === 401) {
      localStorage.removeItem("access_token");
      throw new Error("Session expired. Please log in again.");
    }

    throw new Error(errorMessage);
  }

  return response.json();
}
