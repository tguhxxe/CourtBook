<?php

namespace Tests\LabSession;

use App\Models\Booking;
use App\Models\User;
use App\Policies\BookingPolicy;
use Carbon\Carbon;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class BookingCancellationUnitTest extends TestCase
{
    public static function eligibilityCases(): array
    {
        return [
            'U01 held unpaid inside 24h' => ['held', 0, '2026-11-26 11:00:00', true],
            'U02 confirmed unpaid inside 24h' => ['confirmed', 0, '2026-11-26 11:00:00', true],
            'U03 partial one second before deadline' => ['confirmed', 50000, '2026-11-27 10:00:01', true],
            'U04 partial exactly 24h' => ['confirmed', 50000, '2026-11-27 10:00:00', true],
            'U05 partial one second after deadline' => ['confirmed', 50000, '2026-11-27 09:59:59', false],
            'U06 fully paid exactly 24h' => ['confirmed', 100000, '2026-11-27 10:00:00', true],
            'U07 fully paid inside 24h' => ['confirmed', 100000, '2026-11-27 09:59:59', false],
            'U08 expired unpaid' => ['expired', 0, '2026-11-28 10:00:00', false],
            'U09 cancelled paid' => ['cancelled', 50000, '2026-11-28 10:00:00', false],
            'U10 held paid inside 24h' => ['held', 50000, '2026-11-27 09:59:59', false],
        ];
    }

    #[DataProvider('eligibilityCases')]
    public function test_cancellation_eligibility(string $status, int $paid, string $start, bool $expected): void
    {
        // Arrange: unsaved Eloquent model; no database or payment gateway.
        config(['courtbook.cancel_hours' => 24]);
        $this->travelTo(Carbon::parse('2026-11-26 10:00:00', 'Asia/Jakarta'));
        $booking = new Booking(['status' => $status, 'paid_amount' => $paid, 'starts_at' => $start]);

        // Act
        $actual = $booking->canCancel();

        // Assert
        $this->assertSame($expected, $actual);
        $this->assertSame($status, $booking->status);
        $this->assertSame($start, $booking->starts_at->format('Y-m-d H:i:s'));
    }

    public function test_cancellation_uses_configured_hours(): void
    {
        // Arrange
        config(['courtbook.cancel_hours' => 12]);
        $this->travelTo(Carbon::parse('2026-11-26 10:00:00', 'Asia/Jakarta'));
        $booking = new Booking(['status' => 'confirmed', 'paid_amount' => 50000, 'starts_at' => '2026-11-26 22:00:00']);

        // Act
        $actual = $booking->canCancel();

        // Assert
        $this->assertTrue($actual);
    }

    public static function ownershipCases(): array
    {
        return [
            'P01 owner customer' => ['customer', 7, true],
            'P02 other customer' => ['customer', 8, false],
            'P03 owner admin' => ['admin', 7, false],
            'P04 other admin' => ['admin', 8, false],
        ];
    }

    #[DataProvider('ownershipCases')]
    public function test_cancellation_policy(string $role, int $userId, bool $expected): void
    {
        // Arrange
        $user = (new User)->forceFill(['id' => $userId, 'role' => $role]);
        $booking = new Booking(['user_id' => 7]);
        $policy = new BookingPolicy;

        // Act
        $actual = $policy->cancel($user, $booking);

        // Assert
        $this->assertSame($expected, $actual);
    }
}
