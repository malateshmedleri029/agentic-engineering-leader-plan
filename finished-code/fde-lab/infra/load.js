import http from "k6/http";
import { check } from "k6";
import { Counter } from "k6/metrics";

const full = new Counter("answers_full");
const simple = new Counter("answers_simple");

export const options = {
  scenarios: {
    storm: {
      executor: "ramping-arrival-rate", startRate: 5, timeUnit: "1s", preAllocatedVUs: 200, maxVUs: 400,
      stages: [{ target: 5, duration: "20s" }, { target: 50, duration: "30s" }, { target: 50, duration: "60s" }, { target: 5, duration: "10s" }],
    },
  },
  thresholds: { http_req_failed: ["rate<0.01"], http_req_duration: ["p(95)<2000"] },
};

export default function () {
  const reply = http.post("http://localhost:8010/triage", JSON.stringify({ text: "Please quote Oak Mill, 8000 sq ft, brick." }),
    { headers: { "Content-Type": "application/json" } });
  check(reply, { "got an answer": (r) => r.status === 200 && r.json("result") !== undefined });
  if (reply.status === 200) (reply.json("mode") === "full" ? full : simple).add(1);
}
