import { useState } from "react";

export default function CategoryRow({ cat, onSave }) {
  const [editing, setEditing] = useState(false);
  const [budget, setBudget] = useState(cat.monthly_budget);

  if (!editing) {
    return (
      <li className="flex justify-between items-center">
        <span>{cat.name}</span>
        <div className="flex items-center gap-2">
          <span className="text-gray-600">Budget: R{cat.monthly_budget.toFixed(0)}</span>
          <button className="text-pink-700 text-sm" onClick={() => setEditing(true)}>Edit</button>
        </div>
      </li>
    );
  }

  return (
    <li className="flex justify-between items-center gap-2">
      <span className="text-sm">{cat.name}</span>
      <form
        className="flex items-center gap-2"
        onSubmit={(e) => { e.preventDefault(); onSave?.(cat.id, { monthly_budget: Number(budget) }); setEditing(false); }}
      >
        <input className="input w-28" type="number" min="0" step="0.01" value={budget} onChange={(e)=>setBudget(e.target.value)} />
        <button className="btn" type="submit">Save</button>
        <button type="button" className="text-gray-600 text-sm" onClick={()=>{ setBudget(cat.monthly_budget); setEditing(false); }}>Cancel</button>
      </form>
    </li>
  );
}
