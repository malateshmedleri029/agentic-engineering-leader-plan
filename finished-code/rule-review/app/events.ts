export type Example = { change: Record<string, unknown>; expect: Record<string, unknown> };
export type Rule = {
  id: string; words: string; examples: Example[]; passed: number; reviewer: string; reason: string;
  state: "waiting" | "accepted" | "edited" | "rejected";
};

// Every message that the server can send. TypeScript complains if we forget one.
export type Event =
  | { type: "step"; text: string }
  | { type: "evidence"; rule: string; text: string; passed: number; of: number }
  | { type: "error"; text: string }
  | { type: "done" };

export async function* readEvents(url: string, signal: AbortSignal): AsyncGenerator<Event> {
  const reply = await fetch(url, { signal });
  if (!reply.ok || !reply.body) throw new Error(`The server answered ${reply.status}`);
  const reader = reply.body.pipeThrough(new TextDecoderStream()).getReader();
  let rest = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) return;
    const lines = (rest + value).split("\n");
    rest = lines.pop() ?? "";
    for (const line of lines) if (line) yield JSON.parse(line) as Event;
  }
}
