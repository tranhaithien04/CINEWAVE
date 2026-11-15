import { DomainError } from "../models/errors.js";

const GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta";

/** Model ưu tiên cho demo đồ án: lite = nhanh, ít bị quá tải hơn bản flash “mới”. */
const DEMO_FALLBACK_MODELS = [
  "gemini-3.5-flash-lite",
  "gemini-3.1-flash-lite",
  "gemini-2.5-flash-lite",
  "gemini-flash-lite-latest",
] as const;

export type GeminiPart =
  | { text: string }
  | { functionCall: { name: string; args?: Record<string, unknown> } }
  | { functionResponse: { name: string; response: Record<string, unknown> } };

export type GeminiContent = {
  role: "user" | "model";
  parts: GeminiPart[];
};

export type GeminiFunctionDeclaration = {
  name: string;
  description: string;
  parameters: Record<string, unknown>;
};

type GeminiCandidate = {
  content?: { role?: string; parts?: GeminiPart[] };
  finishReason?: string;
};

type GeminiGenerateResponse = {
  candidates?: GeminiCandidate[];
  error?: { message?: string; status?: string; code?: number };
};

function apiKey() {
  const key = process.env.GEMINI_API_KEY?.trim();
  if (!key) {
    throw new DomainError(
      "VALIDATION_ERROR",
      "Chưa cấu hình GEMINI_API_KEY. Thêm key vào backend/.env để bật agent chatbot.",
      503,
    );
  }
  return key;
}

function primaryModel() {
  return (process.env.GEMINI_MODEL?.trim() || "gemini-3.5-flash-lite").replace(/^models\//, "");
}

function modelCandidates() {
  const primary = primaryModel();
  return [primary, ...DEMO_FALLBACK_MODELS.filter((item) => item !== primary)];
}

function sleep(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function isRetryableStatus(status: number) {
  return status === 429 || status === 503 || status === 500;
}

function isCapacityError(message: string) {
  const lower = message.toLowerCase();
  return (
    lower.includes("high demand") ||
    lower.includes("overloaded") ||
    lower.includes("capacity") ||
    lower.includes("unavailable") ||
    lower.includes("resource_exhausted") ||
    lower.includes("quota")
  );
}

async function callGeminiOnce(model: string, body: Record<string, unknown>) {
  const key = apiKey();
  const url = `${GEMINI_BASE}/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(key)}`;
  let res: Response;
  try {
    res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new DomainError("VALIDATION_ERROR", "Không kết nối được Gemini API. Kiểm tra mạng rồi thử lại.", 502);
  }

  const data = (await res.json().catch(() => ({}))) as GeminiGenerateResponse;
  return { res, data, model };
}

export async function generateContent(input: {
  systemInstruction: string;
  contents: GeminiContent[];
  tools?: GeminiFunctionDeclaration[];
  temperature?: number;
}): Promise<GeminiPart[]> {
  const body: Record<string, unknown> = {
    systemInstruction: { parts: [{ text: input.systemInstruction }] },
    contents: input.contents,
    generationConfig: {
      temperature: input.temperature ?? 0.3,
      maxOutputTokens: 1024,
    },
  };

  if (input.tools?.length) {
    body.tools = [{ functionDeclarations: input.tools }];
    body.toolConfig = { functionCallingConfig: { mode: "AUTO" } };
  }

  let lastMessage = "Gemini không trả lời được";
  const models = modelCandidates();

  for (const model of models) {
    for (let attempt = 0; attempt < 2; attempt++) {
      const { res, data } = await callGeminiOnce(model, body);
      if (res.ok) {
        const parts = data.candidates?.[0]?.content?.parts;
        if (!parts?.length) {
          lastMessage = "Gemini không trả lời được. Thử diễn đạt lại câu hỏi.";
          break;
        }
        if (model !== primaryModel()) {
          console.warn(`[gemini] fallback sang ${model}`);
        }
        return parts;
      }

      const message = data.error?.message || `Gemini HTTP ${res.status}`;
      lastMessage = message;

      if (res.status === 401 || res.status === 403) {
        throw new DomainError("VALIDATION_ERROR", "GEMINI_API_KEY không hợp lệ hoặc bị chặn.", 503);
      }

      if (isRetryableStatus(res.status) || isCapacityError(message)) {
        // Thử lại cùng model 1 lần, rồi chuyển fallback
        if (attempt === 0) {
          await sleep(600 + attempt * 400);
          continue;
        }
        console.warn(`[gemini] ${model} quá tải/hạn mức → thử model khác`);
        break;
      }

      // Lỗi model không tồn tại / không hỗ trợ → fallback ngay
      if (res.status === 404 || /not found|not supported|no longer/i.test(message)) {
        console.warn(`[gemini] ${model} không dùng được → fallback`);
        break;
      }

      throw new DomainError("VALIDATION_ERROR", message, 502);
    }
  }

  if (isCapacityError(lastMessage) || /high demand|429/i.test(lastMessage)) {
    throw new DomainError(
      "VALIDATION_ERROR",
      "Gemini đang quá tải / hết hạn mức free tier. Đợi 1–2 phút hoặc đổi GEMINI_MODEL=gemini-3.5-flash-lite.",
      429,
    );
  }

  throw new DomainError("VALIDATION_ERROR", lastMessage, 502);
}

export function extractText(parts: GeminiPart[]) {
  return parts
    .map((part) => ("text" in part ? part.text : ""))
    .filter(Boolean)
    .join("\n")
    .trim();
}

export function extractFunctionCalls(parts: GeminiPart[]) {
  return parts
    .filter((part): part is { functionCall: { name: string; args?: Record<string, unknown> } } => "functionCall" in part)
    .map((part) => ({
      name: part.functionCall.name,
      args: (part.functionCall.args ?? {}) as Record<string, unknown>,
    }));
}
