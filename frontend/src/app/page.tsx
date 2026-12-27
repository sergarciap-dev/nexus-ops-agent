"use client";

import { useEffect, useState } from "react";

interface Message {
  role: "user" | "assistant";
  content: string;
}

interface Ticket {
  id: number;
  order_code: string;
  issue_summary: string;
  status: string;
  requires_human_approval: boolean;
}

const API_BASE = `${
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "") ||
  "https://nexus-ops-agent.onrender.com"
}/api/v1`;

const QUICK_PROMPTS = [
  "¿Cuál es el estado de la orden ORD-1001?",
  "¿Cuál es la política de reembolsos y SLA para clientes enterprise?",
  "Solicito un reembolso para la orden ORD-2001 porque el terminal POS no enciende.",
];

export default function NexusOpsDashboard() {
  const [threadId, setThreadId] = useState("nexus-session-01");
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hola, soy NexusOps. Puedo consultar pedidos B2B en tiempo real, revisar políticas y SLA corporativos o escalar solicitudes de reembolso para aprobación humana.",
    },
  ]);
  const [input, setInput] = useState("");
  const [loadingChat, setLoadingChat] = useState(false);

  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loadingTickets, setLoadingTickets] = useState(false);
  const [reviewingId, setReviewingId] = useState<number | null>(null);

  const fetchTickets = async () => {
    setLoadingTickets(true);
    try {
      const res = await fetch(`${API_BASE}/tickets`);
      if (res.ok) {
        const data = await res.json();
        setTickets(data);
      }
    } catch (err) {
      console.error("Error cargando tickets:", err);
    } finally {
      setLoadingTickets(false);
    }
  };

  useEffect(() => {
    fetchTickets();
  }, []);

  const sendMessage = async (textToSend?: string) => {
    const content = (textToSend ?? input).trim();
    if (!content || loadingChat) return;

    setMessages((prev) => [...prev, { role: "user", content }]);
    if (!textToSend) setInput("");
    setLoadingChat(true);

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ thread_id: threadId, message: content }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Error en la respuesta del agente");
      }

      setMessages((prev) => [...prev, { role: "assistant", content: data.reply }]);
      await fetchTickets();
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : "Error de conexión con el backend";
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `⚠️ Error: ${errorMessage}` },
      ]);
    } finally {
      setLoadingChat(false);
    }
  };

  const handleReview = async (ticketId: number, decision: "approved" | "rejected") => {
    setReviewingId(ticketId);
    try {
      const res = await fetch(`${API_BASE}/tickets/${ticketId}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          decision,
          reviewer_note:
            decision === "approved"
              ? "Aprobado desde Consola Operativa NexusOps"
              : "Rechazado desde Consola Operativa NexusOps",
        }),
      });
      if (res.ok) {
        await fetchTickets();
      }
    } catch (err) {
      console.error("Error revisando ticket:", err);
    } finally {
      setReviewingId(null);
    }
  };

  const resetSession = () => {
    const newId = `nexus-session-${Math.floor(100 + Math.random() * 900)}`;
    setThreadId(newId);
    setMessages([
      {
        role: "assistant",
        content: `Nueva sesión iniciada (${newId}). ¿En qué operación B2B te ayudo hoy?`,
      },
    ]);
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "pending_approval":
        return "bg-amber-500/15 text-amber-300 border-amber-500/30";
      case "approved":
        return "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
      case "rejected":
        return "bg-rose-500/15 text-rose-300 border-rose-500/30";
      default:
        return "bg-sky-500/15 text-sky-300 border-sky-500/30";
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur px-6 py-4 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="h-9 w-9 rounded-lg bg-indigo-600 flex items-center justify-center font-bold text-white shadow-lg shadow-indigo-500/20">
            N
          </div>
          <div>
            <h1 className="text-lg font-semibold tracking-tight">NexusOps AI Agent</h1>
            <p className="text-xs text-slate-400">
              B2B Autonomous Operations · LangGraph + RAG (pgvector) + Human-in-the-Loop
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 text-xs">
          <span className="px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700 text-slate-300 font-mono">
            thread: {threadId}
          </span>
          <button
            onClick={resetSession}
            className="px-3 py-1.5 rounded-md bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 transition cursor-pointer"
          >
            Nueva sesión
          </button>
        </div>
      </header>

      {/* Main Grid */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Columna Izquierda: Chat con el Agente */}
        <section className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-xl flex flex-col h-[78vh] overflow-hidden shadow-xl">
          <div className="px-5 py-3.5 border-b border-slate-800 flex items-center justify-between">
            <span className="text-sm font-medium text-slate-200">Consola Conversacional</span>
            <span className="flex items-center gap-1.5 text-xs text-emerald-400">
              <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
              Agente Activo
            </span>
          </div>

          {/* Historial de Mensajes */}
          <div className="flex-1 overflow-y-auto p-5 space-y-4">
            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                <div
                  className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
                    msg.role === "user"
                      ? "bg-indigo-600 text-white rounded-br-sm"
                      : "bg-slate-800/90 text-slate-100 border border-slate-700/80 rounded-bl-sm"
                  }`}
                >
                  {msg.content}
                </div>
              </div>
            ))}

            {loadingChat && (
              <div className="flex justify-start">
                <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl rounded-bl-sm px-4 py-3 text-xs text-slate-400">
                  Consultando base de datos y políticas...
                </div>
              </div>
            )}
          </div>

          {/* Prompts rápidos */}
          <div className="px-5 py-2.5 border-t border-slate-800/80 bg-slate-900/60 flex flex-wrap gap-2">
            {QUICK_PROMPTS.map((prompt, i) => (
              <button
                key={i}
                onClick={() => sendMessage(prompt)}
                disabled={loadingChat}
                className="text-xs px-2.5 py-1 rounded-full bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition truncate max-w-full cursor-pointer disabled:opacity-50"
              >
                {prompt}
              </button>
            ))}
          </div>

          {/* Input de texto */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="p-4 border-t border-slate-800 bg-slate-900 flex gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Consulta una orden (ej: ORD-1001), políticas SLA o solicita un reembolso..."
              className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-4 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500"
            />
            <button
              type="submit"
              disabled={loadingChat || !input.trim()}
              className="px-5 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-sm font-medium text-white transition cursor-pointer"
            >
              Enviar
            </button>
          </form>
        </section>

        {/* Columna Derecha: Bandeja Human-in-the-Loop */}
        <section className="lg:col-span-5 bg-slate-900 border border-slate-800 rounded-xl flex flex-col h-[78vh] overflow-hidden shadow-xl">
          <div className="px-5 py-3.5 border-b border-slate-800 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-medium text-slate-200">
                Supervisión Human-in-the-Loop
              </h2>
              <p className="text-xs text-slate-400">Tickets y aprobaciones de reembolso</p>
            </div>
            <button
              onClick={fetchTickets}
              disabled={loadingTickets}
              className="text-xs px-2.5 py-1 rounded-md bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-300 transition cursor-pointer"
            >
              {loadingTickets ? "Cargando..." : "Actualizar"}
            </button>
          </div>

          <div className="flex-1 overflow-y-auto p-5 space-y-3">
            {tickets.length === 0 ? (
              <div className="text-center text-sm text-slate-500 py-12">
                No hay tickets registrados aún. Prueba solicitar un reembolso en el chat.
              </div>
            ) : (
              tickets.map((ticket) => (
                <div
                  key={ticket.id}
                  className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-3"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-mono font-semibold text-indigo-400">
                      Ticket #{ticket.id} · {ticket.order_code}
                    </span>
                    <span
                      className={`text-[11px] px-2.5 py-0.5 rounded-full border font-medium ${getStatusBadge(
                        ticket.status
                      )}`}
                    >
                      {ticket.status}
                    </span>
                  </div>

                  <p className="text-xs text-slate-300 leading-relaxed">{ticket.issue_summary}</p>

                  {ticket.requires_human_approval && ticket.status === "pending_approval" && (
                    <div className="pt-1 flex gap-2">
                      <button
                        onClick={() => handleReview(ticket.id, "approved")}
                        disabled={reviewingId === ticket.id}
                        className="flex-1 py-1.5 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-xs font-medium text-white transition cursor-pointer disabled:opacity-50"
                      >
                        Aprobar Reembolso
                      </button>
                      <button
                        onClick={() => handleReview(ticket.id, "rejected")}
                        disabled={reviewingId === ticket.id}
                        className="flex-1 py-1.5 px-3 rounded-lg bg-rose-600/80 hover:bg-rose-600 text-xs font-medium text-white transition cursor-pointer disabled:opacity-50"
                      >
                        Rechazar
                      </button>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </section>
      </main>
    </div>
  );
}
