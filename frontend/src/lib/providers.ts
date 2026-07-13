/** Provider definitions and live API validation logic.
 *  All calls run directly from the browser — keys never leave the client. */

export interface ProviderDef {
  id: string;
  name: string;
  icon: string;
  /** Build the Request object for a health-check call. */
  buildRequest: (key: string, extra?: Record<string, string>) => { url: string; init: RequestInit };
  /** If the provider exposes quota/credit info, parse it from the health-check response body. */
  parseQuota?: (body: any) => QuotaInfo | null;
}

export interface QuotaInfo {
  total: number;
  used: number;
  remaining: number;
  resetWindow?: string;
  currency?: string;
}

export interface HealthResult {
  providerId: string;
  keyLabel: string;
  status: "Healthy" | "Degraded" | "Down" | "Rate Limited" | "Invalid" | "Unknown";
  statusCode: number;
  latencyMs: number;
  message: string;
  timestamp: number;
  quota?: QuotaInfo | null;
}

/* ------------------------------------------------------------------ */
/*  Provider Registry                                                  */
/* ------------------------------------------------------------------ */

export const PROVIDERS: ProviderDef[] = [
  {
    id: "openai",
    name: "OpenAI",
    icon: "🤖",
    buildRequest: (key) => ({
      url: "https://api.openai.com/v1/models",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "anthropic",
    name: "Anthropic",
    icon: "🧠",
    buildRequest: (key) => ({
      url: "https://api.anthropic.com/v1/messages",
      init: {
        method: "POST",
        headers: {
          "x-api-key": key,
          "Content-Type": "application/json",
          "anthropic-version": "2023-06-01",
          "anthropic-dangerous-direct-browser-access": "true",
        },
        body: JSON.stringify({
          model: "claude-3-haiku-20240307",
          max_tokens: 1,
          messages: [{ role: "user", content: "hi" }],
        }),
      },
    }),
  },
  {
    id: "gemini",
    name: "Gemini",
    icon: "💎",
    buildRequest: (key) => ({
      url: `https://generativelanguage.googleapis.com/v1beta/models?key=${key}`,
      init: {},
    }),
  },
  {
    id: "groq",
    name: "Groq",
    icon: "⚡",
    buildRequest: (key) => ({
      url: "https://api.groq.com/openai/v1/models",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "elevenlabs",
    name: "ElevenLabs",
    icon: "🔊",
    buildRequest: (key) => ({
      url: "https://api.elevenlabs.io/v1/user",
      init: { headers: { "xi-api-key": key } },
    }),
    parseQuota: (body) => {
      if (body?.subscription) {
        const s = body.subscription;
        return {
          total: s.character_limit ?? 0,
          used: s.character_count ?? 0,
          remaining: (s.character_limit ?? 0) - (s.character_count ?? 0),
          resetWindow: s.next_character_count_reset_unix
            ? new Date(s.next_character_count_reset_unix * 1000).toLocaleDateString()
            : undefined,
          currency: "characters",
        };
      }
      return null;
    },
  },
  {
    id: "serpapi",
    name: "SerpApi",
    icon: "🔍",
    buildRequest: (key) => ({
      url: `https://serpapi.com/account?api_key=${key}`,
      init: {},
    }),
    parseQuota: (body) => {
      if (body?.total_searches_left !== undefined) {
        return {
          total: (body.total_searches_left ?? 0) + (body.this_month_usage ?? 0),
          used: body.this_month_usage ?? 0,
          remaining: body.total_searches_left ?? 0,
          resetWindow: body.plan_searches_left !== undefined ? "Monthly" : undefined,
          currency: "searches",
        };
      }
      return null;
    },
  },
  {
    id: "brave",
    name: "Brave Search",
    icon: "🦁",
    buildRequest: (key) => ({
      url: "https://api.search.brave.com/res/v1/web/search?q=test",
      init: { headers: { "X-Subscription-Token": key } },
    }),
  },
  {
    id: "cohere",
    name: "Cohere",
    icon: "🌀",
    buildRequest: (key) => ({
      url: "https://api.cohere.ai/v1/models",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "deepgram",
    name: "Deepgram",
    icon: "🎙️",
    buildRequest: (key) => ({
      url: "https://api.deepgram.com/v1/projects",
      init: { headers: { Authorization: `Token ${key}` } },
    }),
  },
  {
    id: "replicate",
    name: "Replicate",
    icon: "🔁",
    buildRequest: (key) => ({
      url: "https://api.replicate.com/v1/models",
      init: { headers: { Authorization: `Token ${key}` } },
    }),
  },
  {
    id: "huggingface",
    name: "Hugging Face",
    icon: "🤗",
    buildRequest: (key) => ({
      url: "https://huggingface.co/api/whoami-v2",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "assemblyai",
    name: "AssemblyAI",
    icon: "📝",
    buildRequest: (key) => ({
      url: "https://api.assemblyai.com/v2/transcript",
      init: { headers: { Authorization: key } },
    }),
  },
  {
    id: "stability",
    name: "Stability AI",
    icon: "🎨",
    buildRequest: (key) => ({
      url: "https://api.stability.ai/v1/user/account",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
    parseQuota: (body) => {
      if (body?.credits !== undefined) {
        return {
          total: body.credits ?? 0,
          used: 0,
          remaining: body.credits ?? 0,
          currency: "credits",
        };
      }
      return null;
    },
  },
  {
    id: "cloudflare",
    name: "Cloudflare",
    icon: "☁️",
    buildRequest: (key) => ({
      url: "https://api.cloudflare.com/client/v4/user",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "github",
    name: "GitHub",
    icon: "🐙",
    buildRequest: (key) => ({
      url: "https://api.github.com/user",
      init: { headers: { Authorization: `Bearer ${key}`, Accept: "application/vnd.github.v3+json" } },
    }),
    parseQuota: (_body, headers) => {
      // GitHub returns rate limit info in headers
      return null;
    },
  },
  {
    id: "twilio",
    name: "Twilio",
    icon: "📞",
    buildRequest: (key, extra) => ({
      url: "https://api.twilio.com/2010-04-01/Accounts.json",
      init: {
        headers: { Authorization: `Basic ${btoa((extra?.accountSid ?? "") + ":" + key)}` },
      },
    }),
  },
  {
    id: "sendgrid",
    name: "SendGrid",
    icon: "✉️",
    buildRequest: (key) => ({
      url: "https://api.sendgrid.com/v3/user/profile",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "algolia",
    name: "Algolia",
    icon: "🔎",
    buildRequest: (key, extra) => ({
      url: `https://${extra?.appId ?? "missing"}-dsn.algolia.net/1/indexes`,
      init: {
        headers: {
          "X-Algolia-API-Key": key,
          "X-Algolia-Application-Id": extra?.appId ?? "",
        },
      },
    }),
  },
  {
    id: "posthog",
    name: "PostHog",
    icon: "🦔",
    buildRequest: (key) => ({
      url: "https://app.posthog.com/api/users/@me/",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "auth0",
    name: "Auth0",
    icon: "🔐",
    buildRequest: (key) => ({
      url: "https://auth0.com/api/v2/users",
      init: { headers: { Authorization: `Bearer ${key}` } },
    }),
  },
  {
    id: "hunter",
    name: "Hunter.io",
    icon: "🎯",
    buildRequest: (key) => ({
      url: `https://api.hunter.io/v2/account?api_key=${key}`,
      init: {},
    }),
    parseQuota: (body) => {
      if (body?.data) {
        const d = body.data;
        return {
          total: d.requests?.searches?.available ?? 0,
          used: d.requests?.searches?.used ?? 0,
          remaining: (d.requests?.searches?.available ?? 0) - (d.requests?.searches?.used ?? 0),
          resetWindow: "Monthly",
          currency: "searches",
        };
      }
      return null;
    },
  },
  {
    id: "apify",
    name: "Apify",
    icon: "🕷️",
    buildRequest: (key) => ({
      url: `https://api.apify.com/v2/users/me?token=${key}`,
      init: {},
    }),
  },
  {
    id: "google_maps",
    name: "Google Maps",
    icon: "🗺️",
    buildRequest: (key) => ({
      url: `https://maps.googleapis.com/maps/api/geocode/json?address=test&key=${key}`,
      init: {},
    }),
  },
  {
    id: "google_search",
    name: "Google Search",
    icon: "🔎",
    buildRequest: (key) => ({
      url: `https://www.googleapis.com/customsearch/v1?key=${key}&q=test&cx=000000000000000000000:aaaaaaaaaaa`,
      init: {},
    }),
  },
];

export function getProvider(id: string): ProviderDef | undefined {
  return PROVIDERS.find((p) => p.id === id);
}

/* ------------------------------------------------------------------ */
/*  Status code → human-readable mapping                               */
/* ------------------------------------------------------------------ */

export function statusFromCode(code: number): HealthResult["status"] {
  if (code === 200 || code === 201) return "Healthy";
  if (code === 401) return "Invalid";
  if (code === 403) return "Invalid";
  if (code === 429) return "Rate Limited";
  if (code >= 500) return "Down";
  if (code >= 400) return "Degraded";
  return "Unknown";
}

export function nextActionForStatus(status: HealthResult["status"], code: number): string {
  switch (status) {
    case "Healthy":
      return "No action needed";
    case "Invalid":
      return code === 403 ? "Check permissions or rotate key" : "Rotate or regenerate API key";
    case "Rate Limited":
      return "Check quota and wait for reset window";
    case "Down":
      return "Contact provider — service outage detected";
    case "Degraded":
      return "Review API response and check provider status page";
    default:
      return "Investigate manually";
  }
}

export function statusBadgeColor(status: HealthResult["status"]): string {
  switch (status) {
    case "Healthy":
      return "bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300";
    case "Rate Limited":
      return "bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300";
    case "Degraded":
      return "bg-amber-100 text-amber-700 dark:bg-amber-900/40 dark:text-amber-300";
    case "Invalid":
    case "Down":
      return "bg-red-100 text-red-700 dark:bg-red-900/40 dark:text-red-300";
    default:
      return "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300";
  }
}

export function statusDot(status: HealthResult["status"]): string {
  switch (status) {
    case "Healthy":
      return "bg-emerald-500";
    case "Rate Limited":
    case "Degraded":
      return "bg-amber-500";
    case "Invalid":
    case "Down":
      return "bg-red-500";
    default:
      return "bg-slate-400";
  }
}

/* ------------------------------------------------------------------ */
/*  Live validation runner                                             */
/* ------------------------------------------------------------------ */

export async function validateKey(
  provider: ProviderDef,
  key: string,
  label: string,
  extra?: Record<string, string>
): Promise<HealthResult> {
  const { url, init } = provider.buildRequest(key, extra);
  const start = performance.now();
  try {
    const res = await fetch(url, { ...init, signal: AbortSignal.timeout(15000) });
    const latency = Math.round(performance.now() - start);
    let quota: QuotaInfo | null = null;
    if (provider.parseQuota && res.ok) {
      try {
        const body = await res.clone().json();
        quota = provider.parseQuota(body);
      } catch { /* ignore parse errors */ }
    }
    return {
      providerId: provider.id,
      keyLabel: label,
      status: statusFromCode(res.status),
      statusCode: res.status,
      latencyMs: latency,
      message: res.ok ? "Connection successful" : `HTTP ${res.status} ${res.statusText}`,
      timestamp: Date.now(),
      quota,
    };
  } catch (err: any) {
    const latency = Math.round(performance.now() - start);
    // CORS errors or network failures
    if (err?.name === "TypeError" && err?.message?.includes("fetch")) {
      return {
        providerId: provider.id,
        keyLabel: label,
        status: "Degraded",
        statusCode: 0,
        latencyMs: latency,
        message: "CORS blocked — key may be valid but browser cannot verify directly",
        timestamp: Date.now(),
      };
    }
    return {
      providerId: provider.id,
      keyLabel: label,
      status: "Down",
      statusCode: 0,
      latencyMs: latency,
      message: err?.message ?? "Network error",
      timestamp: Date.now(),
    };
  }
}

/* ------------------------------------------------------------------ */
/*  Key masking                                                        */
/* ------------------------------------------------------------------ */

export function maskKey(key: string): string {
  if (key.length <= 8) return "••••••••";
  return key.slice(0, 4) + "••••••••••••" + key.slice(-4);
}
