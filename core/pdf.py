"""Payslip PDF generation (reportlab). Pure-Python, no system libraries."""
from io import BytesIO

from django.conf import settings
from django.http import FileResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

CUR = settings.CURRENCY_SYMBOL
INK = colors.HexColor("#141a2e")
MUTED = colors.HexColor("#656d82")
BRAND = colors.HexColor("#4f46e5")
LINE = colors.HexColor("#e6e8f0")


def _money(v):
    return f"{CUR}{v:,.2f}"


def render_payslip(payroll):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    emp = payroll.employee
    x = 20 * mm
    y = h - 24 * mm

    c.setFillColor(BRAND)
    c.roundRect(x, y - 2 * mm, 11 * mm, 11 * mm, 3, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 15)
    c.drawCentredString(x + 5.5 * mm, y + 1.2 * mm, "P")
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x + 15 * mm, y + 3 * mm, "PeopleHub HR Suite")
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 10)
    c.drawString(x + 15 * mm, y - 1.5 * mm, "Payslip")
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(w - 20 * mm, y + 3 * mm, payroll.month.strftime("%B %Y"))
    c.setFillColor(colors.HexColor("#0f7a53") if payroll.paid else colors.HexColor("#9a6400"))
    c.setFont("Helvetica-Bold", 9)
    c.drawRightString(w - 20 * mm, y - 1.5 * mm, "PAID" if payroll.paid else "UNPAID")

    y -= 14 * mm
    c.setStrokeColor(LINE)
    c.line(x, y, w - 20 * mm, y)
    y -= 9 * mm

    c.setFillColor(MUTED); c.setFont("Helvetica", 8)
    c.drawString(x, y, "EMPLOYEE")
    c.drawString(x + 90 * mm, y, "DETAILS")
    y -= 5 * mm
    c.setFillColor(INK); c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y, emp.full_name)
    c.setFont("Helvetica", 9); c.setFillColor(MUTED)
    c.drawString(x + 90 * mm, y, f"ID: {emp.employee_id}")
    y -= 5 * mm
    c.setFont("Helvetica", 9); c.setFillColor(MUTED)
    c.drawString(x, y, f"{emp.designation} · {emp.department.name}")
    c.drawString(x + 90 * mm, y, f"Department: {emp.department.name}")

    y -= 12 * mm
    earnings = [("Basic salary", payroll.basic_salary), ("Allowances", payroll.allowances)]
    deductions = [("Deductions", payroll.deductions)] if payroll.deductions else []
    for line in payroll.lines.all():
        (earnings if line.kind == "earning" else deductions).append((line.name, line.amount))
    statutory = getattr(payroll, "statutory", None)
    employer_rows = []
    if statutory:
        if statutory.pf_employee:
            deductions.append(("Provident Fund (employee)", statutory.pf_employee))
        if statutory.esi_applicable:
            deductions.append(("ESI (employee)", statutory.esi_employee))
        if statutory.professional_tax:
            deductions.append(("Professional tax", statutory.professional_tax))
        if statutory.tds:
            deductions.append((f"TDS (income tax · {statutory.regime} regime)", statutory.tds))
        if statutory.pf_employer_epf or statutory.pf_employer_eps:
            employer_rows += [("Provident Fund — EPF", statutory.pf_employer_epf),
                              ("Pension — EPS", statutory.pf_employer_eps)]
        if statutory.esi_applicable:
            employer_rows.append(("ESI (employer)", statutory.esi_employer))

    def section(title, rows, start_y):
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 10)
        c.drawString(x, start_y, title)
        c.drawRightString(w - 20 * mm, start_y, "Amount")
        yy = start_y - 3 * mm
        c.setStrokeColor(LINE); c.line(x, yy, w - 20 * mm, yy)
        yy -= 6 * mm
        c.setFont("Helvetica", 10)
        for label, amount in rows:
            c.setFillColor(INK); c.drawString(x, yy, label)
            c.drawRightString(w - 20 * mm, yy, _money(amount))
            yy -= 6 * mm
        return yy

    y = section("EARNINGS", earnings, y)
    y -= 2 * mm
    c.setFont("Helvetica-Bold", 10); c.setFillColor(INK)
    c.drawString(x, y, "Gross earnings")
    c.drawRightString(w - 20 * mm, y, _money(payroll.gross_salary))
    y -= 12 * mm
    y = section("DEDUCTIONS", deductions or [("None", 0)], y)
    y -= 2 * mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(x, y, "Total deductions")
    c.drawRightString(w - 20 * mm, y, _money(payroll.total_deductions))

    y -= 14 * mm
    c.setFillColor(BRAND)
    c.roundRect(x, y - 4 * mm, w - 40 * mm, 12 * mm, 4, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 12)
    c.drawString(x + 5 * mm, y, "NET PAY")
    c.drawRightString(w - 25 * mm, y, _money(payroll.net_salary))

    if employer_rows:
        y -= 16 * mm
        y = section("EMPLOYER CONTRIBUTIONS", employer_rows, y)
        y -= 2 * mm
        c.setFont("Helvetica-Bold", 10); c.setFillColor(INK)
        c.drawString(x, y, "Cost to company (month)")
        c.drawRightString(w - 20 * mm, y, _money(statutory.ctc_month))

    c.setFillColor(MUTED); c.setFont("Helvetica", 8)
    note = ("Statutory figures (PF, ESI, professional tax, TDS) computed for India per FY 2025-26 rules. "
            "TDS is an s.192 estimate; reconcile at year end." if statutory
            else "This is a system-generated payslip.")
    c.drawString(x, 18 * mm, note)
    c.showPage(); c.save()
    buf.seek(0)
    return FileResponse(buf, as_attachment=True,
                        filename=f"payslip-{emp.employee_id}-{payroll.month:%Y-%m}.pdf")
