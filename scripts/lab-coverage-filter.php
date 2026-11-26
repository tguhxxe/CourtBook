<?php

// Apply before PHPUnit/framework loading to keep Xdebug path collection scoped.
if (function_exists('xdebug_set_filter')) {
    $root = dirname(__DIR__);
    xdebug_set_filter(XDEBUG_FILTER_CODE_COVERAGE, XDEBUG_PATH_INCLUDE, array_map('realpath', [
        $root.'/app/Models/Booking.php',
        $root.'/app/Policies/BookingPolicy.php',
        $root.'/app/Services/Booking/BookingService.php',
        $root.'/app/Http/Controllers/Customer/BookingController.php',
    ]));
}
