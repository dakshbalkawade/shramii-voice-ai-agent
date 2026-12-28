CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE TABLE IF NOT EXISTS customers(
 customer_id TEXT PRIMARY KEY, full_name TEXT NOT NULL, phone TEXT UNIQUE NOT NULL,
 language TEXT NOT NULL CHECK(language IN ('Hindi','English','Mixed','Unknown')),
 do_not_call BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE IF NOT EXISTS technicians(
 technician_id TEXT PRIMARY KEY, full_name TEXT NOT NULL, skills TEXT[] NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS visits(
 visit_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
 appliance TEXT NOT NULL, visit_date DATE NOT NULL, slot_start TIME NOT NULL, slot_end TIME NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('booked','confirmed','cancelled','reschedule_requested','completed')),
 CHECK(slot_end>slot_start)
);
CREATE TABLE IF NOT EXISTS waiting_list(
 waiting_id BIGSERIAL PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
 appliance TEXT NOT NULL, preferred_date DATE NOT NULL, preferred_slot TEXT,
 priority INTEGER NOT NULL DEFAULT 100,
 status TEXT NOT NULL DEFAULT 'waiting' CHECK(status IN ('waiting','assigned','removed'))
);
CREATE TABLE IF NOT EXISTS call_responses(
 response_id BIGSERIAL PRIMARY KEY, customer_id TEXT NOT NULL REFERENCES customers(customer_id),
 response_key TEXT, outcome TEXT NOT NULL CHECK(outcome IN ('confirmed','cancelled','reschedule_requested','no_answer','wrong_key','do_not_call')),
 called_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS final_schedule(
 assignment_id BIGSERIAL PRIMARY KEY, visit_id TEXT REFERENCES visits(visit_id),
 customer_id TEXT NOT NULL REFERENCES customers(customer_id),
 technician_id TEXT NOT NULL REFERENCES technicians(technician_id),
 slot_start TIMESTAMPTZ NOT NULL, slot_end TIMESTAMPTZ NOT NULL,
 source TEXT NOT NULL CHECK(source IN ('confirmed_visit','waiting_list')),
 CHECK(slot_end>slot_start),
 CONSTRAINT no_technician_double_booking EXCLUDE USING gist(
   technician_id WITH =, tstzrange(slot_start,slot_end,'[)') WITH &&
 )
);
-- Required demo query: tomorrow's technician schedule.
SELECT t.technician_id,t.full_name,fs.slot_start,fs.slot_end,c.full_name AS customer,fs.source
FROM final_schedule fs
JOIN technicians t ON t.technician_id=fs.technician_id
JOIN customers c ON c.customer_id=fs.customer_id
WHERE fs.slot_start::date=CURRENT_DATE+1
ORDER BY t.technician_id,fs.slot_start;
