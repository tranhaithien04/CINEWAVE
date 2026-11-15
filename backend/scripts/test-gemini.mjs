import "dotenv/config";
import { generateContent, extractText } from "../src/services/gemini.service.ts";

const started = Date.now();
const parts = await generateContent({
  systemInstruction: "Reply briefly.",
  contents: [{ role: "user", parts: [{ text: "Chỉ trả lời đúng 1 từ: OK" }] }],
});
console.log(JSON.stringify({ ms: Date.now() - started, model: process.env.GEMINI_MODEL, text: extractText(parts) }));
process.exit(0);
