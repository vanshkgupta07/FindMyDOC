-- =======================================================
-- FindMyDOC - Supabase Database Schema & Permissions Fix
-- Run this script in your Supabase SQL Editor:
-- Dashboard -> SQL Editor -> New Query -> Paste & Run (Ctrl+Enter)
-- =======================================================

-- 1. Users Table
CREATE TABLE IF NOT EXISTS public.users (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    city TEXT,
    role TEXT NOT NULL,
    avatar TEXT,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Doctors Table
CREATE TABLE IF NOT EXISTS public.doctors (
    id TEXT PRIMARY KEY,
    user_id TEXT REFERENCES public.users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    avatar TEXT,
    specialization TEXT NOT NULL,
    qualifications TEXT,
    experience_years INTEGER DEFAULT 0,
    doctor_type TEXT DEFAULT 'Hospital',
    hospital_or_clinic_name TEXT,
    address TEXT,
    city TEXT NOT NULL,
    consultation_fee NUMERIC(10, 2) DEFAULT 0,
    working_days TEXT,
    timings TEXT,
    about TEXT,
    rating NUMERIC(3, 2) DEFAULT 5.0,
    review_count INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Patients Table (Includes avatar)
CREATE TABLE IF NOT EXISTS public.patients (
    id TEXT PRIMARY KEY,
    user_id TEXT REFERENCES public.users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    city TEXT,
    avatar TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- If patients table already exists without avatar, add it:
ALTER TABLE public.patients ADD COLUMN IF NOT EXISTS avatar TEXT;

-- 4. Appointments Table
CREATE TABLE IF NOT EXISTS public.appointments (
    id TEXT PRIMARY KEY,
    patient_id TEXT NOT NULL,
    patient_name TEXT,
    patient_email TEXT,
    patient_phone TEXT,
    doctor_id TEXT NOT NULL,
    doctor_name TEXT,
    doctor_specialization TEXT,
    hospital_or_clinic TEXT,
    city TEXT,
    preferred_date TEXT NOT NULL,
    preferred_time TEXT NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'Pending',
    assigned_date TEXT,
    assigned_time TEXT,
    doctor_notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. Disable Row Level Security (RLS)
ALTER TABLE public.users DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.doctors DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.patients DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.appointments DISABLE ROW LEVEL SECURITY;

-- 6. Grant Full Permissions to anon and authenticated roles
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;
GRANT ALL ON TABLE public.users TO anon, authenticated, service_role;
GRANT ALL ON TABLE public.doctors TO anon, authenticated, service_role;
GRANT ALL ON TABLE public.patients TO anon, authenticated, service_role;
GRANT ALL ON TABLE public.appointments TO anon, authenticated, service_role;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated, service_role;

-- 7. Indexes for performance
CREATE INDEX IF NOT EXISTS idx_doctors_city_spec ON public.doctors(city, specialization);
CREATE INDEX IF NOT EXISTS idx_doctors_user_id ON public.doctors(user_id);
CREATE INDEX IF NOT EXISTS idx_patients_user_id ON public.patients(user_id);
CREATE INDEX IF NOT EXISTS idx_appointments_doctor ON public.appointments(doctor_id, status);
CREATE INDEX IF NOT EXISTS idx_appointments_patient ON public.appointments(patient_id);
