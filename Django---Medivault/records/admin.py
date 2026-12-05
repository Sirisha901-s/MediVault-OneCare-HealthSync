from django.contrib import admin
from .models import Family, FamilyMember, DoctorVisit, Prescription, TestReport, HospitalBill, Reminder

admin.site.register(Family)
admin.site.register(FamilyMember)
admin.site.register(DoctorVisit)
admin.site.register(Prescription)
admin.site.register(TestReport)
admin.site.register(HospitalBill)
admin.site.register(Reminder)
