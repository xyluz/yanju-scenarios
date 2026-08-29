<?php
header('Content-Type: application/json');
$xff = trim((string) ($_SERVER['HTTP_X_FORWARDED_FOR'] ?? ''));
if ($xff === '') {
    http_response_code(400);
    echo json_encode(['detail' => 'missing forwarded']);
    exit;
}
echo json_encode(['ok' => true, 'runtime' => 'php']);
