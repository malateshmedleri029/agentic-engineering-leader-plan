"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { type Rule, readEvents } from "./events";
import { RuleCard } from "./rule-card";

export default function Page() {
  const [rules, setRules] = useState<Rule[]>([]);
  const [progress, setProgress] = useState<Record<string, number>>({});
  const [reviewer, setReviewer] = useState("");
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [status, setStatus] = useState("");
  const running = useRef<AbortController | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    const reply = await (await fetch("/api/rules")).json();
    setRules(reply.rules);
    setProgress(reply.progress);
  }, []);
  useEffect(() => {
    // The first load comes from the server, so it belongs in an effect.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  async function explain() {
    const control = new AbortController();
    running.current = control;
    setBusy(true);
    try {
      for await (const event of readEvents("/api/explain", control.signal)) {
        if (event.type === "step") setStatus(event.text);
        else if (event.type === "evidence") setNotes((old) => ({ ...old, [event.rule]: event.text }));
        else if (event.type === "error") setStatus(`Something went wrong: ${event.text}`);
        else setStatus("Done.");
      }
    } catch (error) {
      setStatus(control.signal.aborted ? "Stopped. No more model calls." : String(error));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-10 text-lg">
      <h1 className="text-3xl font-bold">Rules found in the old system</h1>
      <p className="mt-2">{progress.proven ?? 0} proven, {progress.waiting ?? 0} waiting, {progress.disputed ?? 0} disputed</p>
      <label className="mt-6 block">Your name
        <input className="ml-3 rounded border px-3 py-2" value={reviewer} onChange={(e) => setReviewer(e.target.value)} />
      </label>
      <div className="mt-6 flex items-center gap-4">
        {busy
          ? <button className="rounded bg-red-700 px-5 py-2 text-white" onClick={() => running.current?.abort()}>Stop</button>
          : <button className="rounded bg-blue-700 px-5 py-2 text-white" onClick={explain}>Explain the rules</button>}
        <p role="status">{status}</p>
      </div>
      {rules.map((rule) => <RuleCard key={rule.id} rule={rule} note={notes[rule.id]} reviewer={reviewer} onSaved={load} />)}
    </main>
  );
}
