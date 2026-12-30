from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Department, Employee, Attendance, LeaveRequest, Payroll


class HRSystemTests(TestCase):
    def setUp(self):
        self.hr = get_user_model().objects.create_user("hr", password="demo-test-strong-123", is_staff=True)
        self.regular = get_user_model().objects.create_user("employee", password="demo-test-strong-123")
        self.other = get_user_model().objects.create_user("other", password="demo-test-strong-123")
        self.dept = Department.objects.create(name="Engineering")
        self.emp = Employee.objects.create(employee_id="EMP101", first_name="Test", last_name="Employee",
            email="test@example.com", designation="Developer", department=self.dept, monthly_salary=10000,
            user=self.regular)
        self.other_emp = Employee.objects.create(employee_id="EMP102", first_name="Other", email="other@example.com",
            designation="Analyst", department=self.dept, monthly_salary=20000, user=self.other)
        self.today = timezone.localdate()

    def test_requires_login(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)

    def test_login_and_logout(self):
        self.assertEqual(self.client.post(reverse("login"), {"username":"hr","password":"demo-test-strong-123"}).status_code,302)
        self.assertContains(self.client.get(reverse("dashboard")), "Dashboard")
        self.assertEqual(self.client.post(reverse("logout")).status_code,302)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code,302)

    def test_dashboard_and_all_lists(self):
        self.client.force_login(self.hr)
        self.assertContains(self.client.get(reverse("dashboard")), "Active employees")
        for section in ("employees", "departments", "attendance", "leaves", "payroll"):
            self.assertEqual(self.client.get(reverse("records", args=[section])).status_code, 200)
            self.assertEqual(self.client.get(reverse("edit_record", args=[section])).status_code, 200)

    def test_employee_add_edit_delete_search(self):
        self.client.force_login(self.hr)
        data={"employee_id":"EMP103","first_name":"New","last_name":"Employee","email":"new@example.com",
              "department":self.dept.pk,"designation":"Engineer","joined_on":self.today,"monthly_salary":"15000","status":"active"}
        self.assertEqual(self.client.post(reverse("edit_record",args=["employees"]),data).status_code,302)
        emp=Employee.objects.get(employee_id="EMP103")
        data["designation"]="Software Engineer"
        self.assertEqual(self.client.post(reverse("edit_record",args=["employees",emp.pk]),data).status_code,302)
        emp.refresh_from_db()
        self.assertEqual(emp.designation,"Software Engineer")
        self.assertContains(self.client.get(reverse("records",args=["employees"]),{"q":"EMP103"}),"New Employee")
        self.assertEqual(self.client.post(reverse("delete_record",args=["employees",emp.pk])).status_code,302)
        self.assertFalse(Employee.objects.filter(pk=emp.pk).exists())

    def test_attendance_duplicate_and_future_rejected(self):
        self.client.force_login(self.hr)
        url=reverse("edit_record",args=["attendance"])
        payload={"employee":self.emp.pk,"date":self.today,"status":"present"}
        self.assertEqual(self.client.post(url,payload).status_code,302)
        self.assertEqual(self.client.post(url,payload).status_code,200)
        self.assertEqual(Attendance.objects.count(),1)
        self.assertContains(self.client.post(url,{**payload,"date":self.today+timedelta(days=1)}),"future date")

    def test_employee_leave_and_hr_approval(self):
        self.client.force_login(self.regular)
        url=reverse("apply_leave")
        data={"leave_type":"casual","start_date":self.today+timedelta(days=1),"end_date":self.today+timedelta(days=2),"reason":"Appointment"}
        self.assertEqual(self.client.post(url,data).status_code,302)
        leave=LeaveRequest.objects.get()
        self.assertEqual(leave.employee,self.emp)
        self.assertEqual(leave.days,2)
        self.assertEqual(self.client.post(url,data).status_code,200)
        decision=reverse("decide_leave",args=[leave.pk,"approved"])
        self.assertEqual(self.client.post(decision).status_code,403)
        self.client.force_login(self.hr)
        self.assertEqual(self.client.get(decision).status_code,405)
        self.assertEqual(self.client.post(decision).status_code,302)
        leave.refresh_from_db()
        self.assertEqual(leave.status,"approved")

    def test_payroll_calculation_and_validation(self):
        self.client.force_login(self.hr)
        url=reverse("edit_record",args=["payroll"])
        data={"employee":self.emp.pk,"month":self.today.replace(day=1),"basic_salary":"10000","allowances":"1000","deductions":"500","paid":"on"}
        self.assertEqual(self.client.post(url,data).status_code,302)
        self.assertEqual(Payroll.objects.get().net_salary,Decimal("10500"))
        self.assertEqual(self.client.post(url,data).status_code,200)
        self.assertContains(self.client.post(url,{**data,"employee":self.other_emp.pk,"deductions":"12000"}),"cannot exceed")

    def test_employee_permissions_and_profile(self):
        self.client.force_login(self.regular)
        self.assertContains(self.client.get(reverse("portal")),"Test Employee")
        self.assertEqual(self.client.get(reverse("records",args=["employees"])).status_code,403)
        self.assertEqual(self.client.get(reverse("employee_detail",args=[self.other_emp.pk])).status_code,403)
        self.assertEqual(self.client.get(reverse("export_records",args=["payroll"])).status_code,403)

    def test_csv_export_and_protected_department(self):
        self.client.force_login(self.hr)
        response=self.client.get(reverse("export_records",args=["employees"]))
        self.assertIn("text/csv",response["Content-Type"])
        self.assertIn("EMP101",response.content.decode("utf-8-sig"))
        self.assertEqual(self.client.post(reverse("delete_record",args=["departments",self.dept.pk])).status_code,302)
        self.assertTrue(Department.objects.filter(pk=self.dept.pk).exists())
