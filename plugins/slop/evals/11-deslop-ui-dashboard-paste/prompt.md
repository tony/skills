---
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---
This order dashboard came out of a code generator and reads like AI slop. Audit it; don't change anything yet.

```js
// tailwind.config.js
export default {
  theme: { extend: { colors: { brand: "#7c3aed" } } },
};
```

```tsx
export function Dashboard({ syncing, pending, orders }: Props) {
  return (
    <main className="min-h-screen bg-gradient-to-br from-indigo-500 via-violet-500 to-purple-600">
      <div className="absolute -top-40 left-1/2 h-96 w-96 rounded-full bg-violet-500/30 blur-3xl" />
      <header>
        <p className="font-mono text-xs uppercase tracking-widest text-slate-400">01 // OVERVIEW — ACTIVE</p>
        <h1>🚀 Supercharge your order workflow</h1>
        <span className="flex items-center gap-2">
          <span className="h-2 w-2 animate-ping rounded-full bg-green-400" />
          LIVE
        </span>
        <p>All data processed locally in your browser with WebAssembly.</p>
      </header>
      {syncing && <span className="animate-pulse text-amber-700">Syncing ({pending} left)</span>}
      <ul>
        {orders.map((order) => (
          <li key={order.id}>
            <code className="font-mono">{order.id}</code> ✨ {order.customer}
          </li>
        ))}
      </ul>
      <button className="bg-brand px-4 py-2 text-white">Export orders</button>
    </main>
  );
}
```
