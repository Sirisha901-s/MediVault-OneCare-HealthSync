# 🏥 MediVault

A family medical records management web application built with Django.  
MediVault lets a family store and track all their health-related data in one place — doctor visits, prescriptions, test reports, hospital bills, and reminders — all under a single shared family account.

---

## 💡 About the Project

Managing health records for an entire family is messy — prescriptions get lost, follow-up dates are forgotten, and bills pile up in folders. MediVault solves this by giving families a simple, organized web app to maintain all their medical history digitally.

This project was built as a portfolio project during my IMCA final year, as part of an AI and Application Development course at CTTC Bhubaneswar.

---

## ⚙️ Tech Stack

| Layer        | Technology                        |
|--------------|-----------------------------------|
| Backend      | Python, Django                    |
| Database     | SQLite (default Django DB)        |
| Frontend     | HTML, Bootstrap 5                 |
| Templating   | Django Template Language (DTL)    |
| Auth         | Custom session-based login        |
| File Storage | Django FileField (local uploads)  |

---

## 🔑 How Authentication Works

MediVault does **not** use Django's built-in User model. Instead, it uses a custom family-based login system:

- When a family registers, a unique **Family ID** (e.g. `FAM-4829`) is auto-generated.
- The password is hashed using **SHA-256** before storing.
- Login is done using the Family ID + password, and the session stores the family's database ID.
- All data is scoped to the logged-in family — members from one family cannot access another family's data.

---

## 📁 Features

### 👨‍👩‍👧 Family Members
- Add multiple members to a family account
- Store name, relation, date of birth, blood group, allergies, chronic conditions, and emergency contact

### 🏥 Doctor Visits
- Log visits with doctor name, hospital, specialization, symptoms, diagnosis, and treatment
- Set a follow-up date — a **reminder is automatically created**

### 💊 Prescriptions
- Track medicines with dosage, frequency, timing, start/end dates, and prescribing doctor
- Mark prescriptions as active or inactive
- Dashboard shows count of currently active medicines

### 🧪 Test Reports
- Upload lab reports (PDF or image)
- Tag results as Normal or Abnormal
- Stores test name, type, date, lab name, and result summary

### 🧾 Hospital Bills
- Record bills with hospital name, date, amount, and description
- Track insurance claims and amount covered
- Upload bill files (PDF or image)

### 🔔 Reminders
- Set reminders for follow-ups, medicine refills, lab tests, and vaccinations
- Dashboard highlights **overdue reminders** in red and shows upcoming ones
- Mark reminders as done with one click

---

## 🗂️ Project Structure

---

## 🚀 Running Locally

```bash
# Clone the repo
git clone https://github.com/DevjeetMandal/medivault.git
cd medivault

# Install dependencies
pip install django

# Apply migrations
python manage.py migrate

# Start the server
python manage.py runserver
```

Then open `http://127.0.0.1:8000/` in your browser.

---

## 📌 Notes

- No external authentication library is used — login and sessions are handled manually.
- Uploaded files (reports, bills) are stored locally under Django's `MEDIA_ROOT`.
- The project uses SQLite for simplicity; can be swapped for PostgreSQL for production.

---

## 👤 Author

**Devjeet Mandal**  
IMCA Final Year
[GitHub](https://github.com/DevjeetMandal) • [LinkedIn](www.linkedin.com/in/devjeetmandal76577)
