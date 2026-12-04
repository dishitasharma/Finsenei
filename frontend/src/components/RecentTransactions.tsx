
import {
  ShoppingBag,
  Utensils,
  Car,
  HeartPulse,
  Smartphone,
  Home,
  GraduationCap,
  Plane,
  Wallet,
  BriefcaseBusiness,
  Gift,
  CircleDollarSign,
  ArrowDownLeft,
  ArrowUpRight,
  Receipt,
} from "lucide-react";

import type { Category, Transaction } from "../services/api";

interface Props {
  transactions: Transaction[];
  categories: Category[];
}

const categoryIcons: Record<string, typeof ShoppingBag> = {
  "Shopping": ShoppingBag,
  "Food & Dining": Utensils,
  "Groceries": ShoppingBag,
  "Transport": Car,
  "Healthcare": HeartPulse,
  "Bills & Utilities": Smartphone,
  "Rent & Housing": Home,
  "Education": GraduationCap,
  "Travel": Plane,
  "Personal Care": Wallet,
  "Business": BriefcaseBusiness,
  "Freelance": BriefcaseBusiness,
  "Gifts": Gift,
  "Salary": CircleDollarSign,
};

function RecentTransactions({ transactions, categories }: Props) {
  const categoryMap = new Map(
    categories.map((category) => [category.id, category.name])
  );

  return (
    <div className="transactions-list">
      {transactions.map((transaction) => {
        const categoryName =
          categoryMap.get(transaction.category_id) ?? "Uncategorized";

        const Icon = categoryIcons[categoryName] ?? Receipt;
        const isIncome = transaction.type === "income";

        const description = transaction.description.replace(
          /^\[FINSENSEI_DEMO\]\s*/i,
          ""
        );

        const formattedDescription = description
          .toLowerCase()
          .replace(/\b\w/g, (char) => char.toUpperCase());

        const formattedDate = new Date(
          `${transaction.transaction_date}T00:00:00`
        ).toLocaleDateString("en-IN", {
          day: "2-digit",
          month: "short",
          year: "numeric",
        });

        return (
          <div className="transaction-row" key={transaction.id}>
            <div className={`transaction-icon ${isIncome ? "income" : "expense"}`}>
              <Icon size={18} />
            </div>

            <div className="transaction-details">
              <strong>{formattedDescription}</strong>
              <span>{categoryName} · {formattedDate}</span>
            </div>

            <div className={`transaction-amount ${isIncome ? "income" : "expense"}`}>
              {isIncome ? <ArrowDownLeft size={15} /> : <ArrowUpRight size={15} />}
              <strong>
                {isIncome ? "+" : "−"}₹
                {Number(transaction.amount).toLocaleString("en-IN", {
                  minimumFractionDigits: 2,
                  maximumFractionDigits: 2,
                })}
              </strong>
            </div>
          </div>
        );
      })}

      {transactions.length === 0 && (
        <div className="empty-transactions">
          No transactions found.
        </div>
      )}
    </div>
  );
}

export default RecentTransactions;
