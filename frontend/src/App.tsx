
import { useEffect, useState } from "react";
import Login from "./pages/Login";
import {
  getFinancialSummary,
  logout,
  type FinancialSummary,
} from "./services/api";

import CashFlowChart from "./components/CashFlowChart";
import SpendingChart from "./components/SpendingChart";
import {
  getMonthlyTrends,
  getCategoryBreakdown,
  type MonthlyTrend,
  type CategoryBreakdown,
} from "./services/api";

import RecentTransactions from "./components/RecentTransactions";
import Transactions from "./pages/Transactions";
import Analytics from "./pages/Analytics";
import Budgets from "./pages/Budgets";
import SavingsGoals from "./pages/SavingsGoals";
import AICopilot from "./pages/AICopilot";
import {
  getRecentTransactions,
  getCategories,
  type Transaction,
  type Category,
} from "./services/api";

import {
  LayoutDashboard,
  ArrowLeftRight,
  ChartNoAxesCombined,
  Wallet,
  Target,
  Bot,
  Settings,
  Bell,
  Search,
  Plus,
  ArrowUpRight,
  ArrowDownRight,
  TrendingUp,
  CreditCard,
  PiggyBank,
  Menu,
} from "lucide-react";

import "./App.css";

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Transactions", icon: ArrowLeftRight },
  { label: "Analytics", icon: ChartNoAxesCombined },
  { label: "Budgets", icon: Wallet },
  { label: "Savings Goals", icon: Target },
];

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(
    () => Boolean(localStorage.getItem("access_token"))
  );
  const [activePage, setActivePage] = useState("Overview");

  const [summary, setSummary] = useState<FinancialSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [monthlyTrends, setMonthlyTrends] = useState<MonthlyTrend[]>([]);
  const [categoryBreakdown, setCategoryBreakdown] = useState<CategoryBreakdown[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  useEffect(() => {
    if (!isAuthenticated) return;

    let cancelled = false;

    async function fetchSummary() {
      setLoading(true);
      setError("");

      try {
        const data = await getFinancialSummary();
        const [
          trends,
          categoryData,
          transactionData,
          categoryList,
        ] = await Promise.all([
          getMonthlyTrends(),
          getCategoryBreakdown(),
          getRecentTransactions(),
          getCategories(),
        ]);

        if (!cancelled) {
          setMonthlyTrends(trends);
          setCategoryBreakdown(categoryData);
          setTransactions(transactionData.items);
          setCategories(categoryList);
        }

        if (!cancelled) {
          setSummary(data);
        }
      } catch (err) {
        if (!cancelled) {
          const message =
            err instanceof Error ? err.message : "Unable to load dashboard.";

          if (message.includes("Session expired")) {
            logout();
            setIsAuthenticated(false);
          } else {
            setError(message);
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    fetchSummary();

    return () => {
      cancelled = true;
    };
  }, [isAuthenticated]);

  if (!isAuthenticated) {
    return <Login onLoginSuccess={() => setIsAuthenticated(true)} />;
  }
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <TrendingUp size={22} />
          </div>
          <span>Fin<span className="brand-highlight">Sensei</span></span>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="nav-list">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.label}
                onClick={() => setActivePage(item.label)}
                className={`nav-item ${activePage === item.label ? "active" : ""}`}
              >
                <Icon size={19} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="workspace-label tools-label">ASSISTANT</div>

        <button
          className={`nav-item copilot-link ${activePage === "AI Copilot" ? "active" : ""}`}
          onClick={() => setActivePage("AI Copilot")}
        >
          <Bot size={19} />
          <span>AI Copilot</span>
          <span className="new-badge">AI</span>
        </button>

        <div className="sidebar-bottom">
          <button
            className={`nav-item ${activePage === "Settings" ? "active" : ""}`}
            onClick={() => setActivePage("Settings")}
          >
            <Settings size={19} />
            <span>Settings</span>
          </button>

          <div className="profile">
            <div className="avatar">D</div>
            <div className="profile-info">
              <strong>My Account</strong>
              <span>Personal Workspace</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button className="mobile-menu">
              <Menu size={21} />
            </button>
            <div>
              <span className="breadcrumb">Workspace /</span>
              <span className="breadcrumb-current">{activePage}</span>
            </div>
          </div>

          <div className="topbar-actions">
            <div className="search-box">
              <Search size={17} />
              <input placeholder="Search anything..." />
              <kbd>⌘ K</kbd>
            </div>

            <button className="icon-button">
              <Bell size={19} />
              <span className="notification-dot" />
            </button>

            <div className="top-avatar">D</div>
          </div>
        </header>

        {activePage === "Overview" ? (
          <div className="dashboard-content">
          <section className="welcome-section">
            <div>
              <p className="eyebrow">FINANCIAL OVERVIEW</p>
              <h1>Good to see you again <span>👋</span></h1>
              <p className="welcome-subtitle">
                Here's what's happening with your money.
              </p>
            </div>

            <button className="primary-button">
              <Plus size={18} />
              Add Transaction
            </button>
          </section>

          {error && (
            <div className="login-error">
              {error}
              <button onClick={() => window.location.reload()}>
                Retry
              </button>
            </div>
          )}

          <section className="stats-grid">
            <div className="stat-card">
              <div className="stat-top">
                <span>Net Savings</span>
                <div className="stat-icon purple">
                  <CreditCard size={19} />
                </div>
              </div>
              <h2>
                {loading ? "Loading..." : summary ? `₹${summary.net_savings.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : "—"}
              </h2>
              <span className="stat-caption">Income minus expenses</span>
            </div>

            <div className="stat-card">
              <div className="stat-top">
                <span>Total Income</span>
                <div className="stat-icon green">
                  <ArrowDownRight size={19} />
                </div>
              </div>
              <h2>
                {loading ? "Loading..." : summary ? `₹${summary.total_income.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : "—"}
              </h2>
              <span className="stat-caption">Income received</span>
            </div>

            <div className="stat-card">
              <div className="stat-top">
                <span>Total Expenses</span>
                <div className="stat-icon red">
                  <ArrowUpRight size={19} />
                </div>
              </div>
              <h2>
                {loading ? "Loading..." : summary ? `₹${summary.total_expenses.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : "—"}
              </h2>
              <span className="stat-caption">Money spent</span>
            </div>

            <div className="stat-card">
              <div className="stat-top">
                <span>Savings Rate</span>
                <div className="stat-icon blue">
                  <PiggyBank size={19} />
                </div>
              </div>
              <h2>
                {loading ? "Loading..." : summary ? `${summary.savings_rate.toFixed(2)}%` : "—"}
              </h2>
              <span className="stat-caption">Percentage of income saved</span>
            </div>
          </section>

          <section className="dashboard-grid">
            <div className="panel cashflow-panel">
              <div className="panel-heading">
                <div>
                  <h3>Cash Flow</h3>
                  <p>Monthly income vs expenses</p>
                </div>
                <span className="chart-period">2026</span>
              </div>

              <div className="chart-area">
                {monthlyTrends.length > 0 ? (
                  <CashFlowChart data={monthlyTrends} />
                ) : (
                  <p className="chart-message">Loading cash flow...</p>
                )}
              </div>
            </div>

            <div className="panel spending-panel">
              <div className="panel-heading">
                <div>
                  <h3>Spending Breakdown</h3>
                  <p>Expenses by category</p>
                </div>
              </div>

              {categoryBreakdown.length > 0 ? (
                <SpendingChart data={categoryBreakdown} />
              ) : (
                <p className="chart-message">Loading spending data...</p>
              )}
            </div>
          </section>

          <section className="panel transactions-panel">
            <div className="panel-heading">
              <div>
                <h3>Recent Transactions</h3>
                <p>Your latest financial activity</p>
              </div>

              <button className="text-button">
                View all <ArrowUpRight size={15} />
              </button>
            </div>

            <RecentTransactions
              transactions={transactions}
              categories={categories}
            />
          </section>
          </div>
          ) : activePage === "Transactions" ? (
            <div className="dashboard-content">
              <Transactions />
            </div>
          ) : activePage === "Analytics" ? (
            <div className="dashboard-content">
              <Analytics />
            </div>
          ) : activePage === "Budgets" ? (
            <div className="dashboard-content">
              <Budgets />
            </div>
          ) : activePage === "Savings Goals" ? (
            <div className="dashboard-content">
              <SavingsGoals />
            </div>
          ) : activePage === "AI Copilot" ? (
            <div className="dashboard-content">
              <AICopilot />
            </div>
          ) : (
          <div className="dashboard-content">
            <section className="welcome-section">
              <div>
                <p className="eyebrow">FINSENSEI WORKSPACE</p>
                <h1>{activePage}</h1>
                <p className="welcome-subtitle">
                  Your {activePage.toLowerCase()} workspace.
                </p>
              </div>
            </section>

            <section className="panel">
              <div className="empty-chart">
                <Wallet size={36} />
                <p>{activePage} page is coming next.</p>
                <span>
                  We're building this section using your existing backend APIs.
                </span>
              </div>
            </section>
          </div>
        )}
        </main>
    </div>
  );
}

export default App;
