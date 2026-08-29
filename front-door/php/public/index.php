<?php
header('Content-Type: application/json');
$https = strtolower((string) ($_SERVER['HTTPS'] ?? ''));
$proto = strtolower((string) ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? ''));
if ($https !== 'on' && $proto !== 'https') {
    http_response_code(400);
    echo json_encode(['detail' => 'insecure php']);
    exit;
}
echo json_encode(['ok' => true, 'runtime' => 'php']);
