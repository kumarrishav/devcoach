// Thin sidecar so the Python backend can use the real @zeroxyz/sdk (TS-only)
// from a subprocess. Search-only, no wallet spend: `client.search()` needs
// no credentials per the SDK docs, so this never touches maxPay/payment at
// all — genuinely calling Zero.xyz's capability index, zero financial risk.
//
// Usage: node search.mjs "<query>"
// Output: JSON array on stdout: [{title, snippet, url, method}, ...]

import { ZeroClient } from "@zeroxyz/sdk";

const query = process.argv[2];
if (!query) {
  console.error("usage: node search.mjs <query>");
  process.exit(1);
}

const client = new ZeroClient();

try {
  const { capabilities } = await client.search(query);
  const results = (capabilities ?? []).slice(0, 5).map((cap) => ({
    title: cap.name ?? cap.id,
    snippet: cap.description ?? "",
    url: cap.url,
    method: cap.method,
  }));
  console.log(JSON.stringify(results));
} catch (err) {
  console.error(JSON.stringify({ error: String(err?.message ?? err) }));
  process.exit(1);
}
