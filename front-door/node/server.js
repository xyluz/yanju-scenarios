"use strict";

const http = require("http");
const crypto = require("crypto");

const WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";

function proxyOk(req) {
  const host = String(req.headers.host || "").toLowerCase();
  const proto = String(req.headers["x-forwarded-proto"] || "").toLowerCase();
  const hostOk = host.startsWith("127.0.0.1") || host.startsWith("localhost");
  return hostOk && proto === "https";
}

function sendJson(res, status, body) {
  const payload = JSON.stringify(body);
  res.writeHead(status, { "Content-Type": "application/json" });
  res.end(payload);
}

const server = http.createServer((req, res) => {
  const url = req.url.split("?")[0];
  if (url === "/realtime/ping" || url === "/realtime/ping/") {
    if (!proxyOk(req)) {
      sendJson(res, 400, { detail: "Invalid proxy headers" });
      return;
    }
    sendJson(res, 200, { ok: true, runtime: "node" });
    return;
  }
  res.writeHead(404);
  res.end();
});

server.on("upgrade", (req, socket) => {
  const url = req.url.split("?")[0];
  if (url !== "/realtime/ws" && url !== "/realtime/ws/") {
    socket.destroy();
    return;
  }
  if (!proxyOk(req)) {
    socket.write("HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n");
    socket.destroy();
    return;
  }
  const key = req.headers["sec-websocket-key"];
  if (!key) {
    socket.write("HTTP/1.1 400 Bad Request\r\nConnection: close\r\n\r\n");
    socket.destroy();
    return;
  }
  const accept = crypto
    .createHash("sha1")
    .update(String(key) + WS_GUID)
    .digest("base64");
  socket.write(
    "HTTP/1.1 101 Switching Protocols\r\n" +
      "Upgrade: websocket\r\n" +
      "Connection: Upgrade\r\n" +
      "Sec-WebSocket-Accept: " +
      accept +
      "\r\n\r\n"
  );
});

server.listen(3000, "0.0.0.0");
