// Self-hosted profile view counter (Cloudflare Worker + D1, free plan).
// Bind a D1 database to this Worker with the variable name DB.
export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== "/views.svg") return new Response("Not found", { status: 404 });
    await env.DB.prepare("CREATE TABLE IF NOT EXISTS hits (id INTEGER PRIMARY KEY, n INTEGER NOT NULL)").run();
    const row = await env.DB.prepare(
      "INSERT INTO hits (id, n) VALUES (1, 1) ON CONFLICT(id) DO UPDATE SET n = n + 1 RETURNING n"
    ).first();
    const n = String(row.n).padStart(6, "0");
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 34" width="900" height="34">
<rect width="900" height="34" fill="#0c0e12"/>
<text x="16" y="22" font-family="DejaVu Sans Mono,Consolas,Menlo,monospace" font-size="14" fill="#687080">profile_views : <tspan fill="#eef0f4">${n}</tspan></text></svg>`;
    return new Response(svg, {
      headers: { "content-type": "image/svg+xml", "cache-control": "no-cache, no-store, max-age=0, must-revalidate" },
    });
  },
};
