
import { useEffect, useMemo, useState } from "react";
import {
  Plus,
  Target,
  PiggyBank,
  TrendingUp,
  CalendarDays,
  Pencil,
  Trash2,
  X,
  History,
  ArrowUpRight,
} from "lucide-react";
import {
  getSavingsGoals,
  getSavingsGoalProgress,
  createSavingsGoal,
  updateSavingsGoal,
  deleteSavingsGoal,
  addSavingsContribution,
  getSavingsContributionHistory,
  type SavingsGoal,
  type SavingsGoalProgress,
  type SavingsContributionRecord,
} from "../services/api";
import "./SavingsGoals.css";

const currency = (value: number | string) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(Number(value));

const today = new Date().toISOString().slice(0, 10);

export default function SavingsGoals() {
  const [goals, setGoals] = useState<SavingsGoal[]>([]);
  const [progress, setProgress] = useState<SavingsGoalProgress[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<SavingsGoal | null>(null);
  const [saving, setSaving] = useState(false);

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [targetAmount, setTargetAmount] = useState("");
  const [targetDate, setTargetDate] = useState("");

  const [contributionGoal, setContributionGoal] = useState<SavingsGoal | null>(null);
  const [contributionAmount, setContributionAmount] = useState("");
  const [contributionNote, setContributionNote] = useState("");

  const [historyGoal, setHistoryGoal] = useState<SavingsGoal | null>(null);
  const [history, setHistory] = useState<SavingsContributionRecord[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  async function loadGoals() {
    setLoading(true);
    setError("");

    try {
      const goalList = await getSavingsGoals();
      const progressList = await Promise.all(
        goalList.map((goal) => getSavingsGoalProgress(goal.id))
      );

      setGoals(goalList);
      setProgress(progressList);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load savings goals.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void Promise.resolve().then(loadGoals);
    }, []);

  const totals = useMemo(() => ({
    target: progress.reduce((sum, goal) => sum + Number(goal.target_amount), 0),
    saved: progress.reduce((sum, goal) => sum + Number(goal.current_amount), 0),
    remaining: progress.reduce((sum, goal) => sum + Number(goal.remaining_amount), 0),
  }), [progress]);

  const activeGoals = progress.filter((goal) => goal.status === "active");
  const completedGoals = progress.filter((goal) => goal.status === "completed");

  function resetForm() {
    setName("");
    setDescription("");
    setTargetAmount("");
    setTargetDate("");
    setEditing(null);
    setShowForm(false);
  }

  function openEdit(goal: SavingsGoal) {
    setEditing(goal);
    setName(goal.name);
    setDescription(goal.description || "");
    setTargetAmount(String(goal.target_amount));
    setTargetDate(goal.target_date || "");
    setShowForm(true);
  }

  async function handleGoalSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (targetDate && targetDate < today) {
      setError("Please choose a target date that is today or later.");
      return;
    }

    setSaving(true);
    setError("");

    try {
      const data = {
        name,
        description: description || null,
        target_amount: Number(targetAmount),
        target_date: targetDate || null,
      };

      if (editing) {
        await updateSavingsGoal(editing.id, data);
      } else {
        await createSavingsGoal(data);
      }

      resetForm();
      await loadGoals();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save goal.");
    } finally {
      setSaving(false);
    }
  }

  async function handleContribution(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!contributionGoal) return;

    setSaving(true);
    setError("");

    try {
      await addSavingsContribution(contributionGoal.id, {
        amount: Number(contributionAmount),
        note: contributionNote || null,
      });

      setContributionGoal(null);
      setContributionAmount("");
      setContributionNote("");
      await loadGoals();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to add contribution.");
    } finally {
      setSaving(false);
    }
  }

  async function openHistory(goal: SavingsGoal) {
    setHistoryGoal(goal);
    setHistoryLoading(true);
    setHistory([]);

    try {
      const records = await getSavingsContributionHistory(goal.id);
      setHistory(records);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load contribution history.");
    } finally {
      setHistoryLoading(false);
    }
  }

  async function handleDelete(goalId: number) {
    if (!window.confirm("Are you sure you want to delete this savings goal and its contribution history?")) {
      return;
    }

    try {
      await deleteSavingsGoal(goalId);
      await loadGoals();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to delete goal.");
    }
  }

  if (loading) {
    return <div className="savings-message">Loading your savings goals...</div>;
  }

  function renderGoalCard(item: SavingsGoalProgress) {
    const goal = goals.find((entry) => entry.id === item.goal_id);
    const percentage = Math.min(100, Math.max(0, item.progress_percentage));

    return (
      <article className="savings-goal-card" key={item.goal_id}>
        <div className="savings-goal-top">
          <div className="savings-goal-icon">
            <Target size={21} />
          </div>
          <div className="savings-goal-actions">
            {goal && item.status === "active" && (
              <>
                <button className="savings-icon-button" title="Edit goal" onClick={() => openEdit(goal)}>
                  <Pencil size={15} />
                </button>
                <button className="savings-icon-button delete" title="Delete goal" onClick={() => handleDelete(goal.id)}>
                  <Trash2 size={15} />
                </button>
              </>
            )}
            {goal && item.status !== "active" && (
              <button className="savings-icon-button delete" title="Delete goal" onClick={() => handleDelete(goal.id)}>
                <Trash2 size={15} />
              </button>
            )}
          </div>
        </div>

        <h3>{item.name}</h3>
        <p className="savings-goal-description">
          {goal?.description || "A personal savings milestone"}
        </p>

        <div className="savings-goal-amounts">
          <strong>{currency(item.current_amount)}</strong>
          <span>of {currency(item.target_amount)}</span>
        </div>

        <div className="savings-progress-track">
          <div
            className={`savings-progress-fill ${item.status}`}
            style={{ width: `${percentage}%` }}
          />
        </div>

        <div className="savings-progress-labels">
          <span>{item.progress_percentage.toFixed(1)}% completed</span>
          <strong>{currency(item.remaining_amount)} left</strong>
        </div>

        <div className="savings-goal-meta">
          <span>
            <CalendarDays size={14} />
            {item.target_date
              ? new Date(`${item.target_date}T00:00:00`).toLocaleDateString("en-IN", {
                  day: "numeric",
                  month: "short",
                  year: "numeric",
                })
              : "No deadline"}
          </span>
          {item.days_remaining !== null && (
            <span>
              {item.days_remaining < 0
                ? `${Math.abs(item.days_remaining)} days overdue`
                : `${item.days_remaining} days left`}
            </span>
          )}
        </div>

        <div className="savings-goal-footer">
          <span className={`savings-status ${item.status}`}>
            {item.status === "completed" ? "Completed" : item.status}
          </span>

          <div className="savings-goal-footer-actions">
            {goal && (
              <button className="history-button" onClick={() => openHistory(goal)}>
                <History size={14} /> History
              </button>
            )}
            {item.status === "active" && goal && (
              <button
                className="contribute-button"
                onClick={() => {
                  setContributionGoal(goal);
                  setContributionAmount("");
                  setContributionNote("");
                }}
              >
                <Plus size={15} /> Add money
              </button>
            )}
          </div>
        </div>
      </article>
    );
  }

  return (
    <div className="savings-page">
      <section className="savings-header">
        <div>
          <p className="eyebrow">BUILD YOUR FUTURE</p>
          <h1>Savings Goals</h1>
          <p>Turn your financial plans into achievable milestones.</p>
        </div>

        <button
          className="savings-primary-button"
          onClick={() => {
            setError("");
            setShowForm(true);
          }}
        >
          <Plus size={17} /> Create Goal
        </button>
      </section>

      {error && <div className="savings-error">{error}</div>}

      <section className="savings-summary-grid">
        <div className="savings-summary-card">
          <div className="savings-summary-icon purple"><Target size={20} /></div>
          <span>Total Target</span>
          <h2>{currency(totals.target)}</h2>
          <p>Across all savings goals</p>
        </div>

        <div className="savings-summary-card">
          <div className="savings-summary-icon teal"><PiggyBank size={20} /></div>
          <span>Total Saved</span>
          <h2>{currency(totals.saved)}</h2>
          <p>Money contributed so far</p>
        </div>

        <div className="savings-summary-card">
          <div className="savings-summary-icon pink"><TrendingUp size={20} /></div>
          <span>Still to Save</span>
          <h2>{currency(totals.remaining)}</h2>
          <p>Across all goals</p>
        </div>
      </section>

      {showForm && (
        <div className="savings-modal-backdrop">
          <section className="savings-modal">
            <div className="savings-modal-heading">
              <div>
                <p className="eyebrow">SAVINGS PLANNER</p>
                <h2>{editing ? "Edit Goal" : "Create a Savings Goal"}</h2>
              </div>
              <button className="savings-icon-button" onClick={resetForm} type="button">
                <X size={19} />
              </button>
            </div>

            <form onSubmit={handleGoalSubmit}>
              <label>
                Goal Name
                <input value={name} onChange={(e) => setName(e.target.value)} minLength={2} maxLength={150} required placeholder="e.g. New Laptop" />
              </label>

              <label>
                Description
                <textarea value={description} onChange={(e) => setDescription(e.target.value)} maxLength={500} placeholder="What are you saving for?" rows={3} />
              </label>

              <label>
                Target Amount (₹)
                <input type="number" min="0.01" step="0.01" value={targetAmount} onChange={(e) => setTargetAmount(e.target.value)} required placeholder="e.g. 75000" />
              </label>

              <label>
                Target Date (optional)
                <input type="date" min={today} value={targetDate} onChange={(e) => setTargetDate(e.target.value)} />
              </label>

              <div className="savings-form-actions">
                <button type="button" className="savings-cancel-button" onClick={resetForm}>Cancel</button>
                <button type="submit" className="savings-primary-button" disabled={saving}>
                  {saving ? "Saving..." : editing ? "Save Changes" : "Create Goal"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      {contributionGoal && (
        <div className="savings-modal-backdrop">
          <section className="savings-modal">
            <div className="savings-modal-heading">
              <div>
                <p className="eyebrow">GROW YOUR SAVINGS</p>
                <h2>Add Contribution</h2>
                <p className="savings-modal-subtitle">{contributionGoal.name}</p>
              </div>
              <button className="savings-icon-button" onClick={() => setContributionGoal(null)} type="button">
                <X size={19} />
              </button>
            </div>

            <form onSubmit={handleContribution}>
              <label>
                Contribution Amount (₹)
                <input type="number" min="0.01" step="0.01" max={Number(contributionGoal.target_amount) - Number(contributionGoal.current_amount)} value={contributionAmount} onChange={(e) => setContributionAmount(e.target.value)} required placeholder="Enter amount" />
              </label>

              <label>
                Note (optional)
                <textarea value={contributionNote} onChange={(e) => setContributionNote(e.target.value)} maxLength={255} rows={3} placeholder="e.g. Monthly savings" />
              </label>

              <div className="savings-form-actions">
                <button type="button" className="savings-cancel-button" onClick={() => setContributionGoal(null)}>Cancel</button>
                <button type="submit" className="savings-primary-button" disabled={saving}>
                  {saving ? "Adding..." : "Add Contribution"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      {historyGoal && (
        <div className="savings-modal-backdrop">
          <section className="savings-modal savings-history-modal">
            <div className="savings-modal-heading">
              <div>
                <p className="eyebrow">CONTRIBUTION RECORDS</p>
                <h2>{historyGoal.name}</h2>
              </div>
              <button className="savings-icon-button" onClick={() => setHistoryGoal(null)} type="button">
                <X size={19} />
              </button>
            </div>

            {historyLoading ? (
              <p className="savings-empty-text">Loading contribution history...</p>
            ) : history.length === 0 ? (
              <p className="savings-empty-text">No contributions recorded yet.</p>
            ) : (
              <div className="savings-history-list">
                {history.map((record) => (
                  <div className="savings-history-row" key={record.id}>
                    <div>
                      <strong>{currency(record.amount)}</strong>
                      <p>{record.note || "Savings contribution"}</p>
                      <span>{new Date(record.contributed_at).toLocaleString("en-IN")}</span>
                    </div>
                    <ArrowUpRight size={18} />
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      )}

      <section className="savings-goals-section">
        <div className="savings-section-heading">
          <div>
            <h2>Active Goals</h2>
            <p>Keep making progress towards what matters.</p>
          </div>
          <span>{activeGoals.length} active</span>
        </div>

        {activeGoals.length ? (
          <div className="savings-goals-grid">
            {activeGoals.map(renderGoalCard)}
          </div>
        ) : (
          <div className="savings-empty">
            <Target size={35} />
            <h3>No active goals yet</h3>
            <p>Create a savings goal and start building towards it.</p>
          </div>
        )}
      </section>

      {completedGoals.length > 0 && (
        <section className="savings-goals-section">
          <div className="savings-section-heading">
            <div>
              <h2>Completed Goals</h2>
              <p>Milestones you've successfully reached.</p>
            </div>
            <span>{completedGoals.length} completed</span>
          </div>
          <div className="savings-goals-grid">
            {completedGoals.map(renderGoalCard)}
          </div>
        </section>
      )}
    </div>
  );
}
