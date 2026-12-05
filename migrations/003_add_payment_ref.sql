ALTER TABLE bookings ADD COLUMN payment_ref TEXT;

CREATE INDEX bookings_payment_ref_idx ON bookings (payment_ref);
