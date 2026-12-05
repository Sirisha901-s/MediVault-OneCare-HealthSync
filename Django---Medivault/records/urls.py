from django.urls import path
from . import views

urlpatterns = [

    path("", views.login_view, name="login"),
    path("create/", views.create_family, name="create_family"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("family/", views.family_list, name="family_list"),
    path("family/add/", views.add_member, name="add_member"),
    path("family/<int:member_id>/edit/", views.edit_member, name="edit_member"),
    path("family/<int:member_id>/delete/", views.delete_member, name="delete_member"),
    path("family/<int:member_id>/profile/", views.member_profile, name="member_profile"),
    path(
    "family/<int:member_id>/emergency-card/",
    views.emergency_health_card,
    name="emergency_health_card"
),
    path("family/<int:member_id>/visits/add/", views.add_visit, name="add_visit"),
    path("visits/<int:visit_id>/edit/", views.edit_visit, name="edit_visit"),
    path("visits/<int:visit_id>/delete/", views.delete_visit, name="delete_visit"),
    path("family/<int:member_id>/prescriptions/add/", views.add_prescription, name="add_prescription"),
    path("prescriptions/<int:prescription_id>/edit/", views.edit_prescription, name="edit_prescription"),
    path("prescriptions/<int:prescription_id>/delete/", views.delete_prescription, name="delete_prescription"),
    path("family/<int:member_id>/reports/add/", views.add_report, name="add_report"),
    path("reports/<int:report_id>/edit/", views.edit_report, name="edit_report"),
    path("reports/<int:report_id>/delete/", views.delete_report, name="delete_report"),
    path("family/<int:member_id>/bills/add/", views.add_bill, name="add_bill"),
    path("bills/<int:bill_id>/edit/", views.edit_bill, name="edit_bill"),
    path("bills/<int:bill_id>/delete/", views.delete_bill, name="delete_bill"),
    path("expenses/", views.medical_expenses, name="medical_expenses"),
path("expenses/add/", views.add_medical_expense, name="add_medical_expense"),
path("expenses/<int:expense_id>/edit/", views.edit_medical_expense, name="edit_medical_expense"),
path("expenses/<int:expense_id>/delete/", views.delete_medical_expense, name="delete_medical_expense"),
    path("family/<int:member_id>/reminders/add/", views.add_reminder, name="add_reminder"),
    path("reminders/<int:reminder_id>/edit/", views.edit_reminder, name="edit_reminder"),
    path("reminders/<int:reminder_id>/done/", views.mark_done, name="mark_done"),
    path("reminders/<int:reminder_id>/delete/", views.delete_reminder, name="delete_reminder"),
]
