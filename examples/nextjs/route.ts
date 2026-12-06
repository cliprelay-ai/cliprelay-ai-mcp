import { timingSafeEqual } from "node:crypto";

export const runtime = "nodejs";
export const maxDuration = 60;

// Only trusted server-side callers may spend from this account.
export async function POST(req: Request) {
  const key = process.env.CLIPRELAY_API_KEY?.trim();
  const secret = process.env.CLIPRELAY_PROXY_SECRET;
  if (!key || key === "sk-your-cliprelay-api-key" || !secret || secret.length < 32 || secret === key) {
    return new Response("Proxy unavailable", { status: 503 });
  }
  const expected = Buffer.from(`Bearer ${secret}`);
  const received = Buffer.from(req.headers.get("authorization") ?? "");
  if (received.length !== expected.length || !timingSafeEqual(received, expected)) {
    return new Response("Unauthorized", { status: 401 });
  }

  const body = await req.json().catch(() => null);
  const prompt = body?.prompt;
  if (typeof prompt !== "string" || !prompt.trim() || prompt.length > 4000) {
    return new Response("Expected a prompt of 1–4000 characters", { status: 400 });
  }
  const signal = AbortSignal.timeout(50_000);
  try {
    const response = await fetch("https://cliprelayai.com/v1/chat/completions", {
      method: "POST", cache: "no-store", redirect: "error", signal,
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        model: "gpt-6.2-sol", max_completion_tokens: 1024,
        messages: [{ role: "user", content: prompt }],
      }),
    });
    if (!response.ok) {
      return new Response("Generation failed", { status: response.status === 429 ? 429 : 502 });
    }
    const text = (await response.json()).choices?.[0]?.message?.content;
    if (typeof text !== "string") throw new Error();
    return Response.json({ text }, { headers: { "Cache-Control": "no-store" } });
  } catch {
    return new Response("Upstream unavailable", { status: signal.aborted ? 504 : 502 });
  }
}
