"use client";
import { useState } from "react";
import type { Rule } from "./events";

type Props = { rule: Rule; note?: string; reviewer: string; onSaved: () => Promise<void> };

export function RuleCard({ rule, note, reviewer, onSaved }: Props) {
  const [words, setWords] = useState(rule.words);
  const [reason, setReason] = useState("");
  const [problem, setProblem] = useState("");

  async function decide(state: string) {
    const reply = await fetch(`/api/rules/${rule.id}`, { method: "POST", body: JSON.stringify({ state, reviewer, reason, words: state === "edited" ? words : "" }) });
    if (!reply.ok) return setProblem((await reply.json()).detail);
    setProblem("");
    await onSaved();
  }

  return (
    <section className="mt-8 border-t pt-6" aria-label={`Rule ${rule.id}`}>
      <h2 className="text-xl font-semibold">{rule.words}</h2>
      <p>Tested: {rule.passed} of {rule.examples.length} examples match the old system.</p>
      <ul className="my-3 text-base">
        {rule.examples.map((e, i) => (
          <li key={i}>If {Object.entries(e.change).map(([k, v]) => `${k} is ${v}`).join(" and ") || "nothing changes"}, the old system says {JSON.stringify(e.expect)}</li>
        ))}
      </ul>
      {note && <p className="italic">The assistant&apos;s explanation: {note}</p>}
      {rule.state === "waiting" ? (
        <>
          <label className="mt-3 block">The rule, in your words
            <input className="mt-1 block w-full rounded border px-3 py-2" value={words} onChange={(e) => setWords(e.target.value)} />
          </label>
          <label className="mt-3 block">Reason, if you change or reject it
            <input className="mt-1 block w-full rounded border px-3 py-2" value={reason} onChange={(e) => setReason(e.target.value)} />
          </label>
          <div className="mt-4 flex gap-3">
            <button className="rounded border px-4 py-2" onClick={() => decide("accepted")}>Accept</button>
            <button className="rounded border px-4 py-2" onClick={() => decide("edited")}>Save my wording</button>
            <button className="rounded border px-4 py-2" onClick={() => decide("rejected")}>Reject</button>
          </div>
          {problem && <p role="alert" className="mt-2 text-red-700">{problem}</p>}
        </>
      ) : <p className="font-semibold">{rule.state} by {rule.reviewer}{rule.reason && `: ${rule.reason}`}</p>}
    </section>
  );
}
