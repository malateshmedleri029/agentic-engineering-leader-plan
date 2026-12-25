// Passes calls on to the Python service. When the reader leaves, the signal ends the call there too.
const BASE = process.env.RULES_API ?? "http://localhost:8020";

async function pass(request: Request, { params }: { params: Promise<{ path: string[] }> }) {
  const { path } = await params;
  const reply = await fetch(`${BASE}/${path.map(encodeURIComponent).join("/")}`, {
    method: request.method,
    headers: { "Content-Type": "application/json" },
    body: request.method === "POST" ? await request.text() : undefined,
    signal: request.signal,
    cache: "no-store",
  });
  return new Response(reply.body, { status: reply.status, headers: { "Content-Type": reply.headers.get("Content-Type") ?? "application/json" } });
}

export { pass as GET, pass as POST };
