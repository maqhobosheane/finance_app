import { useState } from "react";

export default function NewBudgetForm({ onCreate }) {
  const [form, set] = useState({ name: "", monthly_budget: "", is_fixed: false });
  const upd = (e) => {
    const { name, value, type, checked } = e.target;
    set((s) => ({ ...s, [name]: type === "checkbox" ? checked : value }));
  };

  return (
    <form
      className="card space-y-3"
      onSubmit={(e) => {
        e.preventDefault();
        const payload = { 
          name: form.name.trim(),
          monthly_budget: Number(form.monthly_budget || 0),
          is_fixed: !!form.is_fixed
        };
        if (!payload.name) return;
        onCreate?.(payload);
      }}
    >
      <h3 className="font-semibold">New Budget</h3>
      <div>
        <label className="label">Name</label>
        <input name="name" className="input" value={form.name} onChange={upd} placeholder="e.g. Groceries" />
      </div>
      <div>
        <label className="label">Monthly Budget (R)</label>
        <input name="monthly_budget" type="number" min="0" step="0.01" className="input"
               value={form.monthly_budget} onChange={upd} placeholder="e.g. 800" />
      </div>
      <label className="inline-flex items-center gap-2 text-sm">
        <input type="checkbox" name="is_fixed" checked={form.is_fixed} onChange={upd} />
        Fixed (rent, fees)
      </label>
      <button className="btn" type="submit">Create</button>
    </form>
  );
}
