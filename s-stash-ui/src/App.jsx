import { useEffect, useState } from "react";
import { getTips, getWeekInsights, listCategories, addTransaction, createCategory, updateCategory } from "./lib/api";
import TipsList from "./components/TipsList";
import TransactionForm from "./components/TransactionForm";
import NewBudgetForm from "./components/NewBudgetForm";
import CategoryRow from "./components/CategoryRow";

export default function App() {
  const [loading, setLoading] = useState(true);
  const [tips, setTips] = useState([]);
  const [insights, setInsights] = useState(null);
  const [categories, setCategories] = useState([]);
  const [error, setError] = useState("");

  async function refresh() {
    setError("");
    try {
      const [t, i, c] = await Promise.all([getTips(), getWeekInsights(), listCategories()]);
      setTips(t); setInsights(i); setCategories(c);
    } catch (e) { setError(e.message); } 
    finally { setLoading(false); }
  }
  useEffect(() => { refresh(); }, []);

  async function handleAddTx(payload) { await addTransaction(payload); await refresh(); }
  async function handleCreateCategory(payload) { await createCategory(payload); await refresh(); }
  async function handleUpdateCategory(id, payload) { await updateCategory(id, payload); await refresh(); }

  return (
    <div className="min-h-screen bg-pink-100">
      <header className="sticky top-0 bg-white/90 backdrop-blur border-b border-pink-200">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
          <h1 className="text-2xl font-bold text-pink-700">S-Stash</h1>
          <span className="text-sm text-gray-600">Student money coach</span>
        </div>
      </header>

      <main className="max-w-5xl mx-auto p-4 grid md:grid-cols-3 gap-4">
        <section className="md:col-span-2 space-y-4">
          {/* ... your existing insights + tips blocks unchanged ... */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-2">This week</h2>
            {loading ? <p>Loading…</p> : error ? <p className="text-red-600">{error}</p> : insights && (
              <div className="text-sm text-gray-700 space-y-1">
                <p>Week: <b>{insights.week_start}</b> → <b>{insights.week_end}</b></p>
                <p>Total outflow: <b>R{insights.total_outflow.toFixed(2)}</b></p>
                <p>Avg spend/day: <b>R{insights.avg_spend_per_day.toFixed(2)}</b></p>
                <p>Overspend days: <b>{insights.overspend_days}</b></p>
                <div className="mt-2">
                  <p className="font-medium">Top categories:</p>
                  <ul className="list-disc list-inside">
                    {insights.top_categories.map((x, i) => (
                      <li key={i}>{x.category}: R{x.spent.toFixed(2)}</li>
                    ))}
                  </ul>
                </div>
                {insights.volatility_flags?.length ? (
                  <div className="mt-2">
                    <p className="font-medium text-pink-700">Volatility:</p>
                    <ul className="list-disc list-inside">
                      {insights.volatility_flags.map((s, i) => <li key={i}>{s}</li>)}
                    </ul>
                  </div>
                ) : null}
              </div>
            )}
          </div>

          <div>
            <h2 className="text-lg font-semibold mb-2">Tips</h2>
            <TipsList tips={tips} />
          </div>
        </section>

        <aside className="space-y-4">
          <div className="card">
            <h2 className="text-lg font-semibold mb-2">Categories</h2>
            <ul className="text-sm text-gray-700 space-y-2">
              {categories.map((c) => (
                <CategoryRow key={c.id} cat={c} onSave={handleUpdateCategory} />
              ))}
            </ul>
          </div>

          <NewBudgetForm onCreate={handleCreateCategory} />
          <TransactionForm categories={categories} onSubmit={handleAddTx} />
        </aside>
      </main>
    </div>
  );
}





