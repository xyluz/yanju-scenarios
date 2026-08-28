import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  vus: 2,
  duration: '24h',
};

const base = 'http://nginx';
const payload = JSON.stringify({ blob: 'x'.repeat(100 * 1024) });

export default function () {
  http.get(`${base}/health`);
  http.get(`${base}/api/v1/items`);
  http.post(`${base}/api/v1/upload`, payload, {
    headers: { 'Content-Type': 'application/json' },
  });
  sleep(1);
}
