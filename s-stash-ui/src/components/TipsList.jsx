export default function TipsList({ tips = [] }) {
    if (!tips.length) return <div className="card">No tips today 🎉</div>;
    return (
      <div className="space-y-3">
        {tips.map((t, i) => (
          <div key={i} className="card">
            <p className="font-medium text-pink-700">{t.message}</p>
            {t.actions?.length ? (
              <ul className="mt-2 list-disc list-inside text-sm text-gray-700">
                {t.actions.map((a, j) => (
                  <li key={j}>
                    {a.type.replaceAll("_", " ")}{" "}
                    {a.amount ? `(R${a.amount})` : ""}
                  </li>
                ))}
              </ul>
            ) : null}
          </div>
        ))}
      </div>
    );
  }
  