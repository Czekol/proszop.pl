<?php
declare(strict_types=1);
// PHP 8.0+. No secrets in the public directory. Endpoint is opt-in.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store, private');
header('X-Content-Type-Options: nosniff');
function respond(int $status, array $data): void {
    http_response_code($status);
    echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}
function fail(int $status, string $message): void { respond($status, ['accepted' => false, 'message' => $message]); }
set_exception_handler(function (Throwable $e): void {
    error_log('ProSzop form: internal error (' . get_class($e) . ')');
    fail(503, 'Formularz jest chwilowo niedostępny. Napisz na info@proszop.pl lub zadzwoń: 669 002 969.');
});
$method = $_SERVER['REQUEST_METHOD'] ?? '';
if (!in_array($method, ['GET', 'POST'], true)) { header('Allow: GET, POST'); fail(405, 'Ta metoda nie jest obsługiwana.'); }
$configPath = getenv('PROSZOP_FORM_CONFIG') ?: dirname(__DIR__, 2) . '/proszop-private/form-config.php';
if (!is_file($configPath)) fail(503, 'Wysyłka formularza nie została jeszcze uruchomiona. Skontaktuj się e-mailem lub telefonicznie.');
$config = require $configPath;
if (!is_array($config) || ($config['enabled'] ?? false) !== true || strlen((string)($config['rate_secret'] ?? '')) < 32) fail(503, 'Wysyłka formularza nie została jeszcze uruchomiona. Skontaktuj się e-mailem lub telefonicznie.');
$origins = $config['allowed_origins'] ?? [];
if (!is_array($origins) || !$origins) fail(503, 'Konfiguracja formularza wymaga sprawdzenia.');
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($method === 'POST' && !in_array($origin, $origins, true)) fail(403, 'Odśwież stronę i spróbuj ponownie.');
if ($method === 'GET' && $origin !== '' && !in_array($origin, $origins, true)) fail(403, 'Niedozwolone źródło zapytania.');
// Production requires HTTPS. LH proxy termination must be checked before activation.
$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (($_SERVER['SERVER_PORT'] ?? '') == 443);
if (!$https) fail(503, 'Formularz wymaga bezpiecznego połączenia HTTPS.');
ini_set('session.use_strict_mode', '1');
ini_set('session.use_only_cookies', '1');
session_name('proszop_form');
session_set_cookie_params(['lifetime'=>0,'path'=>'/api/','secure'=>true,'httponly'=>true,'samesite'=>'Strict']);
if (!session_start()) fail(503, 'Nie udało się rozpocząć bezpiecznej sesji formularza.');
if ($method === 'GET') {
    if (!isset($_SESSION['token'], $_SESSION['issued']) || (int)$_SESSION['issued'] < time() - 1800) {
        $_SESSION['token'] = bin2hex(random_bytes(32)); $_SESSION['issued'] = time();
    }
    respond(200, ['token'=>$_SESSION['token']]);
}
if (stripos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== 0) fail(415, 'Nieprawidłowy format zapytania.');
$maxBytes = 20000;
if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > $maxBytes) fail(413, 'Zapytanie jest za długie.');
$raw = file_get_contents('php://input', false, null, 0, $maxBytes + 1);
if ($raw === false || strlen($raw) > $maxBytes) fail(413, 'Zapytanie jest za długie.');
try { $data = json_decode($raw, true, 16, JSON_THROW_ON_ERROR); } catch (JsonException $e) { fail(400, 'Nieprawidłowe dane formularza.'); }
if (!is_array($data)) fail(400, 'Nieprawidłowe dane formularza.');
$token = $data['token'] ?? '';
if (!is_string($token) || !isset($_SESSION['token'], $_SESSION['issued']) || (int)$_SESSION['issued'] < time() - 1800 || !hash_equals((string)$_SESSION['token'], $token)) fail(403, 'Sesja formularza wygasła. Spróbuj ponownie.');
if (!empty($data['website'])) fail(400, 'Sprawdź dane formularza.');
function field(array $data, string $name, int $min, int $max): string {
    $s = $data[$name] ?? '';
    if (!is_string($s) || !preg_match('//u', $s)) fail(422, 'Sprawdź pola formularza.');
    $s = trim($s);
    $length = preg_match_all('/./us', $s);
    if ($length === false || $length < $min || $length > $max || strpos($s, "\0") !== false) fail(422, 'Sprawdź długość i poprawność pól formularza.');
    return $s;
}
$name=field($data,'name',2,100); $phone=field($data,'phone',7,25);
$email=field($data,'email',3,254); $city=field($data,'city',2,100);
$description=field($data,'description',10,3500); $service=field($data,'service',2,30);
if (!filter_var($email, FILTER_VALIDATE_EMAIL) || preg_match('/[\r\n]/', $email)) fail(422, 'Podaj poprawny adres e-mail.');
$digits=preg_replace('/\D/','',$phone);
if (!preg_match('/^[+\d\s()\-]+$/', $phone) || strlen($digits)<7 || strlen($digits)>15) fail(422, 'Podaj poprawny numer telefonu.');
if (($data['consent'] ?? false) !== true) fail(422, 'Potwierdź zapoznanie się z informacją o danych.');
$services=['tapicerka'=>'Tapicerka meblowa','dywany'=>'Dywany','materace'=>'Materace','wykladziny'=>'Wykładziny — VLM / ekstrakcja','posadzki'=>'Posadzki, fugi i polimeryzacja','premium'=>'Premium — MI 39-23','ozonowanie'=>'Ozonowanie / zamgławianie / higiena','inne'=>'Kilka usług / inne'];
if (!array_key_exists($service, $services)) fail(422, 'Wybierz usługę z listy.');
// Rate limits use the server-observed address, never an untrusted forwarded header.
$rateDir=(string)($config['rate_directory'] ?? '');
if (!$rateDir || (!is_dir($rateDir) && !mkdir($rateDir,0700,true))) fail(503, 'Formularz jest chwilowo niedostępny.');
$ipHash=hash_hmac('sha256',(string)($_SERVER['REMOTE_ADDR'] ?? 'unknown'),(string)$config['rate_secret']);
$rateFile=$rateDir.'/'.$ipHash.'.json';
$handle=fopen($rateFile,'c+');
if (!$handle || !flock($handle,LOCK_EX)) fail(503, 'Formularz jest chwilowo niedostępny.');
$state=json_decode(stream_get_contents($handle) ?: '{}',true);
$state=is_array($state)?$state:[];
if (($state['start'] ?? 0)<time()-3600) $state=['start'=>time(),'count'=>0];
if (($state['count'] ?? 0)>=max(1,(int)($config['rate_limit_per_hour'] ?? 6))) {
    flock($handle,LOCK_UN);fclose($handle);header('Retry-After: 3600');fail(429,'Zbyt wiele zapytań. Spróbuj później lub zadzwoń: 669 002 969.');
}
$state['count']=(int)($state['count'] ?? 0)+1;
ftruncate($handle,0);rewind($handle);fwrite($handle,json_encode($state));fflush($handle);flock($handle,LOCK_UN);fclose($handle);
// Delete old hashed rate-limit entries occasionally. No query contents are stored here.
if (random_int(1,20)===1) {
    foreach (glob($rateDir.'/*.json') ?: [] as $file) {
        if (preg_match('/^[a-f0-9]{64}\.json$/',basename($file)) && filemtime($file)<time()-86400) @unlink($file);
    }
}
$recipient=(string)($config['recipient'] ?? ''); $sender=(string)($config['from_email'] ?? '');
foreach ([$recipient,$sender] as $addr) if (!filter_var($addr,FILTER_VALIDATE_EMAIL) || preg_match('/[\r\n]/',$addr)) fail(503,'Konfiguracja poczty wymaga sprawdzenia.');
$subject='=?UTF-8?B?'.base64_encode('ProSzop — zapytanie o wycenę: '.$services[$service]).'?=';
$body="Zapytanie ze strony proszop.pl\n\nUsługa: ".$services[$service]."\nMiejscowość: $city\nImię i nazwisko: $name\nTelefon: $phone\nE-mail: $email\n\nOpis zlecenia:\n$description\n\nPotwierdzono zapoznanie się z informacją o przetwarzaniu danych i prośbę o kontakt.\n";
$headers=['From'=>'ProSzop <'.$sender.'>','Reply-To'=>$email,'MIME-Version'=>'1.0','Content-Type'=>'text/plain; charset=UTF-8','Content-Transfer-Encoding'=>'8bit'];
if (!function_exists('mail') || !@mail($recipient,$subject,$body,$headers)) fail(503,'Serwer nie przyjął wiadomości do wysyłki. Napisz na info@proszop.pl lub zadzwoń.');
unset($_SESSION['token'],$_SESSION['issued']);
// mail(true) means accepted by the mail transport, not proof of inbox delivery.
respond(200,['accepted'=>true,'message'=>'Zapytanie przyjęte do wysyłki.']);
