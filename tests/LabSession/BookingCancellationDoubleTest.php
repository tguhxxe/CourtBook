<?php

namespace Tests\LabSession;

use App\Http\Controllers\Customer\BookingController;
use App\Models\Booking;
use App\Models\User;
use App\Services\Booking\BookingService;
use Illuminate\Auth\Access\AuthorizationException;
use Illuminate\Validation\ValidationException;
use Mockery;
use Tests\TestCase;

// Stub: supplies a predetermined failure without executing SQL or transactions.
class RejectingCancellationStub extends BookingService
{
    public function cancel(Booking $booking, ?string $refundReason = null): void
    {
        throw ValidationException::withMessages(['booking' => 'Batas pembatalan simulasi telah lewat.']);
    }
}

class BookingCancellationDoubleTest extends TestCase
{
    public function test_mock_verifies_authorized_booking_is_delegated_once(): void
    {
        // Arrange
        $this->actingAs((new User)->forceFill(['id' => 7, 'role' => 'customer']));
        session()->start();
        $booking = new Booking(['id' => 42, 'user_id' => 7]);
        $service = Mockery::mock(BookingService::class);
        $service->shouldReceive('cancel')->once()->with($booking)->andReturnNull();

        // Act
        $response = (new BookingController)->cancel($booking, $service);

        // Assert: Mockery also verifies the invocation count and exact argument.
        $this->assertSame(302, $response->getStatusCode());
        $this->assertStringContainsString('Booking dibatalkan.', session('status'));
    }

    public function test_stub_failure_is_propagated_without_success_message(): void
    {
        // Arrange
        $this->actingAs((new User)->forceFill(['id' => 7, 'role' => 'customer']));
        session()->start();
        $booking = new Booking(['id' => 42, 'user_id' => 7]);
        $stub = new RejectingCancellationStub;

        // Act
        try {
            (new BookingController)->cancel($booking, $stub);
            $this->fail('Expected the service failure to propagate.');
        } catch (ValidationException $exception) {
            // Assert: verify output/error state, not stub invocation counts.
            $this->assertSame(['booking' => ['Batas pembatalan simulasi telah lewat.']], $exception->errors());
            $this->assertNull(session('status'));
        }
    }

    public function test_mock_verifies_other_customer_never_reaches_service(): void
    {
        // Arrange
        $this->actingAs((new User)->forceFill(['id' => 8, 'role' => 'customer']));
        $booking = new Booking(['id' => 42, 'user_id' => 7]);
        $service = Mockery::mock(BookingService::class);
        $service->shouldNotReceive('cancel');
        $this->expectException(AuthorizationException::class);

        // Act
        (new BookingController)->cancel($booking, $service);

        // Assert: the expected exception and Mockery's never-call expectation.
    }
}
