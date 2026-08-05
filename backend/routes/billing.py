from flask import Blueprint, render_template, request, redirect
from flask import make_response
from reportlab.pdfgen import canvas
from io import BytesIO
from database import db
from models import Bill
from auth import login_required, admin_required

billing_bp = Blueprint("billing", __name__)


@billing_bp.route("/billing")
@login_required
def billing():

    search = request.args.get("search", "")

    if search:

        bill_list = Bill.query.filter(
            Bill.patient_name.ilike(f"%{search}%")
        ).all()

    else:

        bill_list = Bill.query.all()

    return render_template(
        "billing.html",
        bills=bill_list,
        search=search
    )


@billing_bp.route("/add_bill", methods=["GET", "POST"])
@admin_required
def add_bill():

    if request.method == "POST":

        bill = Bill(
            patient_name=request.form["patient_name"],
            doctor_name=request.form["doctor_name"],
            amount=request.form["amount"],
            status=request.form["status"]
        )

        db.session.add(bill)
        db.session.commit()

        return redirect("/billing")

    return render_template("add_bill.html")


@billing_bp.route("/edit_bill/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_bill(id):

    bill = Bill.query.get_or_404(id)

    if request.method == "POST":

        bill.patient_name = request.form["patient_name"]
        bill.doctor_name = request.form["doctor_name"]
        bill.amount = request.form["amount"]
        bill.status = request.form["status"]

        db.session.commit()

        return redirect("/billing")

    return render_template("edit_bill.html", bill=bill)


@billing_bp.route("/delete_bill/<int:id>")
@admin_required
def delete_bill(id):

    bill = Bill.query.get_or_404(id)

    db.session.delete(bill)
    db.session.commit()

    return redirect("/billing")




@billing_bp.route("/export_bills")
@login_required
def export_bills():

    bills = Bill.query.all()

    buffer = BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.setTitle("Hospital Billing Report")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(180, 800, "Hospital Billing Report")

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(40, 770, "ID")
    pdf.drawString(80, 770, "Patient")
    pdf.drawString(220, 770, "Doctor")
    pdf.drawString(360, 770, "Amount")
    pdf.drawString(450, 770, "Status")

    y = 745

    pdf.setFont("Helvetica", 11)

    for bill in bills:

        pdf.drawString(40, y, str(bill.id))
        pdf.drawString(80, y, bill.patient_name)
        pdf.drawString(220, y, bill.doctor_name)
        pdf.drawString(360, y, f"Rs. {bill.amount}")
        pdf.drawString(450, y, bill.status)

        y -= 25

        if y < 50:
            pdf.showPage()
            y = 800

    pdf.save()

    buffer.seek(0)

    response = make_response(buffer.getvalue())

    response.headers["Content-Type"] = "application/pdf"

    response.headers["Content-Disposition"] = (
        "attachment; filename=Hospital_Billing_Report.pdf"
    )

    return response
