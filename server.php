<?php
// PHP 7.4+ — one file. Route /api/hit, /api/like, /api/likes here (nginx location).
$LOG = getenv('HITS_FILE') ?: '/var/log/verithea/hits.jsonl';
$LIKES = getenv('LIKES_FILE') ?: '/var/log/verithea/likes.json';
$PREFIX = 'verithea_';
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
header('Content-Type: application/json; charset=utf-8');
if ($path === '/api/likes') {
  $d = @json_decode(@file_get_contents($LIKES), true) ?: [];
  $out = []; foreach ($d as $k => $v) $out[$k] = count($v);
  echo json_encode($out); exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(404); echo '{"error":"not found"}'; exit; }
$d = json_decode(substr(file_get_contents('php://input'), 0, 4096), true) ?: [];
if ($path === '/api/hit') {
  $rec = ['t' => gmdate('Y-m-d\TH:i:s'),
          'p' => substr((string)($d['p'] ?? ''), 0, 200),
          'r' => substr((string)($d['r'] ?? ''), 0, 100),
          'id' => substr((string)($d['id'] ?? ''), 0, 40),
          'l' => substr((string)($d['l'] ?? ''), 0, 20)];
  @file_put_contents($LOG, json_encode($rec, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
  http_response_code(204); exit;
}
if ($path === '/api/like') {
  $img = basename((string)($d['img'] ?? '')); $id = substr((string)($d['id'] ?? ''), 0, 40);
  if (!str_starts_with($img, $PREFIX) || $id === '') { http_response_code(400); echo '{"error":"bad"}'; exit; }
  $L = @json_decode(@file_get_contents($LIKES), true) ?: [];
  $ids = $L[$img] ?? []; $already = in_array($id, $ids, true);
  if (!$already) { $ids[] = $id; $L[$img] = $ids; $tmp = $LIKES . '.tmp'; file_put_contents($tmp, json_encode($L)); rename($tmp, $LIKES); }
  echo json_encode(['img' => $img, 'count' => count($ids), 'liked' => true, 'already' => $already]); exit;
}
http_response_code(404);
