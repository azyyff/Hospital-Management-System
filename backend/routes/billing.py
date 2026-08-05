from flask import Blueprint, render_template, request, redirect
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
