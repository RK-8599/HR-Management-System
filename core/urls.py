from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("portal/", views.portal, name="portal"),
    path("portal/request-leave/", views.apply_leave, name="apply_leave"),
    path("employees/<int:pk>/profile/", views.employee_detail, name="employee_detail"),
    path("leaves/<int:pk>/decision/<str:decision>/", views.decide_leave, name="decide_leave"),
    path("records/<str:section>/", views.records, name="records"),
    path("records/<str:section>/export/", views.export_records, name="export_records"),
    path("records/<str:section>/add/", views.edit_record, name="edit_record"),
    path("records/<str:section>/<int:pk>/edit/", views.edit_record, name="edit_record"),
    path("records/<str:section>/<int:pk>/delete/", views.delete_record, name="delete_record"),
]
