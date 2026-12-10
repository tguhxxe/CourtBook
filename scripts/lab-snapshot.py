"""Read only the isolated lab database to capture booking/refund evidence."""
from pathlib import Path
import sqlite3
import json
import os
import sys

root = Path(__file__).resolve().parents[1]
database = Path(os.environ['DB_DATABASE']).resolve()
assert database.is_relative_to(root / 'output/lab-session')
connection = sqlite3.connect(database.as_uri()+'?mode=ro', uri=True)
connection.row_factory = sqlite3.Row
booking_id = int(sys.argv[1])
def rows(sql):
    return [dict(r) for r in connection.execute(sql,(booking_id,))]
print(json.dumps({
    'booking':rows('select id,code,court_id,user_id,status,payment_status,paid_amount,total,starts_at,ends_at,cancellation_reason from bookings where id=?')[0],
    'reservations':rows('select id,court_id,starts_at,booking_id from reservations where booking_id=?'),
    'refunds':rows('select id,booking_id,reference,amount,reason,status from refund_requests where booking_id=?'),
}, ensure_ascii=False))
