"""
Repository layer provider for FindMyDOC.
========================================
Supports two backends:
1. Supabase (cloud PostgreSQL database via supabase-py)
2. In-Memory (default zero-setup fallback, pre-seeded from data/seed.json)

To activate Supabase:
  Set environment variable DATA_BACKEND=supabase
  Set SUPABASE_URL="https://your-project.supabase.co"
  Set SUPABASE_KEY="your-anon-or-service-role-key"
"""

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from repositories.in_memory import (
    InMemoryUserRepository,
    InMemoryDoctorRepository,
    InMemoryPatientRepository,
    InMemoryAppointmentRepository,
    get_datastore
)

backend_choice = os.environ.get("DATA_BACKEND")
if not backend_choice:
    backend_choice = "supabase" if os.environ.get("SUPABASE_URL") else "memory"
backend_choice = backend_choice.strip().lower()

active_backend = "memory"
db_connection_error = None

# Try Supabase
if backend_choice == "supabase":
    sb_url = os.environ.get("SUPABASE_URL", "").strip()
    sb_key = os.environ.get("SUPABASE_KEY", "").strip()
    
    if not sb_url or "your-project-id" in sb_url or not sb_key or "your-anon" in sb_key:
        print("[FindMyDOC] Note: Supabase credentials in .env are placeholders. Please paste your actual URL & Key. Falling back to In-Memory repository.")
    else:
        try:
            from repositories.supabase_repository import (
                SupabaseUserRepository,
                SupabaseDoctorRepository,
                SupabasePatientRepository,
                SupabaseAppointmentRepository,
                SupabaseDatabaseClient
            )
            sb_client = SupabaseDatabaseClient.get_instance()
            # Verify connection
            sb_client.client.table("users").select("id").limit(1).execute()
            
            user_repo = SupabaseUserRepository(sb_client)
            doctor_repo = SupabaseDoctorRepository(sb_client)
            patient_repo = SupabasePatientRepository(sb_client)
            appointment_repo = SupabaseAppointmentRepository(sb_client)
            active_backend = "supabase"
            print("[FindMyDOC] Connected to Supabase PostgreSQL repository backend.")
        except Exception as e:
            db_connection_error = str(e)
            print(f"[FindMyDOC] Notice: Supabase connection failed ({e}). Falling back to In-Memory repository.")

# Fallback to In-Memory
if active_backend == "memory":
    user_repo = InMemoryUserRepository()
    doctor_repo = InMemoryDoctorRepository()
    patient_repo = InMemoryPatientRepository()
    appointment_repo = InMemoryAppointmentRepository()

use_supabase = (active_backend == "supabase")

__all__ = [
    "user_repo",
    "doctor_repo",
    "patient_repo",
    "appointment_repo",
    "get_datastore",
    "use_supabase",
    "active_backend",
    "db_connection_error"
]
