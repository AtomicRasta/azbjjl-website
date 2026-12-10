<?php
// AZBJJL contact form handler.
// The form on /contact-us/ posts JSON {name, email, topic, message} here and this emails it to the league inbox.
declare(strict_types=1);

const AZ_TO = 'support@azbjjl.com';
const AZ_FROM = 'no-reply@azbjjl.com';

header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');
header('Cache-Control: no-store');

function az_done(int $code, bool $ok, string $error = ''): void {
    http_response_code($code);
    echo json_encode($error === '' ? ['ok' => $ok] : ['ok' => $ok, 'error' => $error]);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { az_done(405, false, 'method'); }

// Only accept posts made from the site's own pages.
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && !preg_match('#^https?://(www\.)?azbjjl\.com$#i', $origin)) { az_done(403, false, 'origin'); }

$raw = file_get_contents('php://input', false, null, 0, 20000);
$data = json_decode($raw === false ? '' : $raw, true);
if (!is_array($data)) { az_done(400, false, 'format'); }

// One line of plain text, trimmed and capped. Line breaks are removed so nothing can be injected into mail headers.
function az_line($v, int $max): string {
    $s = is_string($v) ? $v : '';
    $s = trim((string) preg_replace('/[\x00-\x1F\x7F]+/', ' ', $s));
    return function_exists('mb_substr') ? mb_substr($s, 0, $max) : substr($s, 0, $max);
}

// Hidden field that people never see. If it is filled in, the sender is a bot: pretend it worked and send nothing.
if (az_line($data['website'] ?? '', 200) !== '') { az_done(200, true); }

$name = az_line($data['name'] ?? '', 100);
$email = az_line($data['email'] ?? '', 150);
$topic = az_line($data['topic'] ?? '', 60);
$message = is_string($data['message'] ?? null) ? trim($data['message']) : '';
$message = function_exists('mb_substr') ? mb_substr($message, 0, 5000) : substr($message, 0, 5000);

if ($name === '' || $message === '' || filter_var($email, FILTER_VALIDATE_EMAIL) === false) { az_done(422, false, 'missing'); }

// At most 5 messages an hour from one address.
$dir = sys_get_temp_dir() . '/azbjjl_contact';
if (!is_dir($dir)) { @mkdir($dir, 0700, true); }
$file = $dir . '/' . hash('sha256', (string) ($_SERVER['REMOTE_ADDR'] ?? 'unknown'));
$now = time();
$hits = [];
foreach ((@file($file, FILE_IGNORE_NEW_LINES) ?: []) as $t) { if ((int) $t > $now - 3600) { $hits[] = (int) $t; } }
if (count($hits) >= 5) { az_done(429, false, 'rate'); }
$hits[] = $now;
@file_put_contents($file, implode("\n", $hits), LOCK_EX);

$subject = 'AZBJJL website: ' . ($topic !== '' ? $topic : 'Question');
$body = "Name: $name\nEmail: $email\nTopic: $topic\n\n$message\n\n-- \nSent from the contact form on azbjjl.com\n";
$headers = 'From: AZBJJL website <' . AZ_FROM . ">\r\n"
         . 'Reply-To: ' . $email . "\r\n"
         . "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit";

$sent = @mail(AZ_TO, $subject, $body, $headers, '-f' . AZ_FROM);
az_done($sent ? 200 : 500, (bool) $sent, $sent ? '' : 'send');
