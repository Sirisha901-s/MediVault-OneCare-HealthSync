from django.db import models
import random
import string



def generate_family_id():
    while True:
        code = "FAM-" + "".join(random.choices(string.digits, k=4))
        if not Family.objects.filter(family_id=code).exists():
            return code




class Family(models.Model):
    family_id = models.CharField(max_length=10, unique=True) 
    family_name = models.CharField(max_length=100)          
    password = models.CharField(max_length=128)            
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.family_name} ({self.family_id})"





class FamilyMember(models.Model):

    RELATION_CHOICES = [
        ("self", "Myself"),
        ("spouse", "Spouse"),
        ("father", "Father"),
        ("mother", "Mother"),
        ("son", "Son"),
        ("daughter", "Daughter"),
        ("brother", "Brother"),
        ("sister", "Sister"),
        ("grandfather", "Grandfather"),
        ("grandmother", "Grandmother"),
        ("other", "Other"),
    ]

    BLOOD_GROUP_CHOICES = [
        ("A+", "A+"), ("A-", "A-"),
        ("B+", "B+"), ("B-", "B-"),
        ("AB+", "AB+"), ("AB-", "AB-"),
        ("O+", "O+"), ("O-", "O-"),
        ("Unknown", "Unknown"),
    ]

    family = models.ForeignKey(Family, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    relation = models.CharField(max_length=20, choices=RELATION_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES, default="Unknown")
    allergies = models.TextField(blank=True)
    chronic_conditions = models.TextField(blank=True)
    emergency_contact = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return f"{self.name} ({self.get_relation_display()})"





class DoctorVisit(models.Model):

    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE)
    visit_date = models.DateField()
    doctor_name = models.CharField(max_length=100)
    hospital = models.CharField(max_length=150, blank=True)
    specialization = models.CharField(max_length=100, blank=True)
    symptoms = models.TextField(blank=True)
    diagnosis = models.TextField(blank=True)
    treatment = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.family_member.name} - Dr. {self.doctor_name} ({self.visit_date})"





class Prescription(models.Model):

    FREQUENCY_CHOICES = [
        ("Once a day", "Once a day"),
        ("Twice a day", "Twice a day"),
        ("Three times a day", "Three times a day"),
        ("As needed", "As needed (SOS)"),
        ("Weekly", "Weekly"),
        ("Other", "Other"),
    ]

    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE)
    medicine_name = models.CharField(max_length=150)
    dosage = models.CharField(max_length=50)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    timing = models.CharField(max_length=100, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    prescribed_by = models.CharField(max_length=100, blank=True)
    purpose = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.medicine_name} - {self.family_member.name}"





class TestReport(models.Model):

    REPORT_TYPE_CHOICES = [
        ("Blood Test", "Blood Test"),
        ("Urine Test", "Urine Test"),
        ("X-Ray", "X-Ray"),
        ("MRI", "MRI"),
        ("CT Scan", "CT Scan"),
        ("Ultrasound", "Ultrasound"),
        ("ECG", "ECG"),
        ("Other", "Other"),
    ]

    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE)
    test_name = models.CharField(max_length=150)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES, default="Other")
    test_date = models.DateField()
    lab_name = models.CharField(max_length=150, blank=True)
    result_summary = models.TextField(blank=True)
    is_normal = models.BooleanField(default=True)
    report_file = models.FileField(upload_to="reports/", null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.test_name} - {self.family_member.name} ({self.test_date})"





class HospitalBill(models.Model):

    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE)
    hospital_name = models.CharField(max_length=150)
    bill_date = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=200, blank=True)
    insurance_claimed = models.BooleanField(default=False)
    insurance_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bill_file = models.FileField(upload_to="bills/", null=True, blank=True)

    def __str__(self):
        return f"{self.hospital_name} - ₹{self.amount} ({self.bill_date})"





class Reminder(models.Model):

    REMINDER_TYPE_CHOICES = [
        ("Follow-up", "Doctor Follow-up"),
        ("Medicine Refill", "Medicine Refill"),
        ("Lab Test", "Lab Test"),
        ("Vaccination", "Vaccination"),
        ("Other", "Other"),
    ]

    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    reminder_type = models.CharField(max_length=20, choices=REMINDER_TYPE_CHOICES, default="Other")
    reminder_date = models.DateField()
    notes = models.TextField(blank=True)
    is_done = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} - {self.family_member.name} ({self.reminder_date})"

class MedicalExpense(models.Model):

    EXPENSE_TYPE_CHOICES = [
        ("Doctor Visit", "Doctor Visit"),
        ("Medicine", "Medicine"),
        ("Lab Test", "Lab Test"),
        ("Hospital", "Hospital"),
        ("Treatment", "Treatment"),
        ("Other", "Other"),
    ]

    family_member = models.ForeignKey(
        FamilyMember,
        on_delete=models.CASCADE,
        related_name="medical_expenses"
    )
    expense_date = models.DateField()
    expense_type = models.CharField(
        max_length=30,
        choices=EXPENSE_TYPE_CHOICES,
        default="Other"
    )
    description = models.CharField(max_length=200, blank=True)
    hospital_or_provider = models.CharField(max_length=150, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.family_member.name} - ₹{self.amount} ({self.expense_date})"