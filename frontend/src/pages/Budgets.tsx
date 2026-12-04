
import { useEffect, useMemo, useState } from "react";
import {
  Plus,
  Wallet,
  TrendingUp,
  Pencil,
  Trash2,
  X,
} from "lucide-react";
import {
  getBudgets,
  getBudgetProgress,
  createBudget,
  updateBudget,
  deleteBudget,
  getCategories,
  type Budget,
  type BudgetProgress,
  type Category,
} from "../services/api";
import "./Budgets.css";

const currency = (value: number | string) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(Number(value));

const today = new Date().toISOString().slice(0, 10);
const firstDay = `${today.slice(0, 7)}-01`;
const lastDay = new Date(
  Number(today.slice(0, 4)),
  Number(today.slice(5, 7)),
  0
).toISOString().slice(0, 10);

export default function Budgets() {
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [progress, setProgress] = useState<BudgetProgress[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<Budget | null>(null);
  const [saving, setSaving] = useState(false);

  const [categoryId, setCategoryId] = useState("");
  const [amount, setAmount] = useState("");
  const [periodStart, setPeriodStart] = useState(firstDay);
  const [periodEnd, setPeriodEnd] = useState(lastDay);

  async function loadBudgets() {
    setLoading(true);
    setError("");

    try {
      const [budgetList, categoryList] = await Promise.all([
        getBudgets(),
        getCategories(),
      ]);

      const progressResults = await Promise.all(
        budgetList.map((budget) => getBudgetProgress(budget.id))
      );

      setBudgets(budgetList);
      setCategories(categoryList.filter((category) => category.type === "expense"));
      setProgress(progressResults);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load budgets."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void Promise.resolve().then(loadBudgets);
    }, []);

  const totals = useMemo(() => {
    return progress.reduce(
      (result, item) => ({
        budget: result.budget + Number(item.budget_amount),
        spent: result.spent + Number(item.spent_amount),
        remaining: result.remaining + Number(item.remaining_amount),
      }),
      { budget: 0, spent: 0, remaining: 0 }
    );
  }, [progress]);

  function resetForm() {
    setCategoryId("");
    setAmount("");
    setPeriodStart(firstDay);
    setPeriodEnd(lastDay);
    setEditing(null);
    setShowForm(false);
  }

  function openEdit(budget: Budget) {
    setEditing(budget);
    setCategoryId(String(budget.category_id));
    setAmount(String(budget.amount));
    setPeriodStart(budget.period_start);
    setPeriodEnd(budget.period_end);
    setShowForm(true);
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!categoryId || !amount || Number(amount) <= 0) {
      setError("Please enter a valid category and budget amount.");
      return;
    }

    if (periodEnd < periodStart) {
      setError("End date cannot be earlier than start date.");
      return;
    }

    setSaving(true);
    setError("");

    try {
      if (editing) {
        await updateBudget(editing.id, {
          amount: Number(amount),
          period_start: periodStart,
          period_end: periodEnd,
        });
      } else {
        await createBudget({
          category_id: Number(categoryId),
          amount: Number(amount),
          period_start: periodStart,
          period_end: periodEnd,
        });
      }

      resetForm();
      await loadBudgets();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to save budget."
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete(budgetId: number) {
    if (!window.confirm("Are you sure you want to delete this budget?")) {
      return;
    }

    try {
      await deleteBudget(budgetId);
      await loadBudgets();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to delete budget."
      );
    }
  }

  const statusLabel: Record<string, string> = {
    healthy: "On track",
    warning: "Approaching limit",
    critical: "Near limit",
    exceeded: "Over budget",
  };

  if (loading) {
    return <div className="budgets-message">Loading your budgets...</div>;
  }

  return (
    <div className="budgets-page">
      <section className="budgets-header">
        <div>
          <p className="eyebrow">FINANCIAL PLANNING</p>
          <h1>Budgets</h1>
          <p>Set spending limits and stay in control of your money.</p>
        </div>

        <button
          className="add-budget-button"
          onClick={() => {
            setError("");
            setEditing(null);
            setShowForm(true);
          }}
        >
          <Plus size={17} />
          Create Budget
        </button>
      </section>

      {error && <div className="budgets-error">{error}</div>}

      <section className="budget-summary-grid">
        <div className="budget-summary-card">
          <div className="budget-summary-icon purple">
            <Wallet size={20} />
          </div>
          <span>Total Budget</span>
          <h2>{currency(totals.budget)}</h2>
          <p>Across all categories</p>
        </div>

        <div className="budget-summary-card">
          <div className="budget-summary-icon pink">
            <TrendingUp size={20} />
          </div>
          <span>Total Spent</span>
          <h2>{currency(totals.spent)}</h2>
          <p>Recorded expenses</p>
        </div>

        <div className="budget-summary-card">
          <div className="budget-summary-icon teal">
            <Wallet size={20} />
          </div>
          <span>Remaining</span>
          <h2 className={totals.remaining < 0 ? "budget-negative" : ""}>
            {currency(totals.remaining)}
          </h2>
          <p>Budget minus spending</p>
        </div>
      </section>

      {showForm && (
        <div className="budget-modal-backdrop">
          <section className="budget-modal">
            <div className="budget-modal-header">
              <div>
                <p className="eyebrow">BUDGET MANAGEMENT</p>
                <h2>{editing ? "Edit Budget" : "Create a Budget"}</h2>
              </div>
              <button className="icon-button" onClick={resetForm} type="button">
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <label>
                Expense Category
                <select
                  value={categoryId}
                  onChange={(event) => setCategoryId(event.target.value)}
                  required
                  disabled={Boolean(editing)}
                >
                  <option value="">Select a category</option>
                  {categories.map((category) => (
                    <option key={category.id} value={category.id}>
                      {category.name}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Budget Amount (₹)
                <input
                  type="number"
                  min="0.01"
                  step="0.01"
                  placeholder="e.g. 10000"
                  value={amount}
                  onChange={(event) => setAmount(event.target.value)}
                  required
                />
              </label>

              <div className="budget-date-fields">
                <label>
                  Start Date
                  <input
                    type="date"
                    value={periodStart}
                    onChange={(event) => setPeriodStart(event.target.value)}
                    required
                  />
                </label>

                <label>
                  End Date
                  <input
                    type="date"
                    value={periodEnd}
                    onChange={(event) => setPeriodEnd(event.target.value)}
                    required
                  />
                </label>
              </div>

              <div className="budget-form-actions">
                <button
                  type="button"
                  className="cancel-budget-button"
                  onClick={resetForm}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="add-budget-button"
                  disabled={saving}
                >
                  {saving
                    ? "Saving..."
                    : editing
                      ? "Save Changes"
                      : "Create Budget"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      <section className="budgets-list-section">
        <div className="budgets-list-heading">
          <div>
            <h2>Category Budgets</h2>
            <p>Track spending against your limits</p>
          </div>
          <span>{budgets.length} budgets</span>
        </div>

        {progress.length === 0 ? (
          <div className="budgets-empty">
            <Wallet size={34} />
            <h3>No budgets created yet</h3>
            <p>Create your first category budget to start tracking expenses.</p>
            <button
              className="add-budget-button"
              onClick={() => setShowForm(true)}
            >
              <Plus size={17} />
              Create your first budget
            </button>
          </div>
        ) : (
          <div className="budget-cards">
            {progress.map((item) => {
              const budget = budgets.find((entry) => entry.id === item.budget_id);
              const percentage = Math.max(
                0,
                Math.min(item.usage_percentage, 100)
              );

              return (
                <article className="budget-card" key={item.budget_id}>
                  <div className="budget-card-top">
                    <div>
                      <h3>{item.category_name}</h3>
                      <p>
                        {item.period_start} — {item.period_end}
                      </p>
                    </div>

                    <div className="budget-card-actions">
                      {budget && (
                        <button
                          className="icon-button"
                          title="Edit budget"
                          onClick={() => openEdit(budget)}
                        >
                          <Pencil size={16} />
                        </button>
                      )}
                      <button
                        className="icon-button delete"
                        title="Delete budget"
                        onClick={() => handleDelete(item.budget_id)}
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>

                  <div className="budget-amount-row">
                    <strong>{currency(item.spent_amount)}</strong>
                    <span>of {currency(item.budget_amount)}</span>
                  </div>

                  <div className="budget-progress-track">
                    <div
                      className={`budget-progress-fill ${item.status}`}
                      style={{ width: `${percentage}%` }}
                    />
                  </div>

                  <div className="budget-progress-details">
                    <span>{item.usage_percentage.toFixed(1)}% used</span>
                    <span
                      className={`budget-status ${item.status}`}
                    >
                      {statusLabel[item.status] || item.status}
                    </span>
                  </div>

                  <div className="budget-remaining-row">
                    <span>
                      {Number(item.remaining_amount) >= 0
                        ? "Remaining"
                        : "Overspent"}
                    </span>
                    <strong className={
                      Number(item.remaining_amount) < 0 ? "budget-negative" : ""
                    }>
                      {currency(Math.abs(Number(item.remaining_amount)))}
                    </strong>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
