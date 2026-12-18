// Optional k6 entry point. Buffered HTTP measures total time, not TTFT.
import http from 'k6/http';
import { check } from 'k6';
import { Counter, Rate } from 'k6/metrics';

const qualified = new Counter('slo_qualified');
const failedQuality = new Rate('quality_failed');
export const options = {
  scenarios: { owned: { executor: 'constant-arrival-rate', rate: 10, timeUnit: '1s',
    duration: '10s', preAllocatedVUs: 5, maxVUs: 20 } },
  thresholds: { http_req_duration: ['p(95)<500'], http_req_failed: ['rate==0'],
    quality_failed: ['rate==0'], dropped_iterations: ['count==0'] },
};
export default function () {
  const response = http.get(`${__ENV.RUNTIME_URL || 'http://127.0.0.1:8765'}/chat/stream`, { timeout: '5s' });
  let content = '';
  for (const line of String(response.body).split('\n')) {
    if (line.startsWith('data:') && line.slice(5).trim() !== '[DONE]') {
      try { content += JSON.parse(line.slice(5)).choices[0].delta.content || ''; } catch (_) { content = 'INVALID'; break; }
    }
  }
  const ok = response.status === 200 && content === 'OK';
  check(response, { 'exact output and successful response': () => ok });
  failedQuality.add(!ok);
  qualified.add(ok && response.timings.duration <= 500 ? 1 : 0);
}
// slo_qualified.rate is total-time/quality goodput. First-content/token SLOs are unobserved.
