
import { useState } from "react";
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
} from "recharts";
import type { CategoryBreakdown } from "../services/api";

interface Props {
  data: CategoryBreakdown[];
}

const COLORS = [
  "#9b7af5",
  "#48c99a",
  "#65a9f8",
  "#f5b85c",
  "#ef7e9a",
  "#55c6d8",
  "#b28ae8",
  "#e68b58",
  "#858294",
];

function SpendingChart({ data }: Props) {
  const [activeCategory, setActiveCategory] = useState<string | null>(null);

  return (
    <div className="spending-chart-content">
      <div className="donut-container">
        <ResponsiveContainer width="100%" height={220}>
          <PieChart>
            <Pie
              data={data}
              dataKey="amount"
              nameKey="category"
              cx="50%"
              cy="50%"
              innerRadius={65}
              outerRadius={91}
              paddingAngle={3}
              stroke="none"
              onMouseEnter={(_, index) => setActiveCategory(data[index]?.category ?? null)}
              onMouseLeave={() => setActiveCategory(null)}
            >
              {data.map((entry, index) => (
                <Cell
                  key={entry.category}
                  fill={COLORS[index % COLORS.length]}
                  opacity={
                    activeCategory && activeCategory !== entry.category
                      ? 0.35
                      : 1
                  }
                />
              ))}
            </Pie>

            <Tooltip
              formatter={(value) =>
                `₹${Number(value ?? 0).toLocaleString("en-IN", {
                  maximumFractionDigits: 2,
                })}`
              }
              contentStyle={{
                background: "#1b1928",
                border: "1px solid #39344c",
                borderRadius: 10,
                color: "#fff",
                fontSize: 12,
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>

      <div className="category-legend">
        {data.map((item, index) => (
          <div className="category-row" key={item.category}>
            <div className="category-name">
              <span
                className="category-dot"
                style={{ background: COLORS[index % COLORS.length] }}
              />
              <span>{item.category}</span>
            </div>

            <div className="category-value">
              <strong>
                ₹{item.amount.toLocaleString("en-IN", {
                  maximumFractionDigits: 0,
                })}
              </strong>
              <span>{item.percentage.toFixed(2)}%</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default SpendingChart;
