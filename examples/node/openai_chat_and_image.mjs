import OpenAI from "openai";
import { writeFile } from "node:fs/promises";

const apiKey = process.env.CLIPRELAY_API_KEY?.trim();
if (!apiKey || apiKey === "sk-your-cliprelay-api-key") {
  throw new Error("Set CLIPRELAY_API_KEY.");
}
const client = new OpenAI({
  apiKey, baseURL: "https://cliprelayai.com/v1", maxRetries: 0, timeout: 300_000,
});

let stage = "Chat";
try {
  const product = process.argv[2] || "a blue ceramic coffee mug";
  const chat = await client.chat.completions.create({
    model: "gpt-6.2-sol",
    messages: [{ role: "user", content: `Write a one-line product caption for ${product}.` }],
  });
  const caption = chat.choices[0]?.message.content;
  if (!caption) throw new Error();
  console.log(caption);

  stage = "Image generation";
  const result = await client.images.generate({
    model: "seedream-5.5", prompt: `Studio photo of ${product} on white. No text.`,
    size: "1024x1024", resolution: "1K", n: 1, response_format: "url",
  });
  stage = "Saving image";
  const item = result.data[0];
  let bytes;
  if (item.b64_json) {
    bytes = Buffer.from(item.b64_json, "base64");
  } else {
    const url = new URL(item.url, "https://cliprelayai.com");
    if (!item.url || url.protocol !== "https:") throw new Error();
    const media = await fetch(url, { signal: AbortSignal.timeout(90_000) });
    if (!media.ok) throw new Error();
    bytes = Buffer.from(await media.arrayBuffer());
  }
  const ext = bytes.readUInt32BE(0) === 0x89504e47 ? "png"
    : bytes.readUInt16BE(0) === 0xffd8 ? "jpg"
    : bytes.toString("ascii", 8, 12) === "WEBP" ? "webp" : null;
  if (!ext) throw new Error();
  const file = `product-${Date.now()}.${ext}`;
  await writeFile(file, bytes, { flag: "wx" });
  console.log(`Saved ${file}`);
} catch (error) {
  console.error(stage, "failed", error.status ?? "", "Check request history before retrying.");
  process.exitCode = 1;
}
