<?php
// Local test fixture only. Never bootstrap against the user's normal database.
$root = dirname(__DIR__);
$db = str_replace('\\', '/', getenv('DB_DATABASE') ?: '');
if (!str_starts_with($db, str_replace('\\', '/', $root).'/output/lab-session/')) {
    throw new RuntimeException('Lab database path required.');
}
require $root.'/vendor/autoload.php';
$app = require $root.'/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
$case = $argv[1] ?? throw new RuntimeException('Test case ID required.');
$court = App\Models\Court::create([
    'name' => 'Lapangan Tenis Uji '.$case, 'sport' => 'tennis', 'hourly_rate' => 100000,
    'description' => 'Fixture lokal Modul 3.', 'facilities' => ['Lampu'], 'active' => true,
]);
$user = App\Models\User::where('email', 'pelanggan@courtbook.test')->firstOrFail();
$booking = app(App\Services\Booking\BookingService::class)->create($user, $court, [
    'date' => now('Asia/Jakarta')->addDays(3)->toDateString(), 'hour' => 10, 'duration' => 2,
]);
// Simulate a fully credited local payment fixture, with no provider transaction.
App\Models\PaymentAttempt::create([
    'booking_id' => $booking->id, 'order_id' => 'LAB-'.$booking->code,
    'amount' => 200000, 'kind' => 'full', 'status' => 'paid',
    'expires_at' => now()->addMinutes(15), 'verified_at' => now(), 'credited_at' => now(),
]);
$booking->update(['status' => 'confirmed', 'payment_status' => 'paid', 'paid_amount' => 200000]);
echo json_encode([
    'id' => $booking->id, 'code' => $booking->code, 'court_id' => $court->id,
    'starts_at' => $booking->starts_at->toIso8601String(), 'paid_amount' => 200000,
    'note' => 'Fixture pembayaran lokal; bukan transaksi provider nyata.',
], JSON_THROW_ON_ERROR);
