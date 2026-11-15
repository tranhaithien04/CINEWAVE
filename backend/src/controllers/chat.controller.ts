import type { Request, Response } from "express";

import { DomainError } from "../models/errors.js";
import * as chatService from "../services/chat.service.js";

function parseContext(raw: unknown): chatService.ChatContext {
  const context: chatService.ChatContext = {};
  if (!raw || typeof raw !== "object") return context;
  const obj = raw as Record<string, unknown>;
  if (typeof obj.lastMovieSlug === "string") {
    context.lastMovieSlug = obj.lastMovieSlug.slice(0, 120);
  }
  if (typeof obj.lastIntent === "string") {
    context.lastIntent = obj.lastIntent.slice(0, 60);
  }
  return context;
}

function parseHistory(raw: unknown): chatService.ChatHistoryItem[] {
  if (!Array.isArray(raw)) return [];
  const items: chatService.ChatHistoryItem[] = [];
  for (const entry of raw.slice(-8)) {
    if (!entry || typeof entry !== "object") continue;
    const role = (entry as { role?: string }).role;
    const content = (entry as { content?: string }).content;
    if ((role === "user" || role === "assistant") && typeof content === "string" && content.trim()) {
      items.push({ role, content: content.slice(0, 1200) });
    }
  }
  return items;
}

export async function ask(req: Request, res: Response) {
  const message = typeof req.body?.message === "string" ? req.body.message : "";
  if (!message.trim()) {
    throw new DomainError("VALIDATION_ERROR", "Vui lòng nhập câu hỏi", 400);
  }
  const context = parseContext(req.body?.context);
  const history = parseHistory(req.body?.history);
  const reply = await chatService.chat(message, context, history);
  res.json(reply);
}
