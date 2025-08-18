import { useEffect, useState } from "react";
import { getUserId, clearUserId } from "./lib/session";
import { getTips, getWeekInsights, listCategories, addTransaction, createCategory, updateCategory, getCategoriesWithSpend } from "./lib/api";
import TipsList from "./components/TipsList";
import TransactionForm from "./components/TransactionForm";
import RegistrationForm from "./components/RegistrationForm";


export default function App() {
  const [userId, setUserId] = useState(getUserId());
  const [loading, setLoading] = useState(true);
  const [tips, setTips] = useState([]);
  const [insights, setInsights] = useState(null);
  const [categories, setCategories] = useState([]);
  const [categoriesWithSpend, setCategoriesWithSpend] = useState([]);
  const [error, setError] = useState("");

  async function refresh() {
    if (!userId) return;
    setError("");
    setLoading(true);
    try {
      const [t, i, c] = await Promise.all([getTips(), getWeekInsights(), listCategories()]);
      setTips(t); setInsights(i); setCategories(c);
      try {
        setCategoriesWithSpend(cs);
      } catch {}
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { refresh(); }, [userId]);

  async function handleAddTx(payload) { await addTransaction(payload); await refresh(); }
  async function handleCreateCategory(payload) { await createCategory(payload); await refresh(); }
  async function handleUpdateCategory(id, payload) { await updateCategory(id, payload); await refresh(); }

  // If no user, show registration first
  if (!userId) {
    return (
      <div className="min-h-screen bg-pink-100 flex items-center">
        <div className="max-w-5xl mx-auto p-4 w-full">
          <header className="mb-6 text-center">
            <h1 className="text-3xl font-bold text-pink-700">S-Stash</h1>
            <p className="text-gray-600">Student money coach</p>
          </header>
          <RegistrationForm onRegistered={(u) => setUserId(u.id)} />
        </div>
      </div>
    );
  }

  
  return (
    <div className="min-h-screen bg-pink-100">
      <header className="sticky top-0 bg-white/90 backdrop-blur border-b border-pink-200">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
          <h1 className="text-2xl font-bold text-pink-700">S-Stash</h1>
          <button className="text-sm text-gray-600" onClick={() => { clearUserId(); setUserId(null); }}>
            Sign out
          </button>
        </div>
      </header>

      <main className="max-w-5xl mx-auto p-4 grid md:grid-cols-3 gap-4">
        <section className="md:col-span-2 space-y-4">
          <div className="card">
            <h2 className="text-lg font-semibold mb-2">This week</h2>
            {loading ? (
              <p>Loading…</p>
            ) : error ? (
              <p className="text-red-600">{error}</p>
            ) : insights ? (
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
                {!!insights.volatility_flags?.length && (
                  <div className="mt-2">
                    <p className="font-medium text-pink-700">Volatility:</p>
                    <ul className="list-disc list-inside">
                      {insights.volatility_flags.map((s, i) => <li key={i}>{s}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            ) : null}
          </div>

          <div>
            <h2 className="text-lg font-semibold mb-2">Tips</h2>
            <TipsList tips={tips} />
          </div>
        </section>

        <aside className="space-y-4">
          {categoriesWithSpend.length > 0 ? (
            <div className="space-y-3">
              <h2 className="text-lg font-semibold">Budgets</h2>
              {categoriesWithSpend.map((c) => (
                <BudgetCard key={c.id} name={c.name} budget={c.monthly_budget} spent={c.spent} />
              ))}
            </div>
          ) : (
            <div className="card">
              <h2 className="text-lg font-semibold mb-2">Categories</h2>
              <ul className="text-sm text-gray-700 space-y-1">
                {categories.map((c) => (
                  <li key={c.id} className="flex justify-between">
                    <span>{c.name}</span>
                    <span className="text-gray-600">Budget: R{c.monthly_budget.toFixed(0)}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          
          <TransactionForm categories={categories} onSubmit={handleAddTx} />
        </aside>
      </main>
    </div>
  );
}






