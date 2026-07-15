import * as fs from "fs";
import * as path from "path";
import { analyzeLogins } from "./bridge";

const file =
  process.argv[2] ||
  path.join(__dirname, "..", "sample_data", "logins.json");

const events = JSON.parse(fs.readFileSync(file, "utf8"));

analyzeLogins(events)
  .then((r) => {
    console.log(`events=${r.events} findings=${r.findings.length}\n`);
    for (const f of r.findings) {
      console.log(`[${f.severity}] ${f.user_id} :: ${f.kind}`);
      console.log(`  ${f.detail}\n`);
    }
  })
  .catch((e) => {
    console.error(e.message);
    process.exit(1);
  });
