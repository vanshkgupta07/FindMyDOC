"""
Supabase Repository Implementation for FindMyDOC using supabase-py.
==================================================================
Provides cloud PostgreSQL persistence for users, doctors, patients,
and appointments hosted on Supabase.
"""

import os
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from supabase import create_client, Client

from repositories.base import (
    BaseUserRepository,
    BaseDoctorRepository,
    BasePatientRepository,
    BaseAppointmentRepository
)

class SupabaseDatabaseClient:
    """Singleton Supabase Client wrapper."""
    _instance = None

    def __init__(self, url: Optional[str] = None, key: Optional[str] = None):
        self.url = (url or os.environ.get("SUPABASE_URL", "")).strip()
        self.key = (key or os.environ.get("SUPABASE_KEY", "")).strip()
        
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be configured in environment.")

        self.client: Client = create_client(self.url, self.key)

    @classmethod
    def get_instance(cls, url: Optional[str] = None, key: Optional[str] = None):
        if cls._instance is None:
            cls._instance = cls(url, key)
        return cls._instance


class SupabaseUserRepository(BaseUserRepository):
    def __init__(self, db_client: Optional[SupabaseDatabaseClient] = None):
        self.db_client = db_client or SupabaseDatabaseClient.get_instance()
        self.client = self.db_client.client

    def get_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        res = self.client.table("users").select("*").eq("id", str(user_id)).execute()
        return res.data[0] if res.data else None

    def get_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        target = email.strip().lower()
        res = self.client.table("users").select("*").ilike("email", target).execute()
        return res.data[0] if res.data else None

    def create(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        user_id = user_data.get("id") or f"u-{uuid.uuid4().hex[:8]}"
        new_user = dict(user_data)
        new_user["id"] = user_id
        new_user["email"] = new_user.get("email", "").strip().lower()
        new_user.setdefault("created_at", datetime.utcnow().isoformat() + "Z")
        new_user.pop("_id", None)
        
        res = self.client.table("users").insert(new_user).execute()
        return res.data[0] if res.data else new_user

    def update(self, user_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        clean_updates = {k: v for k, v in updates.items() if k not in ["_id", "id"]}
        res = self.client.table("users").update(clean_updates).eq("id", str(user_id)).execute()
        return res.data[0] if res.data else None


class SupabaseDoctorRepository(BaseDoctorRepository):
    def __init__(self, db_client: Optional[SupabaseDatabaseClient] = None):
        self.db_client = db_client or SupabaseDatabaseClient.get_instance()
        self.client = self.db_client.client

    def get_by_id(self, doctor_id: str) -> Optional[Dict[str, Any]]:
        res = self.client.table("doctors").select("*").eq("id", str(doctor_id)).execute()
        return res.data[0] if res.data else None

    def get_by_user_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        res = self.client.table("doctors").select("*").eq("user_id", str(user_id)).execute()
        return res.data[0] if res.data else None

    def search(
        self,
        city: Optional[str] = None,
        specialization: Optional[str] = None,
        doctor_type: Optional[str] = None,
        min_fee: Optional[float] = None,
        max_fee: Optional[float] = None,
        sort_by: Optional[str] = None,
        search_term: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        query = self.client.table("doctors").select("*")

        if city and city.strip():
            query = query.ilike("city", city.strip())

        if specialization and specialization.strip() and specialization != "all":
            query = query.ilike("specialization", specialization.strip())

        if doctor_type and doctor_type.strip() and doctor_type != "all":
            query = query.ilike("doctor_type", doctor_type.strip())

        if min_fee is not None:
            query = query.gte("consultation_fee", float(min_fee))

        if max_fee is not None:
            query = query.lte("consultation_fee", float(max_fee))

        if search_term and search_term.strip():
            st = search_term.strip()
            query = query.or_(
                f"name.ilike.%{st}%,specialization.ilike.%{st}%,hospital_or_clinic_name.ilike.%{st}%,about.ilike.%{st}%"
            )

        if sort_by == "rating":
            query = query.order("rating", desc=True).order("review_count", desc=True)
        elif sort_by == "experience":
            query = query.order("experience_years", desc=True)
        elif sort_by == "fee_asc":
            query = query.order("consultation_fee", desc=False)
        elif sort_by == "fee_desc":
            query = query.order("consultation_fee", desc=True)
        else:
            query = query.order("rating", desc=True)

        res = query.execute()
        return res.data or []

    def get_all_cities(self) -> List[str]:
        default_cities = [
            "Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad",
            "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Surat"
        ]
        try:
            res = self.client.table("doctors").select("city").execute()
            cities = {r["city"] for r in (res.data or []) if r.get("city")}
            cities.update(default_cities)
            return sorted(list(cities))
        except Exception:
            return sorted(default_cities)

    def get_all_specializations(self) -> List[str]:
        default_specs = [
            "Cardiology", "Dermatology", "Pediatrics", "Orthopedics",
            "Neurology", "General Medicine", "Gynecology", "Gastroenterology"
        ]
        try:
            res = self.client.table("doctors").select("specialization").execute()
            specs = {r["specialization"] for r in (res.data or []) if r.get("specialization")}
            specs.update(default_specs)
            return sorted(list(specs))
        except Exception:
            return sorted(default_specs)

    def create(self, doctor_data: Dict[str, Any]) -> Dict[str, Any]:
        doc_id = doctor_data.get("id") or f"doc-{uuid.uuid4().hex[:8]}"
        new_doc = dict(doctor_data)
        new_doc["id"] = doc_id
        new_doc.setdefault("rating", 5.0)
        new_doc.setdefault("review_count", 1)
        new_doc.setdefault("created_at", datetime.utcnow().isoformat() + "Z")
        new_doc.pop("_id", None)
        
        res = self.client.table("doctors").insert(new_doc).execute()
        return res.data[0] if res.data else new_doc

    def update(self, doctor_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        clean_updates = {k: v for k, v in updates.items() if k not in ["_id", "id"]}
        res = self.client.table("doctors").update(clean_updates).eq("id", str(doctor_id)).execute()
        return res.data[0] if res.data else None


class SupabasePatientRepository(BasePatientRepository):
    def __init__(self, db_client: Optional[SupabaseDatabaseClient] = None):
        self.db_client = db_client or SupabaseDatabaseClient.get_instance()
        self.client = self.db_client.client

    def get_by_id(self, patient_id: str) -> Optional[Dict[str, Any]]:
        res = self.client.table("patients").select("*").eq("id", str(patient_id)).execute()
        return res.data[0] if res.data else None

    def get_by_user_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        res = self.client.table("patients").select("*").eq("user_id", str(user_id)).execute()
        return res.data[0] if res.data else None

    def create(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        pat_id = patient_data.get("id") or f"pat-{uuid.uuid4().hex[:8]}"
        new_pat = dict(patient_data)
        new_pat["id"] = pat_id
        new_pat.setdefault("created_at", datetime.utcnow().isoformat() + "Z")
        new_pat.pop("_id", None)
        
        res = self.client.table("patients").insert(new_pat).execute()
        return res.data[0] if res.data else new_pat

    def update(self, patient_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        clean_updates = {k: v for k, v in updates.items() if k not in ["_id", "id"]}
        res = self.client.table("patients").update(clean_updates).eq("id", str(patient_id)).execute()
        return res.data[0] if res.data else None


class SupabaseAppointmentRepository(BaseAppointmentRepository):
    def __init__(self, db_client: Optional[SupabaseDatabaseClient] = None):
        self.db_client = db_client or SupabaseDatabaseClient.get_instance()
        self.client = self.db_client.client

    def get_by_id(self, appointment_id: str) -> Optional[Dict[str, Any]]:
        res = self.client.table("appointments").select("*").eq("id", str(appointment_id)).execute()
        return res.data[0] if res.data else None

    def get_by_patient_id(self, patient_id: str) -> List[Dict[str, Any]]:
        res = self.client.table("appointments").select("*").eq("patient_id", str(patient_id)).order("created_at", desc=True).execute()
        return res.data or []

    def get_by_doctor_id(self, doctor_id: str) -> List[Dict[str, Any]]:
        res = self.client.table("appointments").select("*").eq("doctor_id", str(doctor_id)).order("created_at", desc=True).execute()
        return res.data or []

    def create(self, appointment_data: Dict[str, Any]) -> Dict[str, Any]:
        apt_id = appointment_data.get("id") or f"apt-{uuid.uuid4().hex[:8]}"
        new_apt = dict(appointment_data)
        new_apt["id"] = apt_id
        new_apt.setdefault("status", "Pending")
        new_apt.setdefault("created_at", datetime.utcnow().isoformat() + "Z")
        new_apt.setdefault("assigned_date", None)
        new_apt.setdefault("assigned_time", None)
        new_apt.setdefault("doctor_notes", None)
        new_apt.pop("_id", None)
        
        res = self.client.table("appointments").insert(new_apt).execute()
        return res.data[0] if res.data else new_apt

    def update_status(
        self,
        appointment_id: str,
        status: str,
        assigned_date: Optional[str] = None,
        assigned_time: Optional[str] = None,
        doctor_notes: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        updates = {"status": status}
        if assigned_date is not None:
            updates["assigned_date"] = assigned_date
        if assigned_time is not None:
            updates["assigned_time"] = assigned_time
        if doctor_notes is not None:
            updates["doctor_notes"] = doctor_notes

        res = self.client.table("appointments").update(updates).eq("id", str(appointment_id)).execute()
        return res.data[0] if res.data else None

    def cancel_by_patient(self, appointment_id: str, patient_id: str) -> bool:
        res = self.client.table("appointments").select("*").eq("id", str(appointment_id)).execute()
        if not res.data:
            return False
        doc = res.data[0]
        if doc.get("patient_id") == patient_id and doc.get("status") in ["Pending", "Confirmed"]:
            self.client.table("appointments").update({"status": "Cancelled"}).eq("id", str(appointment_id)).execute()
            return True
        return False

    def is_slot_booked(
        self,
        doctor_id: str,
        assigned_date: str,
        assigned_time: str,
        exclude_appointment_id: Optional[str] = None
    ) -> bool:
        """Double-booking collision prevention for Confirmed appointments."""
        query = (
            self.client.table("appointments")
            .select("id")
            .eq("doctor_id", str(doctor_id))
            .eq("status", "Confirmed")
            .eq("assigned_date", assigned_date.strip())
            .ilike("assigned_time", assigned_time.strip())
        )
        if exclude_appointment_id:
            query = query.neq("id", str(exclude_appointment_id))

        res = query.execute()
        return len(res.data or []) > 0
