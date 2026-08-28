import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  vus: 2,
  duration: '24h',
};

const base = 'http://api:8000';
const payload = JSON.stringify({ event: 'pageview', blob: 'x'.repeat(50 * 1024) });

export default function () {
  http.get(`${base}/health`);
  http.post(`${base}/api/v1/track`, payload, {
    headers: { 'Content-Type': 'application/json' },
  });
  sleep(0.3);
}
