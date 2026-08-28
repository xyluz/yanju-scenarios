import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  vus: 5,
  duration: '24h',
};

const base = 'http://nginx';

export default function () {
  http.get(`${base}/health`);
  http.get(`${base}/api/v1/posts`);
  sleep(1);
}
