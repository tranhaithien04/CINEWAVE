"use client";

import { Bot, Loader2, MessageCircle, Send, Ticket, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState, type FormEvent } from "react";

import { askChatbot, type ChatContext, type ChatHistoryItem, type ChatReply } from "@/api/chat";
import { Button } from "@/components/ui/button";
import { formatDayShort, formatTime } from "@/utils/datetime";
import { formatVnd } from "@/data/mock-catalog";
import { cn } from "@/utils/cn";
import { ApiError } from "@/api/client";

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  payload?: ChatReply;
};

const WELCOME: ChatMessage = {
  id: "welcome",
  role: "assistant",
  text: "Xin chào! Mình là CineWave Agent. Hỏi suất chiếu linh hoạt, diễn viên, thời lượng, phim đang/sắp chiếu, hoặc chủ đề phim — mình tra catalog thật và dẫn bạn đặt vé.",
  payload: {
    reply: "",
    intent: "greeting",
    links: [],
    showtimes: [],
    movies: [],
    quickReplies: ["8h có suất nào?", "Phim đang chiếu", "Diễn viên của phim?", "Phim tình cảm"],
    context: {},
  },
};

function shouldHide(pathname: string) {
  return pathname.startsWith("/admin") || pathname.startsWith("/staff") || pathname.startsWith("/gate");
}

export function ChatbotWidget() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([WELCOME]);
  const [context, setContext] = useState<ChatContext>({});
  const listRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!open) return;
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, open, pending]);

  useEffect(() => {
    if (open) {
      const timer = window.setTimeout(() => inputRef.current?.focus(), 120);
      return () => window.clearTimeout(timer);
    }
  }, [open]);

  if (shouldHide(pathname)) return null;

  async function send(text: string) {
    const message = text.trim();
    if (!message || pending) return;
    setInput("");
    const history: ChatHistoryItem[] = messages
      .filter((item) => item.id !== "welcome")
      .slice(-8)
      .map((item) => ({ role: item.role, content: item.text }));
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: "user", text: message }]);
    setPending(true);
    try {
      const reply = await askChatbot(message, context, history);
      setContext(reply.context ?? {});
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          text: reply.reply,
          payload: reply,
        },
      ]);
    } catch (error) {
      const fallback =
        error instanceof ApiError
          ? error.message
          : "Xin lỗi, mình chưa trả lời được lúc này. Bạn thử lại sau hoặc mở trang Phim nhé.";
      setMessages((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          role: "assistant",
          text: fallback,
        },
      ]);
    } finally {
      setPending(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    void send(input);
  }

  return (
    <div className={cn("pointer-events-none fixed bottom-[max(0.75rem,env(safe-area-inset-bottom))] right-3 z-40 flex flex-col items-end gap-3 sm:bottom-6 sm:right-6", /^\/showtimes\/[^/]+\/seats\/?$/.test(pathname ?? "") && "max-md:bottom-[calc(7rem+env(safe-area-inset-bottom))]")}>
      {open ? (
        <div
          data-lenis-prevent
          className="pointer-events-auto flex h-[min(34rem,calc(100dvh-6rem))] w-[min(24rem,calc(100vw-1.5rem))] flex-col overflow-hidden rounded-2xl border border-white/10 bg-[#0a0c16]/95 shadow-2xl shadow-cyan-950/40 backdrop-blur-xl"
        >
          <div className="flex items-center justify-between gap-3 border-b border-white/10 bg-gradient-to-r from-cyan-500/15 to-blue-600/10 px-4 py-3">
            <div className="flex min-w-0 items-center gap-2.5">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-cyan-500/20 text-cyan-300 ring-1 ring-cyan-400/30">
                <Bot className="h-4 w-4" strokeWidth={1.75} />
              </span>
              <div className="min-w-0">
                <p className="truncate font-display text-sm font-bold text-white">CineWave Agent</p>
                <p className="truncate text-[11px] text-gray-400">Gemini · suất chiếu · đặt vé</p>
              </div>
            </div>
            <Button
              type="button"
              size="icon"
              variant="ghost"
              className="h-8 w-8 shrink-0 text-gray-400 hover:text-white"
              onClick={() => setOpen(false)}
              aria-label="Đóng chat"
            >
              <X className="h-4 w-4" />
            </Button>
          </div>

          <div ref={listRef} className="flex-1 space-y-3 overflow-y-auto px-3 py-3">
            {messages.map((msg) => (
              <div key={msg.id} className={cn("flex", msg.role === "user" ? "justify-end" : "justify-start")}>
                <div
                  className={cn(
                    "max-w-[92%] rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed",
                    msg.role === "user"
                      ? "bg-gradient-to-br from-cyan-500 to-blue-600 text-white shadow-md shadow-cyan-500/20"
                      : "border border-white/10 bg-cinema-900/80 text-gray-200",
                  )}
                >
                  <p className="whitespace-pre-wrap">{msg.text}</p>

                  {msg.payload?.showtimes && msg.payload.showtimes.length > 0 ? (
                    <div className="mt-2.5 space-y-1.5">
                      {msg.payload.showtimes.slice(0, 5).map((show) => (
                        <Link
                          key={show.id}
                          href={show.bookingHref}
                          onClick={() => setOpen(false)}
                          className="flex items-start gap-2 rounded-xl border border-cyan-400/20 bg-cyan-500/5 px-2.5 py-2 transition hover:border-cyan-400/40 hover:bg-cyan-500/10"
                        >
                          <Ticket className="mt-0.5 h-3.5 w-3.5 shrink-0 text-cyan-400" strokeWidth={1.75} />
                          <div className="min-w-0 flex-1">
                            <p className="truncate text-xs font-semibold text-white">{show.movieTitle}</p>
                            <p className="text-[11px] text-gray-400">
                              {formatTime(show.startsAt)} · {formatDayShort(show.startsAt)} · {show.cinema}
                            </p>
                            <p className="text-[11px] text-cyan-300/90">{formatVnd(show.priceBase)} · Đặt vé</p>
                          </div>
                        </Link>
                      ))}
                    </div>
                  ) : null}

                  {msg.payload?.movies && msg.payload.movies.length > 0 && !msg.payload.showtimes?.length ? (
                    <div className="mt-2.5 flex flex-wrap gap-1.5">
                      {msg.payload.movies.slice(0, 4).map((movie) => (
                        <Link
                          key={movie.slug}
                          href={movie.href}
                          onClick={() => setOpen(false)}
                          className="rounded-lg border border-white/10 bg-white/5 px-2 py-1 text-[11px] text-cyan-200 hover:border-cyan-400/40 hover:text-white"
                        >
                          {movie.title}
                        </Link>
                      ))}
                    </div>
                  ) : null}

                  {msg.payload?.links && msg.payload.links.length > 0 ? (
                    <div className="mt-2.5 flex flex-wrap gap-1.5">
                      {msg.payload.links.slice(0, 4).map((link) => (
                        <Link
                          key={`${link.href}-${link.label}`}
                          href={link.href}
                          onClick={() => setOpen(false)}
                          className={cn(
                            "rounded-lg px-2.5 py-1 text-[11px] font-semibold transition",
                            link.kind === "booking"
                              ? "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow shadow-cyan-500/20"
                              : "border border-white/15 bg-white/5 text-gray-200 hover:border-cyan-400/40 hover:text-white",
                          )}
                        >
                          {link.label}
                        </Link>
                      ))}
                    </div>
                  ) : null}

                  {msg.payload?.quickReplies && msg.payload.quickReplies.length > 0 ? (
                    <div className="mt-2.5 flex flex-wrap gap-1.5">
                      {msg.payload.quickReplies.slice(0, 4).map((hint) => (
                        <button
                          key={hint}
                          type="button"
                          disabled={pending}
                          onClick={() => void send(hint)}
                          className="rounded-full border border-white/10 bg-black/20 px-2.5 py-1 text-[11px] text-gray-300 transition hover:border-cyan-400/40 hover:text-cyan-200 disabled:opacity-50"
                        >
                          {hint}
                        </button>
                      ))}
                    </div>
                  ) : null}
                </div>
              </div>
            ))}

            {pending ? (
              <div className="flex justify-start">
                <div className="inline-flex items-center gap-2 rounded-2xl border border-white/10 bg-cinema-900/80 px-3.5 py-2.5 text-xs text-gray-400">
                  <Loader2 className="h-3.5 w-3.5 animate-spin text-cyan-400" />
                  Agent đang suy nghĩ…
                </div>
              </div>
            ) : null}
          </div>

          <form onSubmit={onSubmit} className="border-t border-white/10 bg-black/20 p-3">
            <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-cinema-900/70 px-2.5 py-1.5 focus-within:border-cyan-400/40">
              <input
                ref={inputRef}
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Hỏi suất chiếu, thể loại, đặt vé…"
                className="h-9 min-w-0 flex-1 bg-transparent text-sm text-gray-100 outline-none placeholder:text-gray-500"
                disabled={pending}
                maxLength={500}
              />
              <Button type="submit" size="icon" className="h-8 w-8 shrink-0" disabled={pending || !input.trim()}>
                <Send className="h-3.5 w-3.5" />
              </Button>
            </div>
          </form>
        </div>
      ) : null}

      <Button
        type="button"
        onClick={() => setOpen((value) => !value)}
        className="pointer-events-auto h-12 w-12 gap-2 rounded-full px-0 sm:w-auto sm:px-4 shadow-lg shadow-cyan-500/30"
        aria-label={open ? "Đóng trợ lý" : "Mở trợ lý đặt vé"}
      >
        {open ? <X className="h-4 w-4" /> : <MessageCircle className="h-4 w-4" />}
        <span className="hidden text-sm font-semibold sm:inline">{open ? "Đóng" : "Hỏi suất chiếu"}</span>
      </Button>
    </div>
  );
}
