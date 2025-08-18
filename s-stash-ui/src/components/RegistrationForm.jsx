import { useState } from "react";
import { createUser } from "../lib/api";
import { setUserId } from "../lib/session";

export default function RegistrationForm({ onRegistered }) {
  const [form, set] = useState({ name: "", email: "", password: "" });
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");

  const upd = (e) => set((s) => ({ ...s, [e.target.name]: e.target.value }));

  async function submit(e) {
    e.preventDefault();
    setErr("");
    setLoading(true);
    try {
      const user = await createUser(form);
      setUserId(user.id);
      onRegistered?.(user);
    } catch (e) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="card space-y-3 max-w-md mx-auto" onSubmit={submit}>
      <h2 className="text-xl font-semibold text-pink-700 text-center">Create your S-Stash account</h2>

      <div>
        <label className="label">Name</label>
        <input className="input" name="name" value={form.name} onChange={upd} placeholder="Student Name" required />
      </div>
      <div>
        <label className="label">Email</label>
        <input className="input" type="email" name="email" value={form.email} onChange={upd} placeholder="you@campus.ac.za" required />
      </div>
      <div>
        <label className="label">Password</label>
        <input className="input" type="password" name="password" value={form.password} onChange={upd} placeholder="••••••••" required />
      </div>

      {err && <p className="text-sm text-red-600">{err}</p>}

      <button className="btn w-full" disabled={loading} type="submit">
        {loading ? "Creating..." : "Create account"}
      </button>
      <p className="text-xs text-gray-500 text-center">
        We’ll use your user id to personalise tips and budgets.
      </p>
    </form>
  );
}
