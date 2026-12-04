
import { useEffect, useState } from "react";
import {
  getMonthlyTrends,
  getCategoryBreakdown,
  type MonthlyTrend,
  type CategoryBreakdown,
} from "../services/api";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import "./Analytics.css";

const COLORS = [
  "#9B7BFF",
  "#6D5CE8",
  "#C084FC",
  "#5B8DEF",
  "#43C6AC",
  "#E9A05B",
  "#E879A5",
  "#7C9CBF",
  "#A3A3A3",
];

const formatCurrency = (value: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);

export default function Analytics() {
  const [monthlyData, setMonthlyData] = useState<MonthlyTrend[]>([]);
  const [categoryData, setCategoryData] = useState<CategoryBreakdown[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadAnalytics() {
      try {
        setLoading(true);
        setError("");

        const [monthly, categories] = await Promise.all([
          getMonthlyTrends(),
          getCategoryBreakdown(),
        ]);

        if (!cancelled) {
          setMonthlyData(monthly);
          setCategoryData(categories);
        }
      } catch {
        if (!cancelled) {
          setError("Unable to load analytics. Please try again.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    loadAnalytics();

    return () => {
      cancelled = true;
    };
  }, []);

  const totalIncome = monthlyData.reduce(
    (sum, item) => sum + Number(item.income),
    0
  );

  const totalExpenses = monthlyData.reduce(
    (sum, item) => sum + Number(item.expenses),
    0
  );

  const netSavings = totalIncome - totalExpenses;

  if (loading) {
    return <div className="analytics-message">Loading your analytics...</div>;
  }

  if (error) {
    return <div className="analytics-message analytics-error">{error}</div>;
  }

  return (
    <div className="analytics-page">
      <section className="analytics-welcome">
        <div>
          <p className="eyebrow">FINANCIAL INTELLIGENCE</p>
          <h1>Financial Analytics</h1>
          <p>Understand your spending patterns and financial performance.</p>
        </div>
      </section>

      <section className="analytics-stats">
        <div className="analytics-stat-card">
          <span>Total Income</span>
          <h2 className="income-value">{formatCurrency(totalIncome)}</h2>
          <p>Based on monthly trend data</p>
        </div>

        <div className="analytics-stat-card">
          <span>Total Expenses</span>
          <h2 className="expense-value">{formatCurrency(totalExpenses)}</h2>
          <p>Based on monthly trend data</p>
        </div>

        <div className="analytics-stat-card">
          <span>Net Savings</span>
          <h2 className={netSavings >= 0 ? "income-value" : "expense-value"}>
            {formatCurrency(netSavings)}
          </h2>
          <p>Income minus expenses</p>
        </div>
      </section>

      <section className="analytics-panel">
        <div className="analytics-panel-heading">
          <div>
            <h2>Income vs Expenses</h2>
            <p>Monthly financial comparison</p>
          </div>
        </div>

        <div className="analytics-chart">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={monthlyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#292936" />
              <XAxis dataKey="month" stroke="#9292A5" />
              <YAxis
                stroke="#9292A5"
                tickFormatter={(value) => `₹${value / 1000}k`}
              />
              <Tooltip
                formatter={(value) => formatCurrency(Number(value))}
                contentStyle={{
                  background: "#191923",
                  border: "1px solid #353545",
                  borderRadius: "10px",
                  color: "#fff",
                }}
              />
              <Legend />
              <Bar
                dataKey="income"
                name="Income"
                fill="#43C6AC"
                radius={[5, 5, 0, 0]}
              />
              <Bar
                dataKey="expenses"
                name="Expenses"
                fill="#E879A5"
                radius={[5, 5, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="analytics-panel">
        <div className="analytics-panel-heading">
          <div>
            <h2>Spending by Category</h2>
            <p>Where your money is going</p>
          </div>
        </div>

        {categoryData.length === 0 ? (
          <p className="analytics-empty">No category data available.</p>
        ) : (
          <div className="analytics-category-layout">
            <div className="analytics-pie">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={categoryData}
                    dataKey="amount"
                    nameKey="category"
                    cx="50%"
                    cy="50%"
                    innerRadius={65}
                    outerRadius={105}
                    paddingAngle={3}
                  >
                    {categoryData.map((_, index) => (
                      <Cell
                        key={index}
                        fill={COLORS[index % COLORS.length]}
                      />
                    ))}
                  </Pie>
                  <Tooltip
                    formatter={(value) => formatCurrency(Number(value))}
                    contentStyle={{
                      background: "#191923",
                      border: "1px solid #353545",
                      borderRadius: "10px",
                      color: "#fff",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="analytics-category-list">
              {categoryData.map((category, index) => (
                <div className="analytics-category-row" key={category.category}>
                  <div className="analytics-category-name">
                    <span
                      className="category-dot"
                      style={{ background: COLORS[index % COLORS.length] }}
                    />
                    <span>{category.category}</span>
                  </div>
                  <div className="analytics-category-amount">
                    <strong>{formatCurrency(Number(category.amount))}</strong>
                    <span>{Number(category.percentage).toFixed(1)}%</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
