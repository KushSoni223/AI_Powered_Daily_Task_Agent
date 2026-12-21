"use client";

import { FormEvent, useState } from "react";
import { AlertCircle, Bot, Send, Sparkles, Wrench } from "lucide-react";
import {
  chatWithAssistant,
  AIChatMessage,
} from "@/src/features/ai/assistant.service";

export default function AIAssistantPage() {
  const [message, setMessage] = useState("");
  const [history, setHistory] = useState<AIChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const trimmed = message.trim();
    if (!trimmed) return;

    setError("");
    setIsLoading(true);

    try {
      const response = await chatWithAssistant({
        message: trimmed,
        conversation_history: history,
      });

      setHistory((current) => [
        ...current,
        { role: "user", content: trimmed },
        { role: "assistant", content: response.answer },
      ]);
      setMessage("");
    } catch (err) {
      setError(
        err && typeof err === "object" && "response" in err
          ? "The AI assistant could not complete your request."
          : "Unable to reach the AI assistant."
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6">
      <div className="flex items-start gap-3">
        <div className="rounded-xl bg-purple-100 p-3">
          <Bot className="h-7 w-7 text-purple-700" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-slate-900">AI Assistant</h1>
          <p className="mt-1 text-sm text-slate-500">
            Ask for planning help, task breakdowns, deadlines, and productivity guidance.
          </p>
        </div>
      </div>

      <section className="flex min-h-[520px] flex-col rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex-1 space-y-5 overflow-y-auto p-5">
          {history.length === 0 ? (
            <div className="mx-auto max-w-xl py-16 text-center">
              <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-blue-50">
                <Sparkles className="h-7 w-7 text-blue-600" />
              </div>
              <h2 className="mt-4 font-semibold text-slate-900">
                What would you like to accomplish?
              </h2>
              <p className="mt-2 text-sm text-slate-500">
                Try asking for today&apos;s priorities or to break down a complex task.
              </p>
            </div>
          ) : (
            history.map((item, index) => (
              <div
                key={`${item.role}-${index}`}
                className={`flex ${item.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-6 ${
                    item.role === "user"
                      ? "bg-blue-600 text-white"
                      : "bg-slate-100 text-slate-800"
                  }`}
                >
                  {item.content}
                </div>
              </div>
            ))
          )}

          {isLoading && (
            <div className="flex justify-start">
              <div className="flex items-center gap-2 rounded-2xl bg-slate-100 px-4 py-3 text-sm text-slate-500">
                <Wrench className="h-4 w-4 animate-pulse" />
                Thinking...
              </div>
            </div>
          )}
        </div>

        {error && (
          <div className="mx-5 mb-3 flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="border-t border-slate-200 p-4">
          <div className="flex gap-3">
            <textarea
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              rows={2}
              maxLength={5000}
              placeholder="Ask the AI assistant..."
              className="min-h-12 flex-1 resize-none rounded-lg border border-slate-300 px-4 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
            <button
              type="submit"
              disabled={isLoading || !message.trim()}
              className="inline-flex h-12 items-center justify-center gap-2 self-end rounded-lg bg-blue-600 px-4 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Send className="h-4 w-4" />
              <span className="hidden sm:inline">Send</span>
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
