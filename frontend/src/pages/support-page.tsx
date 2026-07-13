import { useState, useRef, useEffect } from "react";
import { Headphones, Send, Bot, User, Sparkles } from "lucide-react";

interface Message {
  role: "user" | "ai";
  text: string;
  timestamp: number;
}

export function SupportPage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "ai", text: "Hi! I'm the FinOps AI Support Assistant. I can help you with cost optimization, API key management, billing questions, and dashboard navigation. What can I help you with?", timestamp: Date.now() },
  ]);
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const aiResponses: Record<string, string> = {
    cost: "To analyze your cloud costs, navigate to the Overview page. You can filter by date range using the controls in the top navigation bar. For detailed breakdowns, visit the Teams or Applications pages.",
    key: "For API key management, visit the API Key Health page. You can add keys, run live health checks, and monitor quotas. All keys are stored locally in your browser and never sent to any server.",
    billing: "Billing data is aggregated from all connected providers. Check the Optimization Center for savings opportunities. You can also set up alerts in the API Key Health page to monitor quota usage.",
    forecast: "Our forecasting engine uses linear regression on your historical spend data. Visit the Forecasts page to see projected costs for the next 3 months with confidence intervals.",
    anomaly: "Anomalies are detected using Z-score analysis on your cost patterns. The Anomalies page shows spikes, drops, and trend changes with severity ratings and recommended actions.",
    help: "I can help with: cost analysis, API key management, billing & quotas, forecasting, anomaly detection, team management, and optimization recommendations. Just ask!",
  };

  function getResponse(text: string): string {
    const lower = text.toLowerCase();
    for (const [keyword, response] of Object.entries(aiResponses)) {
      if (lower.includes(keyword)) return response;
    }
    return "I understand your question. For the most accurate answer, I'd recommend checking our documentation or contacting our team at support@finops.dev. Is there anything else I can help with?";
  }

  function handleSend() {
    if (!input.trim()) return;
    const userMsg: Message = { role: "user", text: input.trim(), timestamp: Date.now() };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setTimeout(() => {
      setMessages((prev) => [...prev, { role: "ai", text: getResponse(userMsg.text), timestamp: Date.now() }]);
    }, 600);
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-semibold uppercase tracking-widest text-blue-600">Support</p>
        <h1 className="mt-1 text-2xl font-extrabold tracking-tight sm:text-3xl">AI Support Assistant</h1>
        <p className="mt-2 text-sm text-slate-500 flex items-center gap-2">
          <span className="inline-flex items-center gap-1 rounded-md bg-purple-100 px-2 py-0.5 text-xs font-semibold text-purple-700 dark:bg-purple-900/40 dark:text-purple-300"><Sparkles className="size-3" />AI Voice</span>
          No human agents — powered by AI
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-950 flex flex-col" style={{ height: "calc(100vh - 280px)", minHeight: 400 }}>
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.map((m, i) => (
            <div key={i} className={`flex gap-3 ${m.role === "user" ? "flex-row-reverse" : ""}`}>
              <div className={`flex size-8 shrink-0 items-center justify-center rounded-full text-white ${m.role === "ai" ? "bg-gradient-to-br from-violet-500 to-purple-600" : "bg-blue-600"}`}>
                {m.role === "ai" ? <Bot className="size-4" /> : <User className="size-4" />}
              </div>
              <div className={`max-w-lg rounded-xl px-4 py-3 text-sm leading-relaxed ${m.role === "ai" ? "bg-slate-50 text-slate-700 dark:bg-slate-900 dark:text-slate-300" : "bg-blue-600 text-white"}`}>
                {m.text}
              </div>
            </div>
          ))}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="border-t border-slate-200 p-4 dark:border-slate-800">
          <form onSubmit={(e) => { e.preventDefault(); handleSend(); }} className="flex gap-2">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about costs, keys, billing, forecasts..."
              className="flex-1 rounded-lg border border-slate-200 bg-white px-4 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-900"
            />
            <button type="submit" className="rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition-colors"><Send className="size-4" /></button>
          </form>
        </div>
      </div>
    </div>
  );
}
