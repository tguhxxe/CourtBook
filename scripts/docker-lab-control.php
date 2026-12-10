<?php
// Called over Docker stdin; only test fixtures are written to the local CourtBook container.
require '/app/vendor/autoload.php';
$app = require '/app/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
if (!app()->environment('local') || config('database.default') !== 'sqlite') {
    throw new RuntimeException('Only the local SQLite Docker environment is allowed.');
}
$action = getenv('COURTBOOK_LAB_ACTION') ?: 'inspect';
$run = getenv('COURTBOOK_LAB_RUN') ?: 'module3';
$case = getenv('COURTBOOK_LAB_CASE') ?: '';
$email = 'modul3.docker.'.$run.'@courtbook.test';
if ($action === 'inspect') {
    echo json_encode([
        'php' => PHP_VERSION, 'laravel' => app()->version(), 'os' => PHP_OS,
        'database' => config('database.connections.sqlite.database'), 'timezone' => config('app.timezone'),
        'now' => now()->toIso8601String(),
        'counts' => ['users' => App\Models\User::count(), 'courts' => App\Models\Court::count(),
            'bookings' => App\Models\Booking::count(), 'refunds' => App\Models\RefundRequest::count()],
        'activeCourts' => App\Models\Court::where('active', true)->get(['id','name','sport','hourly_rate']),
        'sourceHashes' => collect(['app/Http/Requests/CustomerRefundRequest.php',
            'app/Http/Controllers/Customer/RefundController.php','app/Services/Booking/BookingService.php',
            'resources/views/components/customer-refund-form.blade.php'])->mapWithKeys(fn ($p) => [$p => hash_file('sha256', '/app/'.$p)]),
    ], JSON_THROW_ON_ERROR);
} elseif ($action === 'backup') {
    $path = '/data/module3-before-'.$run.'.sqlite';
    if (!preg_match('/^[a-zA-Z0-9-]+$/', $run) || file_exists($path)) {
        throw new RuntimeException('Invalid or existing backup path.');
    }
    Illuminate\Support\Facades\DB::connection()->getPdo()->exec('VACUUM INTO '.Illuminate\Support\Facades\DB::connection()->getPdo()->quote($path));
    echo json_encode(['path' => $path, 'bytes' => filesize($path)], JSON_THROW_ON_ERROR);
} elseif ($action === 'explore-court') {
    $court = App\Models\Court::create([
        'name' => 'MOD3 '.$run.' Eksplorasi', 'sport' => 'tennis', 'hourly_rate' => 100000,
        'description' => 'Lapangan simulasi eksplorasi Modul 3.', 'facilities' => ['Lampu'], 'active' => true,
    ]);
    echo json_encode(['id' => $court->id, 'name' => $court->name], JSON_THROW_ON_ERROR);
} elseif ($action === 'fixture') {
    if (!preg_match('/^(TC-(BVA|EP)-RF-\d{2}|DEMO-[A-Z0-9-]+)$/', $case)) {
        throw new RuntimeException('Test ID required.');
    }
    $user = App\Models\User::where('email', $email)->firstOrFail();
    $court = App\Models\Court::create([
        'name' => 'MOD3 '.$run.' '.$case, 'sport' => 'tennis', 'hourly_rate' => 100000,
        'description' => 'Data uji terpisah Modul 3, bukan lapangan operasional.',
        'facilities' => ['Lampu'], 'active' => true,
    ]);
    $booking = app(App\Services\Booking\BookingService::class)->create($user, $court, [
        'date' => now('Asia/Jakarta')->addDays(3)->toDateString(), 'hour' => 10, 'duration' => 2,
    ]);
    App\Models\PaymentAttempt::create([
        'booking_id' => $booking->id, 'order_id' => 'MOD3-'.$run.'-'.$booking->code,
        'amount' => 200000, 'kind' => 'full', 'status' => 'paid',
        'expires_at' => now()->addMinutes(15), 'verified_at' => now(), 'credited_at' => now(),
    ]);
    $booking->update(['status' => 'confirmed', 'payment_status' => 'paid', 'paid_amount' => 200000]);
    echo json_encode(['id' => $booking->id, 'code' => $booking->code, 'court_id' => $court->id,
        'starts_at' => $booking->starts_at->toIso8601String(), 'paid_amount' => 200000,
        'note' => 'Fixture pembayaran lokal Docker; bukan transaksi provider.'], JSON_THROW_ON_ERROR);
} elseif ($action === 'snapshot') {
    $booking = App\Models\Booking::findOrFail((int) $case);
    if ($booking->user->email !== $email) {
        throw new RuntimeException('Snapshot restricted to this test account.');
    }
    echo json_encode([
        'booking' => $booking->only(['id','code','court_id','user_id','status','payment_status','paid_amount','total','starts_at','ends_at','cancellation_reason']),
        'reservations' => App\Models\Reservation::where('booking_id', $booking->id)->get(['id','court_id','starts_at','booking_id']),
        'refunds' => $booking->refunds()->get(['id','booking_id','reference','amount','reason','status']),
    ], JSON_THROW_ON_ERROR);
} else {
    throw new RuntimeException('Unsupported lab operation.');
}
