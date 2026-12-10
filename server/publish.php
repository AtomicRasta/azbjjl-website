<?php
// AZBJJL publisher. Lives on SiteGround as public_html/_publish.php.
//
// Calling it makes the server fetch the newest finished build of the site from the public GitHub
// repository named below and put it in the public folder. It can only ever fetch from that one
// repository, so a call from anyone does nothing except bring the site up to date. It holds no
// password or key.
//
//   /_publish.php           publish the newest build, if it is newer than what is live
//   /_publish.php?status    say what is live now and change nothing
//
// Only ordinary site files (pages, styles, script, images, video) are ever taken from a build.
// The three files that run on the server (.htaccess, contact.php and this file) are replaced only
// when someone with SiteGround access has first created an empty file named "allow-server-files"
// in the site folder (beside public_html); that file is removed again after one use.
declare(strict_types=1);

const AZ_REPO   = 'AtomicRasta/azbjjl-website';
const AZ_BRANCH = 'live';
const AZ_REFS   = 'https://github.com/' . AZ_REPO . '/info/refs?service=git-upload-pack';
const AZ_ZIP    = 'https://codeload.github.com/' . AZ_REPO . '/zip/';   // + commit id
const AZ_STATIC = ['html', 'css', 'js', 'json', 'xml', 'txt', 'jpg', 'jpeg', 'png', 'webp', 'gif', 'svg', 'ico',
                   'mp4', 'webm', 'woff', 'woff2', 'pdf', 'webmanifest'];
const AZ_KEEP   = ['.well-known', 'wp-content', '.htaccess', 'contact.php', '_publish.php', 'php_errorlog', 'error_log'];
const AZ_NEEDED = ['index.html', 'rules/index.html', 'assets/site.css', 'assets/site.js'];
const AZ_SERVER = ['htaccess.txt' => '.htaccess', 'contact.php.txt' => 'contact.php', 'publish.php.txt' => '_publish.php'];

$PUB   = __DIR__;
$SITE  = dirname(__DIR__);
$TMP   = $SITE . '/publish-tmp';
$STATE = $SITE . '/publish-state.json';
$MARK  = $SITE . '/allow-server-files';

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

function az_out(int $code, array $body): void {
    http_response_code($code);
    echo json_encode($body, JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), "\n";
    exit;
}
function az_fail(int $code, string $why): void { az_out($code, ['ok' => false, 'error' => $why]); }

function az_fetch(string $url, ?string $toFile = null) {
    $ch = curl_init($url);
    $local = strncmp($url, 'http://127.0.0.1', 16) === 0;   // only true in the test rig
    curl_setopt_array($ch, [
        CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXREDIRS => 3, CURLOPT_CONNECTTIMEOUT => 15, CURLOPT_TIMEOUT => 240,
        CURLOPT_PROTOCOLS => $local ? CURLPROTO_HTTP : CURLPROTO_HTTPS,
        CURLOPT_REDIR_PROTOCOLS => $local ? CURLPROTO_HTTP : CURLPROTO_HTTPS,
        CURLOPT_USERAGENT => 'git/2.43.0 azbjjl-publisher', CURLOPT_FAILONERROR => true,
    ]);
    $fh = null;
    if ($toFile !== null) { $fh = fopen($toFile, 'wb'); curl_setopt($ch, CURLOPT_FILE, $fh); }
    else { curl_setopt($ch, CURLOPT_RETURNTRANSFER, true); }
    $res = curl_exec($ch);
    $err = curl_error($ch);
    curl_close($ch);
    if ($fh) { fclose($fh); }
    if ($res === false) { az_fail(502, 'could not fetch from GitHub: ' . $err); }
    return $res;
}

function az_rrmdir(string $dir): void {
    if (!is_dir($dir)) { return; }
    $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($dir, FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($it as $f) { ($f->isDir() && !$f->isLink()) ? rmdir($f->getPathname()) : unlink($f->getPathname()); }
    rmdir($dir);
}

function az_put(string $from, string $to): void {       // replace a file in one step, never leaving half a file
    if (!is_dir(dirname($to))) { mkdir(dirname($to), 0755, true); }
    $part = $to . '.part~';
    if (!copy($from, $part) || !rename($part, $to)) { az_fail(500, 'could not write ' . basename($to)); }
    chmod($to, 0644);
}

$state = is_file($STATE) ? json_decode((string) file_get_contents($STATE), true) : null;
$wp    = is_file($PUB . '/wp-config.php');

if (isset($_GET['status'])) {
    az_out(200, ['ok' => true, 'status' => 'status', 'live' => $state, 'wordpress_in_public_folder' => $wp,
                 'server_files_update_allowed' => is_file($MARK), 'publisher' => substr(sha1_file(__FILE__), 0, 12)]);
}

// One run at a time, and not more often than every 15 seconds.
$lock = fopen($SITE . '/publish.lock', 'c');
if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) { az_fail(423, 'a publish is already running'); }
$last = (int) @file_get_contents($SITE . '/publish.last');
if (time() - $last < 15) { az_fail(429, 'called too soon after the last run; try again in a few seconds'); }
file_put_contents($SITE . '/publish.last', (string) time());
@set_time_limit(300);
ignore_user_abort(true);

// 1. Which build is newest?
$refs = (string) az_fetch(AZ_REFS);
if (!preg_match('/([0-9a-f]{40}) refs\/heads\/' . preg_quote(AZ_BRANCH, '/') . '\s/', $refs, $m)) { az_fail(502, 'no "' . AZ_BRANCH . '" branch found in the repository'); }
$build = $m[1];
$mark  = is_file($MARK);
if (!$wp && !$mark && is_array($state) && ($state['build'] ?? '') === $build && is_file($PUB . '/index.html')) {
    az_out(200, ['ok' => true, 'status' => 'current', 'build' => $build, 'published' => $state['published'] ?? null]);
}
if ($wp && !$mark) { az_fail(409, 'WordPress is still in the public folder. The first publish needs the allow-server-files marker.'); }

// 2. Download exactly that build and unpack it beside the public folder.
az_rrmdir($TMP);
mkdir($TMP, 0700, true);
az_fetch(AZ_ZIP . $build, $TMP . '/site.zip');
$zip = new ZipArchive();
if ($zip->open($TMP . '/site.zip') !== true) { az_fail(502, 'the downloaded build is not a readable zip'); }
$files = []; $server = []; $skipped = 0;
for ($i = 0; $i < $zip->numFiles; $i++) {
    $name = (string) $zip->getNameIndex($i);
    $cut  = strpos($name, '/');
    $rel  = $cut === false ? '' : substr($name, $cut + 1);          // drop the zip's top folder
    if ($rel === '' || substr($rel, -1) === '/') { continue; }
    if ($rel[0] === '/' || strpos($rel, '\\') !== false || strpos($rel, "\0") !== false || preg_match('#(^|/)\.\.(/|$)#', $rel)) { az_fail(502, 'the build contains an unsafe path'); }
    if (strncmp($rel, '_server/', 8) === 0) {
        $base = substr($rel, 8);
        if (isset(AZ_SERVER[$base])) { $server[$base] = $name; }
        continue;
    }
    if (preg_match('#(^|/)\.#', $rel) || !in_array(strtolower(pathinfo($rel, PATHINFO_EXTENSION)), AZ_STATIC, true)) { $skipped++; continue; }
    $in = $zip->getStream($name);
    $to = $TMP . '/site/' . $rel;
    if (!is_dir(dirname($to))) { mkdir(dirname($to), 0755, true); }
    $out = fopen($to, 'wb');
    if (!$in || !$out || stream_copy_to_stream($in, $out) === false) { az_fail(500, 'could not unpack ' . $rel); }
    fclose($in); fclose($out);
    $files[$rel] = true;
}
foreach (AZ_NEEDED as $need) { if (!isset($files[$need])) { az_fail(502, 'the build looks incomplete (' . $need . ' is missing). Nothing was changed.'); } }
if (count($files) < 20) { az_fail(502, 'the build looks incomplete. Nothing was changed.'); }
if ($mark) {
    foreach (AZ_SERVER as $src => $dst) {
        if (!isset($server[$src])) { az_fail(502, 'the build has no ' . $src . '. Nothing was changed.'); }
        $body = (string) $zip->getFromName($server[$src]);
        if ($body === '' || ($dst !== '.htaccess' && strncmp($body, '<?php', 5) !== 0)) { az_fail(502, $src . ' in the build is not usable. Nothing was changed.'); }
        file_put_contents($TMP . '/' . $src, $body);
    }
}
$zip->close();

// 3. First publish only: move WordPress, whole, out of the public folder. Nothing is deleted.
$archived = null; $dbCopy = null;
if ($wp) {
    $arch = $SITE . '/wordpress-archive-' . date('Ymd-His');
    if (!mkdir($arch, 0700)) { az_fail(500, 'could not create the archive folder. Nothing was changed.'); }
    if (function_exists('exec')) {      // a database copy, if WordPress's command-line tool is available; the database itself is never touched
        @exec('cd ' . escapeshellarg($PUB) . ' && wp db export ' . escapeshellarg($arch . '/database.sql') . ' --quiet --skip-plugins --skip-themes 2>/dev/null', $o, $rc);
        $dbCopy = ($rc === 0 && is_file($arch . '/database.sql') && filesize($arch . '/database.sql') > 0);
    }
    foreach (scandir($PUB) as $e) {
        if ($e === '.' || $e === '..' || $e === '.well-known' || $e === '_publish.php') { continue; }
        if (!rename($PUB . '/' . $e, $arch . '/' . $e)) { az_fail(500, 'could not move ' . $e . ' to the archive; stopped part-way. Archive folder: ' . basename($arch)); }
    }
    if (is_dir($arch . '/wp-content/uploads')) {                    // old media stays reachable so existing image links keep working
        mkdir($PUB . '/wp-content', 0755);
        rename($arch . '/wp-content/uploads', $PUB . '/wp-content/uploads');
        file_put_contents($PUB . '/wp-content/.htaccess', "# Old WordPress media, kept so existing image links keep working. Nothing in here may run as code.\nOptions -Indexes\n<FilesMatch \"\\.(php\\d?|phtml|phar|pl|py|cgi|sh)$\">\n  Require all denied\n</FilesMatch>\n");
    }
    $archived = basename($arch);
}

// 4. Server files, only when the marker file allowed it.
if ($mark) {
    foreach (AZ_SERVER as $src => $dst) { az_put($TMP . '/' . $src, $PUB . '/' . $dst); }
    unlink($MARK);
}

// 5. Put the new files in place, then remove anything that is no longer part of the site.
foreach ($files as $rel => $_) { az_put($TMP . '/site/' . $rel, $PUB . '/' . $rel); }
$removed = 0;
$it = new RecursiveIteratorIterator(
    new RecursiveCallbackFilterIterator(new RecursiveDirectoryIterator($PUB, FilesystemIterator::SKIP_DOTS),
        function ($f) use ($PUB) { return !($f->getPath() === $PUB && in_array($f->getFilename(), AZ_KEEP, true)); }),
    RecursiveIteratorIterator::CHILD_FIRST);
foreach ($it as $f) {
    $path = $f->getPathname();
    if ($f->isDir() && !$f->isLink()) { if (count(scandir($path)) === 2) { rmdir($path); } continue; }
    if (!isset($files[substr($path, strlen($PUB) + 1)])) { unlink($path); $removed++; }
}

$source = null;
if (is_file($PUB . '/build.json')) { $bj = json_decode((string) file_get_contents($PUB . '/build.json'), true); $source = is_array($bj) ? ($bj['commit'] ?? null) : null; }
$state = ['build' => $build, 'source_commit' => $source, 'published' => gmdate('c'), 'files' => count($files)];
file_put_contents($STATE, json_encode($state));
az_rrmdir($TMP);
az_out(200, ['ok' => true, 'status' => 'published'] + $state + ['removed' => $removed, 'skipped' => $skipped,
             'server_files_updated' => $mark, 'wordpress_archived_to' => $archived, 'database_copy' => $dbCopy]);
