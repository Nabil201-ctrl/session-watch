import { spawn } from "child_process";
import * as path from "path";

export interface Finding {
  user_id: string;
  kind: string;
  severity: string;
  detail: string;
}

export interface AnalyzeResult {
  events: number;
  findings: Finding[];
}

const ENGINE = path.resolve(__dirname, "..", "engine", "cli.py");

export function analyzeLogins(events: unknown): Promise<AnalyzeResult> {
  return new Promise((resolve, reject) => {
    const child = spawn("python3", [ENGINE], { stdio: ["pipe", "pipe", "pipe"] });
    let out = "";
    let err = "";
    child.stdout.on("data", (c) => (out += c.toString()));
    child.stderr.on("data", (c) => (err += c.toString()));
    child.on("close", (code) => {
      if (code !== 0) return reject(new Error(err || `engine exit ${code}`));
      try {
        resolve(JSON.parse(out));
      } catch {
        reject(new Error("bad engine json"));
      }
    });
    child.stdin.write(JSON.stringify(events));
    child.stdin.end();
  });
}
