import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  scenarios: {
    steady: {
      executor: "constant-arrival-rate",
      rate: 100,             // 100 запросов/сек
      timeUnit: "1s",
      duration: "30s",
      preAllocatedVUs: 50,
      maxVUs: 300,
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<400"], // с криптографией допускаем выше
  },
};

const BASE = __ENV.BASE_URL || "http://localhost:8000";
const TOKEN = __ENV.TOKEN;

if (!TOKEN) {
  throw new Error("TOKEN env is required. Example: k6 run -e TOKEN=\"eyJ...\" loadtest/k6_real.js");
}

const headers = { Authorization: `Bearer ${TOKEN}` };

export default function () {
  const r1 = http.get(`${BASE}/health`);
  check(r1, { "health 200": (r) => r.status === 200 });

  const r2 = http.get(`${BASE}/me`, { headers });
  check(r2, { "me 200": (r) => r.status === 200 });

  const r3 = http.get(`${BASE}/admin`, { headers });
  check(r3, { "admin 200": (r) => r.status === 200 });

  sleep(0.1);
}
