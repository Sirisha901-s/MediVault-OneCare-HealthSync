from django.shortcuts import render, redirect, get_object_or_404
# from .models import (
#     Family,
#     FamilyMember,
#     DoctorVisit,
#     Prescription,
#     TestReport,
#     HospitalBill,
#     Reminder,
#     MedicalExpense,
# )
from .models import (
    Family,
    FamilyMember,
    DoctorVisit,
    Prescription,
    TestReport,
    HospitalBill,
    Reminder,
    MedicalExpense,
)
from .models import generate_family_id
from datetime import date
import hashlib


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(entered_password, saved_password):
    return hashlib.sha256(entered_password.encode()).hexdigest() == saved_password





def create_family(request):
    if request.method == "POST":
        family_name = request.POST.get("family_name")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            return render(request, "create_family.html", {"error": "Passwords do not match!"})

        family = Family.objects.create(
            family_id=generate_family_id(),
            family_name=family_name,
            password=hash_password(password),
        )
        return render(request, "family_created.html", {"family": family})

    return render(request, "create_family.html")







def login_view(request):
    if request.method == "POST":
        family_id = request.POST.get("family_id").strip().upper()
        password = request.POST.get("password")

        try:
            family = Family.objects.get(family_id=family_id)
        except Family.DoesNotExist:
            return render(request, "login.html", {"error": "Family ID not found!"})

        if verify_password(password, family.password):
            request.session["family_id"] = family.id
            return redirect("dashboard")
        else:
            return render(request, "login.html", {"error": "Wrong password!"})

    return render(request, "login.html")


def logout_view(request):
    request.session.flush()
    return redirect("login")






def dashboard(request):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    members = FamilyMember.objects.filter(family=family)
    today = date.today()

    overdue = Reminder.objects.filter(family_member__family=family, is_done=False, reminder_date__lt=today)
    upcoming = Reminder.objects.filter(family_member__family=family, is_done=False, reminder_date__gte=today).order_by("reminder_date")[:5]
    active_medicines = Prescription.objects.filter(family_member__family=family, is_active=True).count()
    recent_visits = DoctorVisit.objects.filter(family_member__family=family).order_by("-visit_date")[:5]

    context = {
        "family": family,
        "members": members,
        "overdue": overdue,
        "upcoming": upcoming,
        "active_medicines": active_medicines,
        "recent_visits": recent_visits,
        "today": today,
    }
    return render(request, "dashboard.html", context)







def family_list(request):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    members = FamilyMember.objects.filter(family=family)
    return render(request, "family_list.html", {"members": members, "family": family})


def add_member(request):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])

    if request.method == "POST":
        FamilyMember.objects.create(
            family=family,
            name=request.POST.get("name"),
            relation=request.POST.get("relation"),
            date_of_birth=request.POST.get("date_of_birth") or None,
            blood_group=request.POST.get("blood_group"),
            allergies=request.POST.get("allergies"),
            chronic_conditions=request.POST.get("chronic_conditions"),
            emergency_contact=request.POST.get("emergency_contact"),
        )
        return redirect("family_list")

    return render(request, "member_form.html")


def edit_member(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        member.name = request.POST.get("name")
        member.relation = request.POST.get("relation")
        member.date_of_birth = request.POST.get("date_of_birth") or None
        member.blood_group = request.POST.get("blood_group")
        member.allergies = request.POST.get("allergies")
        member.chronic_conditions = request.POST.get("chronic_conditions")
        member.emergency_contact = request.POST.get("emergency_contact")
        member.save()
        return redirect("family_list")

    return render(request, "member_form.html", {"member": member})


def delete_member(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        member.delete()
        return redirect("family_list")

    return render(request, "confirm_delete.html", {"item": member, "type": "family member"})


def member_profile(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    visits = DoctorVisit.objects.filter(family_member=member).order_by("-visit_date")
    prescriptions = Prescription.objects.filter(family_member=member, is_active=True)
    reports = TestReport.objects.filter(family_member=member).order_by("-test_date")
    reminders = Reminder.objects.filter(family_member=member, is_done=False).order_by("reminder_date")
    bills = HospitalBill.objects.filter(family_member=member).order_by("-bill_date")

    context = {
        "member": member,
        "visits": visits,
        "prescriptions": prescriptions,
        "reports": reports,
        "reminders": reminders,
        "bills": bills,
    }
    return render(request, "member_profile.html", context)








def add_visit(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        follow_up = request.POST.get("follow_up_date") or None

        visit = DoctorVisit.objects.create(
            family_member=member,
            visit_date=request.POST.get("visit_date"),
            doctor_name=request.POST.get("doctor_name"),
            hospital=request.POST.get("hospital"),
            specialization=request.POST.get("specialization"),
            symptoms=request.POST.get("symptoms"),
            diagnosis=request.POST.get("diagnosis"),
            treatment=request.POST.get("treatment"),
            follow_up_date=follow_up,
            notes=request.POST.get("notes"),
        )

        if follow_up:
            Reminder.objects.create(
                family_member=member,
                title=f"Follow-up with Dr. {visit.doctor_name}",
                reminder_type="Follow-up",
                reminder_date=follow_up,
                notes=f"Follow-up for visit on {visit.visit_date}",
            )

        return redirect("member_profile", member_id=member.id)

    return render(request, "visit_form.html", {"member": member})


def edit_visit(request, visit_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    visit = get_object_or_404(DoctorVisit, pk=visit_id, family_member__family=family)

    if request.method == "POST":
        visit.visit_date = request.POST.get("visit_date")
        visit.doctor_name = request.POST.get("doctor_name")
        visit.hospital = request.POST.get("hospital")
        visit.specialization = request.POST.get("specialization")
        visit.symptoms = request.POST.get("symptoms")
        visit.diagnosis = request.POST.get("diagnosis")
        visit.treatment = request.POST.get("treatment")
        visit.follow_up_date = request.POST.get("follow_up_date") or None
        visit.notes = request.POST.get("notes")
        visit.save()
        return redirect("member_profile", member_id=visit.family_member.id)

    return render(request, "visit_form.html", {"member": visit.family_member, "visit": visit})


def delete_visit(request, visit_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    visit = get_object_or_404(DoctorVisit, pk=visit_id, family_member__family=family)
    member_id = visit.family_member.id

    if request.method == "POST":
        visit.delete()
        return redirect("member_profile", member_id=member_id)

    return render(request, "confirm_delete.html", {"item": visit, "type": "doctor visit"})








def add_prescription(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        Prescription.objects.create(
            family_member=member,
            medicine_name=request.POST.get("medicine_name"),
            dosage=request.POST.get("dosage"),
            frequency=request.POST.get("frequency"),
            timing=request.POST.get("timing"),
            start_date=request.POST.get("start_date"),
            end_date=request.POST.get("end_date") or None,
            prescribed_by=request.POST.get("prescribed_by"),
            purpose=request.POST.get("purpose"),
            is_active=True,
        )
        return redirect("member_profile", member_id=member.id)

    return render(request, "prescription_form.html", {"member": member})


def edit_prescription(request, prescription_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    prescription = get_object_or_404(Prescription, pk=prescription_id, family_member__family=family)

    if request.method == "POST":
        prescription.medicine_name = request.POST.get("medicine_name")
        prescription.dosage = request.POST.get("dosage")
        prescription.frequency = request.POST.get("frequency")
        prescription.timing = request.POST.get("timing")
        prescription.start_date = request.POST.get("start_date")
        prescription.end_date = request.POST.get("end_date") or None
        prescription.prescribed_by = request.POST.get("prescribed_by")
        prescription.purpose = request.POST.get("purpose")
        prescription.is_active = request.POST.get("is_active") == "on"
        prescription.save()
        return redirect("member_profile", member_id=prescription.family_member.id)

    return render(request, "prescription_form.html", {"member": prescription.family_member, "prescription": prescription})


def delete_prescription(request, prescription_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    prescription = get_object_or_404(Prescription, pk=prescription_id, family_member__family=family)
    member_id = prescription.family_member.id

    if request.method == "POST":
        prescription.delete()
        return redirect("member_profile", member_id=member_id)

    return render(request, "confirm_delete.html", {"item": prescription, "type": "prescription"})








def add_report(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        TestReport.objects.create(
            family_member=member,
            test_name=request.POST.get("test_name"),
            report_type=request.POST.get("report_type"),
            test_date=request.POST.get("test_date"),
            lab_name=request.POST.get("lab_name"),
            result_summary=request.POST.get("result_summary"),
            is_normal=request.POST.get("is_normal") == "on",
            report_file=request.FILES.get("report_file"),
            notes=request.POST.get("notes"),
        )
        return redirect("member_profile", member_id=member.id)

    return render(request, "report_form.html", {"member": member})


def edit_report(request, report_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    report = get_object_or_404(TestReport, pk=report_id, family_member__family=family)

    if request.method == "POST":
        report.test_name = request.POST.get("test_name")
        report.report_type = request.POST.get("report_type")
        report.test_date = request.POST.get("test_date")
        report.lab_name = request.POST.get("lab_name")
        report.result_summary = request.POST.get("result_summary")
        report.is_normal = request.POST.get("is_normal") == "on"
        report.notes = request.POST.get("notes")
        if request.FILES.get("report_file"):
            report.report_file = request.FILES.get("report_file")
        report.save()
        return redirect("member_profile", member_id=report.family_member.id)

    return render(request, "report_form.html", {"member": report.family_member, "report": report})


def delete_report(request, report_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    report = get_object_or_404(TestReport, pk=report_id, family_member__family=family)
    member_id = report.family_member.id

    if request.method == "POST":
        report.delete()
        return redirect("member_profile", member_id=member_id)

    return render(request, "confirm_delete.html", {"item": report, "type": "test report"})







def add_bill(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        HospitalBill.objects.create(
            family_member=member,
            hospital_name=request.POST.get("hospital_name"),
            bill_date=request.POST.get("bill_date"),
            amount=request.POST.get("amount"),
            description=request.POST.get("description"),
            insurance_claimed=request.POST.get("insurance_claimed") == "on",
            insurance_amount=request.POST.get("insurance_amount") or 0,
            bill_file=request.FILES.get("bill_file"),
        )
        return redirect("member_profile", member_id=member.id)

    return render(request, "bill_form.html", {"member": member})


def edit_bill(request, bill_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    bill = get_object_or_404(HospitalBill, pk=bill_id, family_member__family=family)

    if request.method == "POST":
        bill.hospital_name = request.POST.get("hospital_name")
        bill.bill_date = request.POST.get("bill_date")
        bill.amount = request.POST.get("amount")
        bill.description = request.POST.get("description")
        bill.insurance_claimed = request.POST.get("insurance_claimed") == "on"
        bill.insurance_amount = request.POST.get("insurance_amount") or 0
        if request.FILES.get("bill_file"):
            bill.bill_file = request.FILES.get("bill_file")
        bill.save()
        return redirect("member_profile", member_id=bill.family_member.id)

    return render(request, "bill_form.html", {"member": bill.family_member, "bill": bill})


def delete_bill(request, bill_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    bill = get_object_or_404(HospitalBill, pk=bill_id, family_member__family=family)
    member_id = bill.family_member.id

    if request.method == "POST":
        bill.delete()
        return redirect("member_profile", member_id=member_id)

    return render(request, "confirm_delete.html", {"item": bill, "type": "hospital bill"})







def add_reminder(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    member = get_object_or_404(FamilyMember, pk=member_id, family=family)

    if request.method == "POST":
        Reminder.objects.create(
            family_member=member,
            title=request.POST.get("title"),
            reminder_type=request.POST.get("reminder_type"),
            reminder_date=request.POST.get("reminder_date"),
            notes=request.POST.get("notes"),
        )
        return redirect("member_profile", member_id=member.id)

    return render(request, "reminder_form.html", {"member": member})


def edit_reminder(request, reminder_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    reminder = get_object_or_404(Reminder, pk=reminder_id, family_member__family=family)

    if request.method == "POST":
        reminder.title = request.POST.get("title")
        reminder.reminder_type = request.POST.get("reminder_type")
        reminder.reminder_date = request.POST.get("reminder_date")
        reminder.notes = request.POST.get("notes")
        reminder.save()
        return redirect("member_profile", member_id=reminder.family_member.id)

    return render(request, "reminder_form.html", {"member": reminder.family_member, "reminder": reminder})


def mark_done(request, reminder_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    reminder = get_object_or_404(Reminder, pk=reminder_id, family_member__family=family)
    reminder.is_done = True
    reminder.save()
    return redirect(request.META.get("HTTP_REFERER", "dashboard"))


def delete_reminder(request, reminder_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    reminder = get_object_or_404(Reminder, pk=reminder_id, family_member__family=family)
    member_id = reminder.family_member.id

    if request.method == "POST":
        reminder.delete()
        return redirect("member_profile", member_id=member_id)

    return render(request, "confirm_delete.html", {"item": reminder, "type": "reminder"})

from django.db.models import Sum


def medical_expenses(request):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])

    members = FamilyMember.objects.filter(family=family)

    expenses = MedicalExpense.objects.filter(
        family_member__family=family
    ).select_related("family_member").order_by("-expense_date")

    family_total = expenses.aggregate(
        total=Sum("amount")
    )["total"] or 0

    member_totals = []

    for member in members:
        total = MedicalExpense.objects.filter(
            family_member=member
        ).aggregate(total=Sum("amount"))["total"] or 0

        member_totals.append({
            "member": member,
            "total": total,
        })

    context = {
        "family": family,
        "members": members,
        "expenses": expenses,
        "family_total": family_total,
        "member_totals": member_totals,
    }

    return render(request, "medical_expenses.html", context)

def add_medical_expense(request):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])
    members = FamilyMember.objects.filter(family=family)

    if request.method == "POST":

        member_id = request.POST.get("family_member")

        member = get_object_or_404(
            FamilyMember,
            id=member_id,
            family=family
        )

        MedicalExpense.objects.create(
            family_member=member,
            expense_date=request.POST.get("expense_date"),
            expense_type=request.POST.get("expense_type"),
            description=request.POST.get("description"),
            hospital_or_provider=request.POST.get("hospital_or_provider"),
            amount=request.POST.get("amount"),
        )

        return redirect("medical_expenses")

    return render(
        request,
        "medical_expense_form.html",
        {
            "family": family,
            "members": members,
        }
    )

def edit_medical_expense(request, expense_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])

    expense = get_object_or_404(
        MedicalExpense,
        id=expense_id,
        family_member__family=family
    )

    members = FamilyMember.objects.filter(family=family)

    if request.method == "POST":

        member_id = request.POST.get("family_member")

        member = get_object_or_404(
            FamilyMember,
            id=member_id,
            family=family
        )

        expense.family_member = member
        expense.expense_date = request.POST.get("expense_date")
        expense.expense_type = request.POST.get("expense_type")
        expense.description = request.POST.get("description")
        expense.hospital_or_provider = request.POST.get("hospital_or_provider")
        expense.amount = request.POST.get("amount")

        expense.save()

        return redirect("medical_expenses")

    return render(
        request,
        "medical_expense_form.html",
        {
            "family": family,
            "members": members,
            "expense": expense,
        }
    )

def delete_medical_expense(request, expense_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])

    expense = get_object_or_404(
        MedicalExpense,
        id=expense_id,
        family_member__family=family
    )

    if request.method == "POST":
        expense.delete()
        return redirect("medical_expenses")

    return render(
        request,
        "confirm_delete.html",
        {
            "item": expense,
            "type": "medical expense"
        }
    )

def emergency_health_card(request, member_id):
    if not request.session.get("family_id"):
        return redirect("login")

    family = Family.objects.get(id=request.session["family_id"])

    member = get_object_or_404(
        FamilyMember,
        pk=member_id,
        family=family
    )

    current_medicines = Prescription.objects.filter(
        family_member=member,
        is_active=True
    ).order_by("medicine_name")

    context = {
        "member": member,
        "current_medicines": current_medicines,
    }

    return render(
        request,
        "emergency_health_card.html",
        context
    )