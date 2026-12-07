import http from 'k6/http';
import { check, sleep } from 'k6';
export const options = { scenarios: { ipl_peak: { executor: 'constant-arrival-rate', rate: 200, timeUnit: '1s', duration: '60s', preAllocatedVUs: 50, maxVUs: 300 } }, thresholds: { http_req_duration: ['p(95)<300'], http_req_failed: ['rate<0.01'] } };
export default function () { const r=http.get(`${__ENV.BASE_URL || 'http://localhost:8000'}/plans`); check(r, {'status 200':x=>x.status===200}); sleep(0.1); }
