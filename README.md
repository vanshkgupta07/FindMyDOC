# FindMyDOC
### Clean & Professional Doctor-Finder & Confirmed Appointment Booking Platform

FindMyDOC is a full-stack healthcare web application built with **Python Flask** and **server-rendered Jinja2 templates**, featuring a clean, minimalist design system based on **Sage Green and Crisp White** (Light Mode) and **Solid Black and Sage Green** (Dark Mode).

---

## 🌟 Key Features

### For Patients
- **City Search with Instant Autocomplete**: Enter any city (e.g., New York, Chicago, San Francisco) with dynamic suggestions backed by seed data.
- **Multidimensional Filters**: Filter by Medical Specialization, Doctor Type (Hospital-Affiliated vs. Private Practice), and Consultation Fee Range ($), with sorting by rating, experience, or price.
- **Doctor Profiles**: Comprehensive doctor details including qualifications, experience, hospital affiliation, clinic address, working days, daily hours, fee, and verified patient reviews.
- **Appointment Requests**: Submit consultation requests with health concerns/symptoms, preferred visit dates, and time windows.
- **Real-Time Patient Dashboard**: Track live status (`Pending`, `Confirmed`, `Rejected`, `Cancelled`), view doctor-assigned confirmed date & time slots, read clinical prep instructions, and cancel pending requests.

### For Doctors
- **Dedicated Doctor Portal**: Separate login, role verification, and access protection.
- **Interactive Dashboard**: View incoming patient requests with symptoms and contact details.
- **Accept with Date/Time Picker**: Confirm appointments by choosing an exact date and time slot with custom patient notes.
- **Double-Booking Collision Prevention**: The platform enforces validation that prevents a doctor from being double-booked on the same date and time slot.
- **Doctor Profile Management**: Edit credentials, hospital/clinic name, address, working days, daily consultation hours, fee, bio, and upload custom profile photos (stored locally in `/static/uploads`).

### Liquid Glassmorphism Design System
- Translucent frosted glass cards with `backdrop-filter: blur(20px) saturate(180%)`, soft inner highlights, and layered shadows.
- Animated fluid gradient background with morphing SVG blobs in healthcare teal, blue, and indigo tones.
- SVG noise texture overlay for genuine physical glass depth.
- Light-sweep glossy hover animations on cards and interactive elements.
- Full **Light & Dark mode** with smooth theme switcher persisted in `localStorage`.
- Fully responsive (mobile-first) with accessible color contrast and `prefers-reduced-motion` compliance.

---

## 🏗️ Clean Repository Architecture & Supabase Integration Guide

The application strictly implements the **Repository Pattern** (`BaseUserRepository`, `BaseDoctorRepository`, `BasePatientRepository`, `BaseAppointmentRepository`). All state is managed through the abstract interface, backed by Supabase cloud PostgreSQL (or in-memory data store seeded from `data/seed.json`).

### Plug-and-Play Supabase Switch
To connect to Supabase:
1. Run the database schema in your Supabase SQL Editor from `supabase_schema.sql`.
2. Configure credentials in `.env`:
   ```env
   DATA_BACKEND=supabase
   SUPABASE_URL="https://<your-project-id>.supabase.co"
   SUPABASE_KEY="<your-anon-or-service-role-key>"
   ```
3. Migrate seed data:
   ```bash
   python migrate_to_supabase.py
   ```

---

## 🚀 Setup & Run Instructions

### Prerequisites
- Python 3.10+ (Tested on Python 3.13)
- Pip

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```
The server will start at `http://127.0.0.1:5000`.

---

## 🔑 Demo Credentials

MediConnect is pre-seeded with 16 doctors across 6 cities, realistic patient records, and existing appointments:

| Role | Email | Password | Details |
| :--- | :--- | :--- | :--- |
| **Patient (Mariz)** | `mariz@mediconnect.com` | `Patient@123` | Pre-booked appointment with Dr. Jenkins |
| **Doctor (Dr. Sarah)** | `dr.sarah@mediconnect.com` | `Doctor@123` | Cardiologist at Mount Sinai, New York |
| **Doctor (Dr. Marcus)** | `dr.marcus@mediconnect.com` | `Doctor@123` | Dermatologist at Lumina Clinic, New York |
| **Doctor (Dr. Elena)** | `dr.elena@mediconnect.com` | `Doctor@123` | Pediatrician at UCSF, San Francisco |

*Tip: The Sign In page features one-click demo account auto-fill buttons for quick testing!*
