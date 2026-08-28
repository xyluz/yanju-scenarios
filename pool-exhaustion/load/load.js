import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  vus: 10,
  duration: '24h',
};

const base = 'http://api:8000';

export default function () {
  http.get(`${base}/api/v1/items`);
  http.get(`${base}/api/v1/report?id=bad`);
  sleep(0.2);
}
