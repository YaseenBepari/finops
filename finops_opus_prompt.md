# Prompt for Claude Opus 4.6 — FinOps Intelligence Page (API Key Health Clone)

---

## Context

I am building a **FinOps Intelligence** page (nav item in my local project at `http://localhost:5173/api-key-health`) that replicates the full feature set of [https://apikeyhealth.com](https://apikeyhealth.com).

I want a **pixel-faithful, fully functional clone** of that product's core dashboard — not a mockup, not a demo — a real working implementation where entering an actual API key returns **live, real metrics** from provider APIs.

---

## Features to Replicate (Exact)

### 1. Encrypted API Key Vault UI
- Input field to add a provider API key (masked by default)
- Provider selector: OpenAI, Anthropic, Gemini, Groq, ElevenLabs, SerpApi, Brave, Cloudflare, GitHub, Twilio, SendGrid, Cohere, Deepgram, Replicate, Hugging Face, AssemblyAI, Stability AI, Apify, PostHog, Algolia, Google Maps, Google Search, Auth0, Hunter.io
- Show stored keys masked (e.g. `sk-**************3xQ`) with a **Reveal** button
- Label each key with environment tag: `Development` / `Staging` / `Production`

---

### 2. Real-Time Health Matrix
- For each stored key, run a **live validation call** against the provider's official endpoint
- Return real status: `Healthy` / `Degraded` / `Down` / `Rate Limited` / `Invalid`
- Show real **response latency in ms**
- Show a **24h sparkline / uptime indicator** per provider
- Live **"Last scanned X seconds ago"** counter

---

### 3. Quota & Credit Tracking (Live Data)
For providers that expose quota/credit APIs, fetch and display:
- Total credits / quota
- Used credits
- Remaining credits
- Reset window (if available)

Also include:
- Aggregate **spend/usage bar chart** across all providers
- Visual **warning badge** when a key is >80% quota consumed

---

### 4. Provider Risk Triage Panel
Parse HTTP status codes from health checks and map to human-readable status:

| Status Code | Meaning             | Badge        |
|-------------|---------------------|--------------|
| `401`       | Invalid key         | 🔴 Invalid   |
| `403`       | Forbidden           | 🔴 Forbidden |
| `429`       | Rate limited/quota  | 🟡 Limited   |
| `5xx`       | Provider down       | 🔴 Down      |
| `200`       | Healthy             | 🟢 Healthy   |

- Show "Next Action" suggestion per failing key (e.g. "Rotate key", "Check quota", "Contact provider")

---

### 5. Live Endpoint Validation Log
- Terminal-style scrolling log of real-time validation events
- Format: `[HH:MM:SS] Provider (key-label) — STATUS CODE — Latency — Message`
- Auto-refresh every **60 seconds** or on-demand via **"Run Check"** button

---

### 6. RBAC Workspace UI *(frontend only)*
Role permission table:

| Role    | View | Add | Reveal | Delete | Billing |
|---------|------|-----|--------|--------|---------|
| Owner   | ✅   | ✅  | ✅     | ✅     | ✅      |
| Admin   | ✅   | ✅  | ✅     | ✅     | ❌      |
| Member  | ✅   | ✅  | ❌     | ❌     | ❌      |
| Viewer  | ✅   | ❌  | ❌     | ❌     | ❌      |

- Member avatar grid with role badges

---

### 7. Slack / Discord Alert Config Panel *(UI only)*
- Webhook URL input per channel type (Slack / Discord)
- Toggles: alert on health failure / quota warning / key rotation required
- Preview of alert message format

---

## Tech Stack

| Layer     | Choice                         |
|-----------|--------------------------------|
| Frontend  | React + Vite (localhost:5173)  |
| Styling   | Tailwind CSS                   |
| API Calls | Direct `fetch()` from frontend |
| Storage   | In-memory / sessionStorage only |
| Backend   | None — fully client-side       |

> Keys must **never be sent to any backend**. All validation happens directly from the browser to the provider's official API endpoint.

---

## Real Live Data — Provider Endpoint Map

When a user pastes a real API key and selects a provider, the app makes a **real HTTP call** to the official endpoint. No mocks. No simulations.

| Provider       | Endpoint                                                                 | Auth Header                        |
|----------------|--------------------------------------------------------------------------|------------------------------------|
| OpenAI         | `GET https://api.openai.com/v1/models`                                   | `Authorization: Bearer {key}`      |
| Anthropic      | `POST https://api.anthropic.com/v1/messages` (minimal payload)          | `x-api-key: {key}`                 |
| Gemini         | `GET https://generativelanguage.googleapis.com/v1beta/models?key={key}` | Query param                        |
| Groq           | `GET https://api.groq.com/openai/v1/models`                             | `Authorization: Bearer {key}`      |
| ElevenLabs     | `GET https://api.elevenlabs.io/v1/user`                                  | `xi-api-key: {key}`                |
| SerpApi        | `GET https://serpapi.com/account?api_key={key}`                         | Query param                        |
| Brave Search   | `GET https://api.search.brave.com/res/v1/web/search?q=test`             | `X-Subscription-Token: {key}`      |
| Cohere         | `GET https://api.cohere.ai/v1/models`                                   | `Authorization: Bearer {key}`      |
| Deepgram       | `GET https://api.deepgram.com/v1/projects`                              | `Authorization: Token {key}`       |
| Replicate      | `GET https://api.replicate.com/v1/models`                               | `Authorization: Token {key}`       |
| Hugging Face   | `GET https://huggingface.co/api/whoami-v2`                              | `Authorization: Bearer {key}`      |
| AssemblyAI     | `GET https://api.assemblyai.com/v2/transcript`                          | `Authorization: {key}`             |
| Stability AI   | `GET https://api.stability.ai/v1/user/account`                          | `Authorization: Bearer {key}`      |
| Cloudflare     | `GET https://api.cloudflare.com/client/v4/user`                         | `Authorization: Bearer {key}`      |
| GitHub         | `GET https://api.github.com/user`                                       | `Authorization: Bearer {key}`      |
| Twilio         | Validate via `GET https://api.twilio.com/2010-04-01/Accounts.json`      | Basic Auth (AccountSID + key)      |
| SendGrid       | `GET https://api.sendgrid.com/v3/user/profile`                          | `Authorization: Bearer {key}`      |
| Algolia        | `GET https://{appId}-dsn.algolia.net/1/indexes`                         | `X-Algolia-API-Key: {key}`         |
| PostHog        | `GET https://app.posthog.com/api/users/@me/`                            | `Authorization: Bearer {key}`      |
| Auth0          | Validate via management API token endpoint                              | `Authorization: Bearer {key}`      |
| Hunter.io      | `GET https://api.hunter.io/v2/account?api_key={key}`                   | Query param                        |
| Apify          | `GET https://api.apify.com/v2/users/me?token={key}`                    | Query param                        |

---

## Deliverable

Provide **complete source code** — every component, every file — ready to drop into my existing Vite + React project.

**Output format:**
1. Full file/folder structure first
2. Every file in full (no truncation, no summarizing)
3. React Router route: `/api-key-health` → `FinOpsIntelligence` page component
4. Tailwind classes only (no external CSS files)
5. All provider fetch logic in a single `lib/providers.js` utility file

Do not omit any section. Do not add placeholder comments like `// add logic here`. Every feature listed above must be implemented.
