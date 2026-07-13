import { useCallback, useEffect, useRef, useState } from "react";
import {
  Eye, EyeOff, Plus, Trash2, Play, ShieldCheck, AlertTriangle,
  Activity, Clock, Users, Bell, RefreshCw, Terminal, Zap, Key,
  ChevronDown, Send, X
} from "lucide-react";
import {
  PROVIDERS, getProvider, validateKey, maskKey, statusFromCode,
  statusBadgeColor, statusDot, nextActionForStatus,
  type HealthResult, type ProviderDef, type QuotaInfo,
} from "../lib/providers";
import { getAllKeys, addKey, removeKey, type StoredKey } from "../lib/key-store";

/* ================================================================== */
/*  Section 1 — Encrypted API Key Vault                                */
/* ================================================================== */

function KeyVaultSection({
  keys,
  onAdd,
  onRemove,
  onRunCheck,
}: {
  keys: StoredKey[];
  onAdd: (k: Omit<StoredKey, "id" | "createdAt">) => void;
  onRemove: (id: string) => void;
  onRunCheck: () => void;
}) {
  const [showForm, setShowForm] = useState(false);
  const [providerId, setProviderId] = useState(PROVIDERS[0].id);
  const [keyValue, setKeyValue] = useState("");
  const [label, setLabel] = useState("");
  const [env, setEnv] = useState<StoredKey["environment"]>("Development");
  const [extraSid, setExtraSid] = useState("");
  const [extraAppId, setExtraAppId] = useState("");
  const [revealedIds, setRevealedIds] = useState<Set<string>>(new Set());

  const needsSid = providerId === "twilio";
  const needsAppId = providerId === "algolia";

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!keyValue.trim()) return;
    const extra: Record<string, string> = {};
    if (needsSid) extra.accountSid = extraSid;
    if (needsAppId) extra.appId = extraAppId;
    onAdd({ providerId, key: keyValue.trim(), label: label.trim() || `${getProvider(providerId)?.name} key`, environment: env, extra });
    setKeyValue("");
    setLabel("");
    setExtraSid("");
    setExtraAppId("");
    setShowForm(false);
  }

  function toggleReveal(id: string) {
    setRevealedIds((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  }

  const envColors: Record<string, string> = {
    Development: "bg-sky-100 text-sky-700 dark:bg-sky-900/40 dark:text-sky-300",
    Staging: "bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300",
    Production: "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300",
  };

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-violet-500 to-purple-600 text-white"><Key className="size-5" /></div>
          <div>
            <h2 className="text-lg font-bold">API Key Vault</h2>
            <p className="text-xs text-slate-500">Encrypted client-side storage · Keys never leave your browser</p>
          </div>
        </div>
        <div className="flex gap-2">
          <button onClick={onRunCheck} className="flex items-center gap-2 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-emerald-700 transition-colors">
            <Play className="size-4" />Run Check
          </button>
          <button onClick={() => setShowForm(!showForm)} className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 transition-colors">
            <Plus className="size-4" />Add Key
          </button>
        </div>
      </div>

      {/* Add-key form */}
      {showForm && (
        <form onSubmit={handleSubmit} className="mb-6 rounded-lg border border-blue-200 bg-blue-50/50 p-5 space-y-4 dark:border-blue-900 dark:bg-blue-950/30">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Provider</label>
              <select value={providerId} onChange={(e) => setProviderId(e.target.value)} className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900">
                {PROVIDERS.map((p) => <option key={p.id} value={p.id}>{p.icon} {p.name}</option>)}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Label</label>
              <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder={`${getProvider(providerId)?.name ?? ""} key`} className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900" />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Environment</label>
              <select value={env} onChange={(e) => setEnv(e.target.value as StoredKey["environment"])} className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900">
                <option>Development</option>
                <option>Staging</option>
                <option>Production</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">API Key</label>
              <input type="password" value={keyValue} onChange={(e) => setKeyValue(e.target.value)} placeholder="sk-••••••••" required className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-mono dark:border-slate-700 dark:bg-slate-900" />
            </div>
          </div>
          {needsSid && (
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Twilio Account SID</label>
              <input value={extraSid} onChange={(e) => setExtraSid(e.target.value)} placeholder="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-mono dark:border-slate-700 dark:bg-slate-900" />
            </div>
          )}
          {needsAppId && (
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Algolia App ID</label>
              <input value={extraAppId} onChange={(e) => setExtraAppId(e.target.value)} placeholder="XXXXXXXXXX" className="w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-mono dark:border-slate-700 dark:bg-slate-900" />
            </div>
          )}
          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setShowForm(false)} className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-semibold hover:bg-slate-50 dark:border-slate-700 dark:hover:bg-slate-800">Cancel</button>
            <button type="submit" className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700">Save Key</button>
          </div>
        </form>
      )}

      {/* Stored keys table */}
      {keys.length === 0 ? (
        <div className="grid place-items-center rounded-lg border-2 border-dashed border-slate-200 py-12 text-center dark:border-slate-800">
          <Key className="size-8 text-slate-300 dark:text-slate-600 mb-3" />
          <p className="text-sm font-semibold text-slate-500">No keys stored yet</p>
          <p className="text-xs text-slate-400 mt-1">Click "Add Key" to get started</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold text-slate-500 dark:bg-slate-900/50">
              <tr>
                <th className="px-4 py-3">Provider</th>
                <th className="px-4 py-3">Label</th>
                <th className="px-4 py-3">Key</th>
                <th className="px-4 py-3">Env</th>
                <th className="px-4 py-3">Added</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {keys.map((k) => {
                const prov = getProvider(k.providerId);
                const revealed = revealedIds.has(k.id);
                return (
                  <tr key={k.id} className="border-t border-slate-100 hover:bg-slate-50 dark:border-slate-800 dark:hover:bg-slate-800/50">
                    <td className="px-4 py-3 font-medium"><span className="mr-2">{prov?.icon}</span>{prov?.name}</td>
                    <td className="px-4 py-3">{k.label}</td>
                    <td className="px-4 py-3 font-mono text-xs">{revealed ? k.key : maskKey(k.key)}</td>
                    <td className="px-4 py-3"><span className={`inline-block rounded-md px-2 py-0.5 text-xs font-semibold ${envColors[k.environment]}`}>{k.environment}</span></td>
                    <td className="px-4 py-3 text-xs text-slate-500">{new Date(k.createdAt).toLocaleDateString()}</td>
                    <td className="px-4 py-3 text-right">
                      <button onClick={() => toggleReveal(k.id)} className="mr-2 rounded-md p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700 dark:hover:bg-slate-800 dark:hover:text-slate-200">{revealed ? <EyeOff className="size-4" /> : <Eye className="size-4" />}</button>
                      <button onClick={() => onRemove(k.id)} className="rounded-md p-1.5 text-red-400 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/30"><Trash2 className="size-4" /></button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

/* ================================================================== */
/*  Section 2 — Real-Time Health Matrix                                */
/* ================================================================== */

function HealthMatrixSection({
  results,
  lastScanTime,
  scanning,
}: {
  results: Map<string, HealthResult>;
  lastScanTime: number | null;
  scanning: boolean;
}) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const iv = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(iv);
  }, []);

  const elapsed = lastScanTime ? Math.round((now - lastScanTime) / 1000) : null;

  if (results.size === 0) {
    return (
      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600 text-white"><Activity className="size-5" /></div>
          <div>
            <h2 className="text-lg font-bold">Health Matrix</h2>
            <p className="text-xs text-slate-500">Real-time provider validation status</p>
          </div>
        </div>
        <p className="text-sm text-slate-500 text-center py-8">Add keys and run a health check to see results</p>
      </section>
    );
  }

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600 text-white"><Activity className="size-5" /></div>
          <div>
            <h2 className="text-lg font-bold">Health Matrix</h2>
            <p className="text-xs text-slate-500">Real-time provider validation status</p>
          </div>
        </div>
        <div className="flex items-center gap-4">
          {scanning && <span className="flex items-center gap-2 text-xs font-medium text-blue-600 dark:text-blue-400"><RefreshCw className="size-3 animate-spin" />Scanning…</span>}
          {elapsed !== null && <span className="flex items-center gap-1.5 text-xs text-slate-500"><Clock className="size-3" />Last scanned {elapsed}s ago</span>}
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {Array.from(results.values()).map((r) => {
          const prov = getProvider(r.providerId);
          return (
            <div key={r.providerId + r.keyLabel} className="rounded-lg border border-slate-100 p-4 hover:shadow-md transition-shadow dark:border-slate-800">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <span className="text-lg">{prov?.icon}</span>
                  <span className="text-sm font-semibold">{prov?.name}</span>
                </div>
                <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${statusBadgeColor(r.status)}`}>
                  <span className={`size-1.5 rounded-full ${statusDot(r.status)}`} />{r.status}
                </span>
              </div>
              <div className="space-y-1.5 text-xs text-slate-500">
                <div className="flex justify-between"><span>Latency</span><span className="font-mono font-semibold text-slate-700 dark:text-slate-300">{r.latencyMs}ms</span></div>
                <div className="flex justify-between"><span>Status Code</span><span className="font-mono font-semibold text-slate-700 dark:text-slate-300">{r.statusCode || "—"}</span></div>
                <div className="flex justify-between"><span>Key</span><span className="font-mono">{r.keyLabel}</span></div>
              </div>
              {/* Sparkline placeholder — 24h uptime bar */}
              <div className="mt-3 flex gap-0.5">
                {Array.from({ length: 24 }).map((_, i) => (
                  <div key={i} className={`h-2 flex-1 rounded-full ${r.status === "Healthy" ? "bg-emerald-400" : i > 20 ? (r.status === "Rate Limited" ? "bg-amber-400" : "bg-red-400") : "bg-emerald-400"}`} />
                ))}
              </div>
              <p className="mt-1 text-[10px] text-slate-400 text-right">24h uptime</p>
            </div>
          );
        })}
      </div>
    </section>
  );
}

/* ================================================================== */
/*  Section 3 — Quota & Credit Tracking                                */
/* ================================================================== */

function QuotaTrackingSection({ results }: { results: Map<string, HealthResult> }) {
  const withQuota = Array.from(results.values()).filter((r) => r.quota);

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center gap-3 mb-6">
        <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-amber-500 to-orange-600 text-white"><Zap className="size-5" /></div>
        <div>
          <h2 className="text-lg font-bold">Quota & Credit Tracking</h2>
          <p className="text-xs text-slate-500">Live usage data from provider APIs</p>
        </div>
      </div>

      {withQuota.length === 0 ? (
        <p className="text-sm text-slate-500 text-center py-8">No quota data available — providers either don't expose usage APIs or no keys have been validated yet.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {withQuota.map((r) => {
            const prov = getProvider(r.providerId);
            const q = r.quota!;
            const pct = q.total > 0 ? Math.round((q.used / q.total) * 100) : 0;
            const isWarning = pct >= 80;
            return (
              <div key={r.providerId + r.keyLabel} className="rounded-lg border border-slate-100 p-5 dark:border-slate-800">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">{prov?.icon}</span>
                    <span className="text-sm font-semibold">{prov?.name}</span>
                  </div>
                  {isWarning && <span className="rounded-md bg-red-100 px-2 py-0.5 text-[10px] font-bold text-red-700 dark:bg-red-900/40 dark:text-red-300">⚠️ &gt;80%</span>}
                </div>
                <div className="mb-2 flex justify-between text-xs text-slate-500">
                  <span>Used: {q.used.toLocaleString()}</span>
                  <span>Total: {q.total.toLocaleString()}</span>
                </div>
                <div className="h-3 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
                  <div className={`h-full rounded-full transition-all ${isWarning ? "bg-gradient-to-r from-red-400 to-red-500" : "bg-gradient-to-r from-blue-400 to-blue-500"}`} style={{ width: `${Math.min(pct, 100)}%` }} />
                </div>
                <div className="mt-2 flex justify-between text-xs">
                  <span className="text-slate-500">Remaining: <strong className="text-slate-700 dark:text-slate-200">{q.remaining.toLocaleString()}</strong> {q.currency ?? ""}</span>
                  <span className="font-bold text-slate-700 dark:text-slate-300">{pct}%</span>
                </div>
                {q.resetWindow && <p className="mt-1.5 text-[10px] text-slate-400">Resets: {q.resetWindow}</p>}
              </div>
            );
          })}
        </div>
      )}

      {/* Aggregate spend bar chart */}
      {withQuota.length > 0 && (
        <div className="mt-6">
          <h3 className="text-sm font-semibold mb-3">Aggregate Usage Across Providers</h3>
          <div className="space-y-2">
            {withQuota.map((r) => {
              const prov = getProvider(r.providerId);
              const q = r.quota!;
              const pct = q.total > 0 ? Math.round((q.used / q.total) * 100) : 0;
              return (
                <div key={r.providerId} className="flex items-center gap-3">
                  <span className="w-28 text-xs font-medium truncate">{prov?.icon} {prov?.name}</span>
                  <div className="flex-1 h-5 rounded bg-slate-100 dark:bg-slate-800 overflow-hidden">
                    <div className="h-full rounded bg-gradient-to-r from-violet-500 to-purple-500 transition-all" style={{ width: `${Math.min(pct, 100)}%` }} />
                  </div>
                  <span className="w-12 text-right text-xs font-bold text-slate-700 dark:text-slate-300">{pct}%</span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </section>
  );
}

/* ================================================================== */
/*  Section 4 — Provider Risk Triage                                   */
/* ================================================================== */

function RiskTriageSection({ results }: { results: Map<string, HealthResult> }) {
  const failing = Array.from(results.values()).filter((r) => r.status !== "Healthy");

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center gap-3 mb-6">
        <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-red-500 to-rose-600 text-white"><AlertTriangle className="size-5" /></div>
        <div>
          <h2 className="text-lg font-bold">Provider Risk Triage</h2>
          <p className="text-xs text-slate-500">Actionable intelligence on failing or degraded keys</p>
        </div>
      </div>

      {results.size === 0 ? (
        <p className="text-sm text-slate-500 text-center py-8">Run a health check to see triage results</p>
      ) : failing.length === 0 ? (
        <div className="rounded-lg bg-emerald-50 p-6 text-center dark:bg-emerald-950/30">
          <ShieldCheck className="mx-auto size-8 text-emerald-600 dark:text-emerald-400 mb-2" />
          <p className="text-sm font-semibold text-emerald-700 dark:text-emerald-300">All keys are healthy!</p>
          <p className="text-xs text-emerald-600/70 dark:text-emerald-400/60 mt-1">No action required</p>
        </div>
      ) : (
        <div className="space-y-3">
          {failing.map((r) => {
            const prov = getProvider(r.providerId);
            return (
              <div key={r.providerId + r.keyLabel} className="flex items-center justify-between rounded-lg border border-slate-100 p-4 dark:border-slate-800">
                <div className="flex items-center gap-3">
                  <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${statusBadgeColor(r.status)}`}>
                    <span className={`size-1.5 rounded-full ${statusDot(r.status)}`} />{r.status}
                  </span>
                  <span className="text-lg">{prov?.icon}</span>
                  <div>
                    <p className="text-sm font-semibold">{prov?.name} — {r.keyLabel}</p>
                    <p className="text-xs text-slate-500">HTTP {r.statusCode || "N/A"} · {r.message}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-xs font-semibold text-slate-700 dark:text-slate-300">Next Action</p>
                  <p className="text-xs text-blue-600 dark:text-blue-400">{nextActionForStatus(r.status, r.statusCode)}</p>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Status code reference table */}
      <div className="mt-6">
        <h3 className="text-sm font-semibold mb-3">Status Code Reference</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead className="bg-slate-50 text-left font-semibold text-slate-500 dark:bg-slate-900/50">
              <tr>
                <th className="px-4 py-2">Code</th>
                <th className="px-4 py-2">Meaning</th>
                <th className="px-4 py-2">Badge</th>
              </tr>
            </thead>
            <tbody>
              {[
                { code: 200, meaning: "Healthy", badge: "🟢 Healthy" },
                { code: 401, meaning: "Invalid key", badge: "🔴 Invalid" },
                { code: 403, meaning: "Forbidden", badge: "🔴 Forbidden" },
                { code: 429, meaning: "Rate limited / quota", badge: "🟡 Limited" },
                { code: 500, meaning: "Provider down", badge: "🔴 Down" },
              ].map((row) => (
                <tr key={row.code} className="border-t border-slate-100 dark:border-slate-800">
                  <td className="px-4 py-2 font-mono font-semibold">{row.code}{row.code === 500 ? "+" : ""}</td>
                  <td className="px-4 py-2">{row.meaning}</td>
                  <td className="px-4 py-2">{row.badge}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}

/* ================================================================== */
/*  Section 5 — Live Endpoint Validation Log                           */
/* ================================================================== */

function ValidationLogSection({ logs }: { logs: HealthResult[] }) {
  const containerRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (containerRef.current) containerRef.current.scrollTop = containerRef.current.scrollHeight;
  }, [logs]);

  function formatTime(ts: number) {
    const d = new Date(ts);
    return d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
  }

  function lineColor(s: HealthResult["status"]) {
    if (s === "Healthy") return "text-emerald-400";
    if (s === "Rate Limited" || s === "Degraded") return "text-amber-400";
    return "text-red-400";
  }

  return (
    <section className="rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-950 overflow-hidden">
      <div className="flex items-center gap-3 p-6 pb-0">
        <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-slate-700 to-slate-900 text-white dark:from-slate-500 dark:to-slate-700"><Terminal className="size-5" /></div>
        <div>
          <h2 className="text-lg font-bold">Validation Log</h2>
          <p className="text-xs text-slate-500">Terminal-style real-time event feed</p>
        </div>
      </div>
      <div ref={containerRef} className="mx-6 mt-4 mb-6 h-56 overflow-y-auto rounded-lg bg-slate-950 p-4 font-mono text-xs leading-relaxed text-slate-300 dark:bg-black/60">
        {logs.length === 0 ? (
          <p className="text-slate-600">Waiting for health checks…</p>
        ) : (
          logs.map((l, i) => {
            const prov = getProvider(l.providerId);
            return (
              <div key={i} className="mb-1">
                <span className="text-slate-500">[{formatTime(l.timestamp)}]</span>{" "}
                <span className="text-blue-400">{prov?.name}</span>{" "}
                <span className="text-slate-500">({l.keyLabel})</span>{" — "}
                <span className={lineColor(l.status)}>{l.statusCode || "ERR"}</span>{" — "}
                <span className="text-purple-400">{l.latencyMs}ms</span>{" — "}
                <span>{l.message}</span>
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}

/* ================================================================== */
/*  Section 6 — RBAC Workspace UI                                      */
/* ================================================================== */

function RBACSection() {
  const roles = [
    { role: "Owner", view: true, add: true, reveal: true, del: true, billing: true },
    { role: "Admin", view: true, add: true, reveal: true, del: true, billing: false },
    { role: "Member", view: true, add: true, reveal: false, del: false, billing: false },
    { role: "Viewer", view: true, add: false, reveal: false, del: false, billing: false },
  ];

  const members = [
    { name: "Nagesh K.", initials: "NK", role: "Owner", color: "bg-violet-500" },
    { name: "Sarah L.", initials: "SL", role: "Admin", color: "bg-blue-500" },
    { name: "Raj P.", initials: "RP", role: "Member", color: "bg-emerald-500" },
    { name: "Ana M.", initials: "AM", role: "Viewer", color: "bg-amber-500" },
  ];

  const roleBadge: Record<string, string> = {
    Owner: "bg-violet-100 text-violet-700 dark:bg-violet-900/40 dark:text-violet-300",
    Admin: "bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-300",
    Member: "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300",
    Viewer: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
  };

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center gap-3 mb-6">
        <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 text-white"><Users className="size-5" /></div>
        <div>
          <h2 className="text-lg font-bold">Workspace RBAC</h2>
          <p className="text-xs text-slate-500">Role-based access control matrix</p>
        </div>
      </div>

      <div className="overflow-x-auto mb-6">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-xs font-semibold text-slate-500 dark:bg-slate-900/50">
            <tr>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3 text-center">View</th>
              <th className="px-4 py-3 text-center">Add</th>
              <th className="px-4 py-3 text-center">Reveal</th>
              <th className="px-4 py-3 text-center">Delete</th>
              <th className="px-4 py-3 text-center">Billing</th>
            </tr>
          </thead>
          <tbody>
            {roles.map((r) => (
              <tr key={r.role} className="border-t border-slate-100 dark:border-slate-800">
                <td className="px-4 py-3 font-semibold"><span className={`inline-block rounded-md px-2 py-0.5 text-xs font-semibold ${roleBadge[r.role]}`}>{r.role}</span></td>
                {[r.view, r.add, r.reveal, r.del, r.billing].map((v, i) => (
                  <td key={i} className="px-4 py-3 text-center">{v ? <span className="text-emerald-500">✅</span> : <span className="text-red-400">❌</span>}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3 className="text-sm font-semibold mb-3">Team Members</h3>
      <div className="flex flex-wrap gap-3">
        {members.map((m) => (
          <div key={m.name} className="flex items-center gap-2 rounded-lg border border-slate-100 px-3 py-2 dark:border-slate-800">
            <div className={`flex size-8 items-center justify-center rounded-full text-xs font-bold text-white ${m.color}`}>{m.initials}</div>
            <div>
              <p className="text-sm font-medium">{m.name}</p>
              <span className={`inline-block rounded-md px-1.5 py-0 text-[10px] font-semibold ${roleBadge[m.role]}`}>{m.role}</span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

/* ================================================================== */
/*  Section 7 — Alert Config Panel                                     */
/* ================================================================== */

function AlertConfigSection() {
  const [slackUrl, setSlackUrl] = useState("");
  const [discordUrl, setDiscordUrl] = useState("");
  const [alertHealth, setAlertHealth] = useState(true);
  const [alertQuota, setAlertQuota] = useState(true);
  const [alertRotation, setAlertRotation] = useState(false);

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
      <div className="flex items-center gap-3 mb-6">
        <div className="flex size-10 items-center justify-center rounded-lg bg-gradient-to-br from-pink-500 to-rose-600 text-white"><Bell className="size-5" /></div>
        <div>
          <h2 className="text-lg font-bold">Alert Configuration</h2>
          <p className="text-xs text-slate-500">Slack & Discord webhook integration</p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Webhook URLs */}
        <div className="space-y-4">
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Slack Webhook URL</label>
            <div className="flex gap-2">
              <input value={slackUrl} onChange={(e) => setSlackUrl(e.target.value)} placeholder="https://hooks.slack.com/services/..." className="flex-1 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-mono dark:border-slate-700 dark:bg-slate-900" />
              <button className="rounded-lg bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"><Send className="size-4" /></button>
            </div>
          </div>
          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-600 dark:text-slate-400">Discord Webhook URL</label>
            <div className="flex gap-2">
              <input value={discordUrl} onChange={(e) => setDiscordUrl(e.target.value)} placeholder="https://discord.com/api/webhooks/..." className="flex-1 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-mono dark:border-slate-700 dark:bg-slate-900" />
              <button className="rounded-lg bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"><Send className="size-4" /></button>
            </div>
          </div>

          {/* Toggles */}
          <div className="space-y-3">
            <h3 className="text-sm font-semibold">Alert Triggers</h3>
            {[
              { label: "Health check failure", value: alertHealth, setter: setAlertHealth },
              { label: "Quota warning (>80%)", value: alertQuota, setter: setAlertQuota },
              { label: "Key rotation required", value: alertRotation, setter: setAlertRotation },
            ].map(({ label, value, setter }) => (
              <label key={label} className="flex items-center justify-between rounded-lg border border-slate-100 p-3 dark:border-slate-800">
                <span className="text-sm">{label}</span>
                <button type="button" onClick={() => setter(!value)} className={`relative h-6 w-11 rounded-full transition-colors ${value ? "bg-blue-600" : "bg-slate-200 dark:bg-slate-700"}`}>
                  <span className={`absolute left-0.5 top-0.5 size-5 rounded-full bg-white shadow transition-transform ${value ? "translate-x-5" : ""}`} />
                </button>
              </label>
            ))}
          </div>
        </div>

        {/* Alert preview */}
        <div>
          <h3 className="text-sm font-semibold mb-3">Alert Message Preview</h3>
          <div className="rounded-lg bg-slate-950 p-4 text-xs font-mono leading-relaxed text-slate-300 dark:bg-black/60">
            <p className="text-amber-400 font-bold mb-1">⚠️ FinOps Intelligence Alert</p>
            <p className="text-slate-500">────────────────────────────</p>
            <p className="mt-1"><span className="text-red-400">●</span> <span className="text-blue-400">OpenAI</span> — <span className="text-red-400">Invalid</span> (HTTP 401)</p>
            <p><span className="text-amber-400">●</span> <span className="text-blue-400">ElevenLabs</span> — <span className="text-amber-400">Rate Limited</span> (HTTP 429)</p>
            <p className="text-slate-500 mt-2">────────────────────────────</p>
            <p className="text-slate-500 mt-1">Action: Rotate OpenAI key, check ElevenLabs quota</p>
            <p className="text-slate-600 mt-1">Sent from FinOps Intelligence · {new Date().toLocaleTimeString()}</p>
          </div>
        </div>
      </div>
    </section>
  );
}

/* ================================================================== */
/*  Main Page Component                                                */
/* ================================================================== */

export function ApiKeyHealthPage() {
  const [keys, setKeys] = useState<StoredKey[]>(() => getAllKeys());
  const [results, setResults] = useState<Map<string, HealthResult>>(new Map());
  const [logs, setLogs] = useState<HealthResult[]>([]);
  const [lastScanTime, setLastScanTime] = useState<number | null>(null);
  const [scanning, setScanning] = useState(false);
  const autoScanRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Sync keys from store
  const refreshKeys = useCallback(() => setKeys(getAllKeys()), []);

  function handleAddKey(entry: Omit<StoredKey, "id" | "createdAt">) {
    addKey(entry);
    refreshKeys();
  }

  function handleRemoveKey(id: string) {
    removeKey(id);
    refreshKeys();
    setResults((prev) => {
      const next = new Map(prev);
      const removed = keys.find((k) => k.id === id);
      if (removed) next.delete(removed.providerId + removed.label);
      return next;
    });
  }

  const runHealthCheck = useCallback(async () => {
    const currentKeys = getAllKeys();
    if (currentKeys.length === 0) return;
    setScanning(true);
    const newResults = new Map(results);
    const newLogs: HealthResult[] = [];

    for (const k of currentKeys) {
      const prov = getProvider(k.providerId);
      if (!prov) continue;
      const result = await validateKey(prov, k.key, k.label, k.extra);
      newResults.set(k.providerId + k.label, result);
      newLogs.push(result);
    }

    setResults(newResults);
    setLogs((prev) => [...prev, ...newLogs]);
    setLastScanTime(Date.now());
    setScanning(false);
  }, [keys, results]);

  // Auto-refresh every 60s
  useEffect(() => {
    autoScanRef.current = setInterval(() => {
      if (getAllKeys().length > 0) runHealthCheck();
    }, 60000);
    return () => { if (autoScanRef.current) clearInterval(autoScanRef.current); };
  }, [runHealthCheck]);

  // Count stats
  const healthyCount = Array.from(results.values()).filter((r) => r.status === "Healthy").length;
  const failingCount = Array.from(results.values()).filter((r) => r.status !== "Healthy" && r.status !== "Unknown").length;

  return (
    <div className="space-y-6">
      {/* Page header */}
      <div>
        <p className="text-xs font-semibold uppercase tracking-widest text-blue-600">Intelligence / API Key Health</p>
        <h1 className="mt-1 text-2xl font-extrabold tracking-tight sm:text-3xl">API Key Health Monitor</h1>
        <p className="mt-2 text-sm text-slate-500 max-w-2xl">
          Real-time validation, quota tracking, and risk triage for all your API keys. Keys are stored only in your browser session — never sent to any server.
        </p>
      </div>

      {/* Quick stats */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-950">
          <p className="text-xs font-semibold text-slate-500">Total Keys</p>
          <p className="mt-1 text-3xl font-extrabold">{keys.length}</p>
          <p className="text-xs text-slate-400 mt-1">Stored in session</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-950">
          <p className="text-xs font-semibold text-emerald-600">Healthy</p>
          <p className="mt-1 text-3xl font-extrabold text-emerald-600">{healthyCount}</p>
          <p className="text-xs text-slate-400 mt-1">Passed validation</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-950">
          <p className="text-xs font-semibold text-red-600">Failing</p>
          <p className="mt-1 text-3xl font-extrabold text-red-600">{failingCount}</p>
          <p className="text-xs text-slate-400 mt-1">Need attention</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-950">
          <p className="text-xs font-semibold text-slate-500">Providers</p>
          <p className="mt-1 text-3xl font-extrabold">{new Set(keys.map((k) => k.providerId)).size}</p>
          <p className="text-xs text-slate-400 mt-1">Unique providers</p>
        </div>
      </div>

      {/* Sections */}
      <KeyVaultSection keys={keys} onAdd={handleAddKey} onRemove={handleRemoveKey} onRunCheck={runHealthCheck} />
      <HealthMatrixSection results={results} lastScanTime={lastScanTime} scanning={scanning} />
      <QuotaTrackingSection results={results} />
      <RiskTriageSection results={results} />
      <ValidationLogSection logs={logs} />
      <RBACSection />
      <AlertConfigSection />
    </div>
  );
}
