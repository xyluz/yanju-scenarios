import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  vus: 2,
  duration: '24h',
};

const base = 'http://api:8000';

export default function () {
  http.get(`${base}/health`);
  http.get(`${base}/api/v1/settings`);
  sleep(1);
}
