import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  scenarios: {
    ramp: {
      executor: "ramping-arrival-rate",
      startRate: 50,
      timeUnit: "1s",
      preAllocatedVUs: 50,
      maxVUs: 500,
      stages: [
        { target: 100, duration: "20s" },
        { target: 200, duration: "20s" },
        { target: 400, duration: "20s" },
        { target: 200, duration: "10s" },
        { target: 0, duration: "10s" },
      ],
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.01"],    // <1% ошибок
    http_req_duration: ["p(95)<200"],  // p95 < 200мс
  },
};

const BASE = __ENV.BASE_URL || "http://localhost:8000";
const headers = { Authorization: "Bearer fake.jwt.token" };

export default function () {
  const r1 = http.get(`${BASE}/health`);
  check(r1, { "health 200": (r) => r.status === 200 });

  const r2 = http.get(`${BASE}/me`, { headers });
  check(r2, { "me 200": (r) => r.status === 200 });

  const r3 = http.get(`${BASE}/admin`, { headers });
  check(r3, { "admin 200": (r) => r.status === 200 });

  sleep(0.1);
}
