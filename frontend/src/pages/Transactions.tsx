
import { useEffect, useState } from "react";
import {
  Search,
  ArrowDownLeft,
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  ArrowUpDown,
  Receipt,
  RefreshCw,
} from "lucide-react";

import {
  getTransactions,
  getCategories,
  type Transaction,
  type Category,
  type TransactionFilters,
} from "../services/api";

import "./Transactions.css";

function Transactions() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);

  const [search, setSearch] = useState("");
  const [type, setType] = useState<"" | "income" | "expense">("");
  const [categoryId, setCategoryId] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadTransactions() {
      setLoading(true);
      setError("");

      const filters: TransactionFilters = {
        page,
        page_size: 10,
        search: search.trim() || undefined,
        transaction_type: type || undefined,
        category_id: categoryId ? Number(categoryId) : undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
        sort_order: sortOrder,
      };

      try {
        const result = await getTransactions(filters);

        if (!cancelled) {
          setTransactions(result.items);
          setTotal(result.total);
          setTotalPages(result.total_pages);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load transactions."
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadTransactions();

    return () => {
      cancelled = true;
    };
  }, [page, search, type, categoryId, startDate, endDate, sortOrder]);

  useEffect(() => {
    getCategories()
      .then(setCategories)
      .catch(() => setError("Unable to load categories."));
  }, []);

  function resetFilters() {
    setSearch("");
    setType("");
    setCategoryId("");
    setStartDate("");
    setEndDate("");
    setSortOrder("desc");
    setPage(1);
  }

  function formatDate(date: string) {
    return new Date(`${date}T00:00:00`).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  }

  function formatAmount(amount: string) {
    return Number(amount).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }

  return (
    <div className="transactions-page">
      <section className="transactions-title">
        <div>
          <p className="eyebrow">FINANCIAL MANAGEMENT</p>
          <h1>Transactions</h1>
          <p className="welcome-subtitle">
            View, search and manage all your financial activity.
          </p>
        </div>

        <div className="transaction-count">
          <Receipt size={17} />
          {total} transactions
        </div>
      </section>

      <section className="panel transaction-filters">
        <div className="transaction-search">
          <Search size={18} />
          <input
            type="text"
            placeholder="Search transactions..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
          />
        </div>

        <div className="filter-controls">
          <select
            value={type}
            onChange={(e) => {
              setType(e.target.value as "" | "income" | "expense");
              setPage(1);
            }}
          >
            <option value="">All Types</option>
            <option value="income">Income</option>
            <option value="expense">Expenses</option>
          </select>

          <select
            value={categoryId}
            onChange={(e) => {
              setCategoryId(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All Categories</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>

          <input
            type="date"
            aria-label="Start date"
            value={startDate}
            onChange={(e) => {
              setStartDate(e.target.value);
              setPage(1);
            }}
          />

          <input
            type="date"
            aria-label="End date"
            value={endDate}
            min={startDate || undefined}
            onChange={(e) => {
              setEndDate(e.target.value);
              setPage(1);
            }}
          />

          <button className="reset-button" onClick={resetFilters}>
            <RefreshCw size={14} />
            Reset
          </button>
        </div>
      </section>

      <section className="panel transaction-table-panel">
        <div className="panel-heading">
          <div>
            <h3>All Transactions</h3>
            <p>Your complete financial history</p>
          </div>

          <button
            className="sort-button"
            onClick={() => {
              setSortOrder((current) =>
                current === "desc" ? "asc" : "desc"
              );
              setPage(1);
            }}
          >
            <ArrowUpDown size={15} />
            {sortOrder === "desc" ? "Newest first" : "Oldest first"}
          </button>
        </div>

        {error && <div className="transaction-error">{error}</div>}

        <div className="transaction-table-wrapper">
          <table className="transaction-table">
            <thead>
              <tr>
                <th>TRANSACTION</th>
                <th>CATEGORY</th>
                <th>DATE</th>
                <th>TYPE</th>
                <th className="amount-heading">AMOUNT</th>
              </tr>
            </thead>

            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={5} className="table-message">
                    Loading transactions...
                  </td>
                </tr>
              ) : transactions.length === 0 ? (
                <tr>
                  <td colSpan={5} className="table-message">
                    No transactions found. Try changing your filters.
                  </td>
                </tr>
              ) : (
                transactions.map((transaction) => {
                  const category = categories.find(
                    (item) => item.id === transaction.category_id
                  );

                  const isIncome = transaction.type === "income";

                  const description = transaction.description.replace(
                    /^\[FINSENSEI_DEMO\]\s*/i,
                    ""
                  );

                  return (
                    <tr key={transaction.id}>
                      <td>
                        <div className="table-transaction-name">
                          <div
                            className={`table-transaction-icon ${
                              isIncome ? "income" : "expense"
                            }`}
                          >
                            {isIncome ? (
                              <ArrowDownLeft size={17} />
                            ) : (
                              <ArrowUpRight size={17} />
                            )}
                          </div>
                          <strong>{description}</strong>
                        </div>
                      </td>

                      <td>
                        <span className="table-category">
                          {category?.name ?? "Uncategorized"}
                        </span>
                      </td>

                      <td className="table-date">
                        {formatDate(transaction.transaction_date)}
                      </td>

                      <td>
                        <span
                          className={`transaction-type-badge ${
                            isIncome ? "income" : "expense"
                          }`}
                        >
                          {isIncome ? "Income" : "Expense"}
                        </span>
                      </td>

                      <td
                        className={`table-amount ${
                          isIncome ? "income" : "expense"
                        }`}
                      >
                        {isIncome ? "+" : "−"}₹
                        {formatAmount(transaction.amount)}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        <div className="transaction-pagination">
          <span>
            Page {page} of {Math.max(totalPages, 1)} · {total} transactions
          </span>

          <div className="pagination-buttons">
            <button
              disabled={page <= 1 || loading}
              onClick={() => setPage((current) => current - 1)}
              aria-label="Previous page"
            >
              <ChevronLeft size={17} />
            </button>

            <span>{page}</span>

            <button
              disabled={page >= totalPages || loading}
              onClick={() => setPage((current) => current + 1)}
              aria-label="Next page"
            >
              <ChevronRight size={17} />
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}

export default Transactions;