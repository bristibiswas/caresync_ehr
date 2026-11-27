-- Synthetic data only. Placeholder password hashes; real hashing comes in the auth phase.
INSERT INTO users (email, password_hash, role_id) VALUES
    ('dr.mehta@caresync.test', 'placeholder', (SELECT id FROM roles WHERE name = 'doctor')),
    ('dr.iyer@caresync.test',  'placeholder', (SELECT id FROM roles WHERE name = 'doctor')),
    ('desk@caresync.test',     'placeholder', (SELECT id FROM roles WHERE name = 'receptionist'));

INSERT INTO doctors (user_id, first_name, last_name, specialization, license_number) VALUES
    ((SELECT id FROM users WHERE email = 'dr.mehta@caresync.test'), 'Rohan', 'Mehta', 'Cardiology',  'LIC-1001'),
    ((SELECT id FROM users WHERE email = 'dr.iyer@caresync.test'),  'Nisha', 'Iyer',  'Dermatology', 'LIC-1002');

INSERT INTO patients (mrn, first_name, last_name, date_of_birth, gender, phone) VALUES
    ('MRN-0001', 'Asha',   'Rao',  '1985-03-14', 'female', '9000000001'),
    ('MRN-0002', 'Vikram', 'Sen',  '1972-11-02', 'male',   '9000000002'),
    ('MRN-0003', 'Meera',  'Das',  '1998-07-21', 'female', '9000000003'),
    ('MRN-0004', 'Karan',  'Bose', '1960-01-30', 'male',   '9000000004');

INSERT INTO appointments (patient_id, doctor_id, start_time, end_time, reason) VALUES
    ((SELECT id FROM patients WHERE mrn = 'MRN-0001'),
     (SELECT id FROM doctors WHERE license_number = 'LIC-1001'),
     '2026-12-01 10:00+05:30', '2026-12-01 10:30+05:30', 'Chest discomfort follow-up'),
    ((SELECT id FROM patients WHERE mrn = 'MRN-0002'),
     (SELECT id FROM doctors WHERE license_number = 'LIC-1001'),
     '2026-12-01 10:30+05:30', '2026-12-01 11:00+05:30', 'Blood pressure review'),
    ((SELECT id FROM patients WHERE mrn = 'MRN-0003'),
     (SELECT id FROM doctors WHERE license_number = 'LIC-1002'),
     '2026-12-01 11:00+05:30', '2026-12-01 11:30+05:30', 'Skin rash'),
    ((SELECT id FROM patients WHERE mrn = 'MRN-0004'),
     (SELECT id FROM doctors WHERE license_number = 'LIC-1001'),
     '2026-12-02 09:00+05:30', '2026-12-02 09:30+05:30', 'Routine check');