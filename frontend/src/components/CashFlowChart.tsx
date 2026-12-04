
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
} from "recharts";
import type { MonthlyTrend } from "../services/api";

interface Props {
  data: MonthlyTrend[];
}

const formatCurrency = (value: number) =>
  `₹${value.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;

function CashFlowChart({ data }: Props) {
  const chartData = data.map((item) => ({
    ...item,
    month: new Date(`${item.month}-01T00:00:00`).toLocaleDateString(
      "en-IN",
      { month: "short" }
    ),
  }));

  return (
    <ResponsiveContainer width="100%" height="100%">
      <AreaChart data={chartData} margin={{ top: 15, right: 10, left: 10, bottom: 0 }}>
        <defs>
          <linearGradient id="incomeGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#9b7af5" stopOpacity={0.3} />
            <stop offset="95%" stopColor="#9b7af5" stopOpacity={0} />
          </linearGradient>
          <linearGradient id="expenseGradient" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#48c99a" stopOpacity={0.2} />
            <stop offset="95%" stopColor="#48c99a" stopOpacity={0} />
          </linearGradient>
        </defs>

        <CartesianGrid stroke="#292735" strokeDasharray="3 3" vertical={false} />

        <XAxis
          dataKey="month"
          stroke="#777487"
          tick={{ fill: "#9290a2", fontSize: 11 }}
          axisLine={false}
          tickLine={false}
        />

        <YAxis
          stroke="#777487"
          tick={{ fill: "#9290a2", fontSize: 10 }}
          tickFormatter={(value) => `₹${Math.round(value / 1000)}k`}
          axisLine={false}
          tickLine={false}
          width={48}
        />

        <Tooltip
          contentStyle={{
            background: "#1b1928",
            border: "1px solid #39344c",
            borderRadius: 10,
            color: "#fff",
            fontSize: 12,
          }}
          formatter={(value) => formatCurrency(Number(value ?? 0))}
        />

        <Legend
          wrapperStyle={{ fontSize: 11, paddingTop: 10 }}
        />

        <Area
          type="monotone"
          dataKey="income"
          name="Income"
          stroke="#a78bfa"
          strokeWidth={2.5}
          fill="url(#incomeGradient)"
          activeDot={{ r: 5 }}
        />

        <Area
          type="monotone"
          dataKey="expenses"
          name="Expenses"
          stroke="#48c99a"
          strokeWidth={2.5}
          fill="url(#expenseGradient)"
          activeDot={{ r: 5 }}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export default CashFlowChart;
