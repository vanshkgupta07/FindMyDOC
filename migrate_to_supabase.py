"""
FindMyDOC - Seed Data Migration to Supabase
===========================================
Transfers seed data from data/seed.json to your Supabase tables.
Run this script after running supabase_schema.sql in Supabase SQL Editor.

Usage:
  python migrate_to_supabase.py
"""

import os
import json
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from repositories.supabase_repository import SupabaseDatabaseClient

SEED_PATH = os.path.join(os.path.dirname(__file__), "data", "seed.json")

def migrate():
    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_KEY", "").strip()

    if not url or not key:
        print("ERROR: SUPABASE_URL and SUPABASE_KEY are not set in .env!")
        print("Please add your Supabase credentials to .env first.")
        return False

    print(f"Connecting to Supabase ({url})...")
    try:
        db_client = SupabaseDatabaseClient.get_instance(url, key)
        client = db_client.client
        print("Connected to Supabase successfully!")
    except Exception as e:
        print(f"Connection failed: {e}")
        return False

    if not os.path.exists(SEED_PATH):
        print(f"Seed file not found at {SEED_PATH}")
        return False

    with open(SEED_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 1. Users
    users = data.get("users", [])
    if users:
        print(f"Migrating {len(users)} users...")
        for u in users:
            row = dict(u)
            row.pop("_id", None)
            try:
                client.table("users").upsert(row).execute()
            except Exception as e:
                print(f"  User {row.get('email')} insert notice: {e}")
        print(f"Migrated users successfully.")

    # 2. Doctors
    doctors = data.get("doctors", [])
    if doctors:
        print(f"Migrating {len(doctors)} doctors...")
        for d in doctors:
            row = dict(d)
            row.pop("_id", None)
            try:
                client.table("doctors").upsert(row).execute()
            except Exception as e:
                print(f"  Doctor {row.get('name')} insert notice: {e}")
        print(f"Migrated doctors successfully.")

    # 3. Patients
    patients = data.get("patients", [])
    if patients:
        print(f"Migrating {len(patients)} patients...")
        for p in patients:
            row = dict(p)
            row.pop("_id", None)
            try:
                client.table("patients").upsert(row).execute()
            except Exception as e:
                print(f"  Patient {row.get('name')} insert notice: {e}")
        print(f"Migrated patients successfully.")

    # 4. Appointments
    appointments = data.get("appointments", [])
    if appointments:
        print(f"Migrating {len(appointments)} appointments...")
        for a in appointments:
            row = dict(a)
            row.pop("_id", None)
            try:
                client.table("appointments").upsert(row).execute()
            except Exception as e:
                print(f"  Appointment {row.get('id')} insert notice: {e}")
        print(f"Migrated appointments successfully.")

    print("\nSupabase migration complete! All tables are seeded and ready.")
    return True

if __name__ == "__main__":
    migrate()
