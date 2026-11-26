<?php

namespace Tests\LabSession;

use App\Models\Booking;
use App\Models\Court;
use App\Models\RefundRequest;
use App\Models\Reservation;
use App\Models\User;
use App\Services\Booking\BookingService;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Validation\ValidationException;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class BookingCancellationIntegrationTest extends TestCase
{
    use RefreshDatabase;

    private BookingService $service;

    private Booking $booking;

    private User $customer;

    protected function setUp(): void
    {
        parent::setUp();
        $this->seed();
        $this->travelTo(Carbon::parse('2026-11-26 10:00:00', 'Asia/Jakarta'));
        $this->service = app(BookingService::class);
        $this->customer = User::where('role', 'customer')->firstOrFail();
        $this->booking = $this->service->create($this->customer, Court::firstOrFail(), ['date' => '2026-11-28', 'hour' => 10, 'duration' => 2]);
    }

    public static function acceptedCases(): array
    {
        return [
            'I01 unpaid no refund' => [0, null, 0],
            'I02 partial default reason' => [100000, null, 1],
            'I03 fully paid custom reason' => [200000, 'Tidak dapat hadir pada jadwal tersebut.', 1],
        ];
    }

    #[DataProvider('acceptedCases')]
    public function test_cancellation_releases_all_slots_and_records_actual_refund(int $paid, ?string $reason, int $refundCount): void
    {
        // Arrange
        $status = $paid ? 'confirmed' : 'held';
        $paymentStatus = $paid === 200000 ? 'paid' : ($paid ? 'partial' : 'unpaid');
        $this->booking->update(['status' => $status, 'paid_amount' => $paid, 'payment_status' => $paymentStatus]);

        // Act
        $this->service->cancel($this->booking, $reason);

        // Assert
        $fresh = $this->booking->fresh();
        $this->assertSame('cancelled', $fresh->status);
        $this->assertSame($paid, $fresh->paid_amount);
        $this->assertSame($paymentStatus, $fresh->payment_status);
        $this->assertSame(0, Reservation::where('booking_id', $fresh->id)->count());
        $this->assertSame($refundCount, RefundRequest::count());
        if ($paid) {
            $this->assertDatabaseHas('refund_requests', ['booking_id' => $fresh->id, 'reference' => 'cancel-'.$fresh->id, 'amount' => $paid, 'status' => 'requested', 'reason' => $reason ?? 'Pembatalan memenuhi batas 24 jam.']);
        }
    }

    public static function rejectedCases(): array
    {
        return [
            'I04 unpaid refund request' => ['held', 0, 'Alasan pengembalian dana.', null],
            'I05 paid after 24h boundary' => ['confirmed', 100000, null, '2026-11-27 10:00:01'],
            'I06 cancelled terminal' => ['cancelled', 100000, null, null],
            'I07 expired terminal' => ['expired', 0, null, null],
        ];
    }

    #[DataProvider('rejectedCases')]
    public function test_rejection_preserves_booking_slots_and_refunds(string $status, int $paid, ?string $reason, ?string $time): void
    {
        // Arrange
        $this->booking->update(['status' => $status, 'paid_amount' => $paid, 'payment_status' => $paid ? 'partial' : 'unpaid']);
        if ($time !== null) {
            $this->travelTo(Carbon::parse($time, 'Asia/Jakarta'));
        }
        $before = $this->booking->fresh()->getAttributes();
        $slots = Reservation::where('booking_id', $this->booking->id)->count();

        // Act
        try {
            $this->service->cancel($this->booking, $reason);
            $this->fail('Cancellation should have been rejected.');
        } catch (ValidationException $exception) {
            // Assert: atomic failure leaves persistent state unchanged.
            $this->assertArrayHasKey('booking', $exception->errors());
            $this->assertSame($before, $this->booking->fresh()->getAttributes());
            $this->assertSame($slots, Reservation::where('booking_id', $this->booking->id)->count());
            $this->assertSame(0, RefundRequest::count());
        }
    }

    public function test_paid_cancellation_is_accepted_at_exact_24h_boundary_and_cannot_repeat(): void
    {
        // Arrange
        $this->booking->update(['status' => 'confirmed', 'paid_amount' => 100000, 'payment_status' => 'partial']);
        $this->travelTo($this->booking->starts_at->copy()->subHours(24));

        // Act
        $this->service->cancel($this->booking);

        // Assert
        $this->assertSame('cancelled', $this->booking->fresh()->status);
        $this->assertSame(0, Reservation::where('booking_id', $this->booking->id)->count());
        $this->assertSame(1, RefundRequest::count());
        try {
            $this->service->cancel($this->booking);
            $this->fail('Repeated cancellation must be rejected.');
        } catch (ValidationException $exception) {
            $this->assertArrayHasKey('booking', $exception->errors());
            $this->assertSame(1, RefundRequest::count());
        }
    }

    public function test_http_owner_can_cancel_and_success_message_matches_persisted_state(): void
    {
        // Arrange
        $this->actingAs($this->customer);

        // Act
        $response = $this->from('/bookings')->post(route('bookings.cancel', $this->booking));

        // Assert
        $response->assertRedirect('/bookings')->assertSessionHas('status');
        $this->assertSame('cancelled', $this->booking->fresh()->status);
        $this->assertSame(0, Reservation::where('booking_id', $this->booking->id)->count());
    }

    public function test_http_non_owner_is_forbidden_and_booking_is_untouched(): void
    {
        // Arrange
        $this->actingAs(User::factory()->create(['role' => 'customer']));

        // Act
        $response = $this->post(route('bookings.cancel', $this->booking));

        // Assert
        $response->assertForbidden();
        $this->assertSame('held', $this->booking->fresh()->status);
        $this->assertSame(2, Reservation::where('booking_id', $this->booking->id)->count());
        $this->assertSame(0, RefundRequest::count());
    }
}
