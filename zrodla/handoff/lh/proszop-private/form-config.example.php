<?php
// Place OUTSIDE the public domain directory: ../proszop-private/form-config.php
// Never publish this private directory under the site's document root.
return [
    'enabled' => false, // enable only after configuring and testing on LH
    'allowed_origins' => ['https://proszop.pl', 'https://www.proszop.pl'],
    'recipient' => 'info@proszop.pl',
    'from_email' => 'info@proszop.pl', // confirm that LH permits this sender
    'rate_secret' => '', // generate once: php -r 'echo bin2hex(random_bytes(32));'
    'rate_directory' => __DIR__ . '/rate-limit',
    'rate_limit_per_hour' => 6,
];
