import { useState } from "react";

export default function TransactionForm({ categories = [], onSubmit }) {
  const [form, setForm] = useState({
    category_id: "",
    amount: "",
    type: "outflow",
    method: "card",
    merchant: "",
    note: "",
    date: new Date().toISOString().slice(0, 10),
  });

  const update = (e) =>
    setForm((s) => ({ ...s, [e.target.name]: e.target.value }));

  return (
    <form
      className="card space-y-3"
      onSubmit={(e) => {
        e.preventDefault();
        const payload = {
          ...form,
          category_id: form.category_id ? Number(form.category_id) : null,
          amount: Number(form.amount),
        };
        onSubmit?.(payload);
      }}
    >
      <h3 className="font-semibold">Add transaction</h3>
      <div>
        <label className="label">Type</label>
        <select
          name="type"
          className="input"
          value={form.type}
          onChange={update}
        >
          <option value="outflow">Expense (outflow)</option>
          <option value="inflow">Income (inflow)</option>
        </select>
      </div>

      <div>
        <label className="label">Category</label>
        <select
          name="category_id"
          className="input"
          value={form.category_id}
          onChange={update}
          disabled={form.type === "inflow"}
          required={form.type === "outflow"}
        >
          <option value="">Select…</option>
          {categories.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label className="label">Amount (R)</label>
        <input
          name="amount"
          type="number"
          min="1"
          step="0.01"
          className="input"
          value={form.amount}
          onChange={update}
          required
        />
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="label">Method</label>
          <select
            name="method"
            className="input"
            value={form.method}
            onChange={update}
          >
            <option>card</option>
            <option>cash</option>
            <option>eft</option>
          </select>
        </div>
        <div>
          <label className="label">Date</label>
          <input
            name="date"
            type="date"
            className="input"
            value={form.date}
            onChange={update}
          />
        </div>
      </div>

      <div>
        <label className="label">Merchant / Source</label>
        <input
          name="merchant"
          className="input"
          value={form.merchant}
          onChange={update}
          placeholder="Shoprite / Bursary"
        />
      </div>

      <div>
        <label className="label">Note</label>
        <input
          name="note"
          className="input"
          value={form.note}
          onChange={update}
          placeholder="optional"
        />
      </div>

      <button className="btn" type="submit">
        Save
      </button>
    </form>
  );
}
