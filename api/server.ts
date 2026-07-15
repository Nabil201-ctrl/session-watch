import * as http from "http";
import { analyzeLogins } from "./bridge";

const PORT = Number(process.env.PORT || 3855);

async function body(req: http.IncomingMessage): Promise<string> {
  const chunks: Buffer[] = [];
  for await (const c of req) chunks.push(c as Buffer);
  return Buffer.concat(chunks).toString("utf8");
}

http
  .createServer(async (req, res) => {
    if (req.method === "GET" && req.url === "/health") {
      res.writeHead(200, { "Content-Type": "application/json" });
      res.end(JSON.stringify({ ok: true, service: "session-watch" }));
      return;
    }

    if (req.method === "POST" && req.url === "/analyze") {
      try {
        const payload = JSON.parse(await body(req));
        const events = payload.events || payload;
        const result = await analyzeLogins(events);
        res.writeHead(200, { "Content-Type": "application/json" });
        res.end(JSON.stringify(result));
      } catch (e) {
        res.writeHead(500, { "Content-Type": "application/json" });
        res.end(JSON.stringify({ error: (e as Error).message }));
      }
      return;
    }

    res.writeHead(404, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "GET /health | POST /analyze" }));
  })
  .listen(PORT, () => console.log(`session-watch on :${PORT}`));
