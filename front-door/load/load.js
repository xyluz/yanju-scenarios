import http from 'k6/http';
import { sleep } from 'k6';

export const options = {
  vus: 2,
  duration: '24h',
  insecureSkipTLSVerify: true,
};

const base = 'https://nginx:443';

export default function () {
  http.get(`${base}/health`);
  http.get(`${base}/`);
  http.get(`${base}/index.php`);
  http.get(`${base}/api/v1/status`);
  http.get(`${base}/realtime/ping`);
  sleep(1);
}
