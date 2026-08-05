from flask import Blueprint, render_template, request, redirect
from flask_mail import Message
from database import db
from models import Appointment
from auth import login_required, admin_required
from extensions import mail

appointment_bp = Blueprint("appointment", __name__)


@appointment_bp.route("/appointments")
@login_required
def appointments():

    search = request.args.get("search", "")

    if search:
        appointment_list = Appointment.query.filter(
            Appointment.patient_name.ilike(f"%{search}%")
        ).all()
    else:
        appointment_list = Appointment.query.all()

    return render_template(
        "appointments.html",
        appointments=appointment_list,
        search=search
    )


@appointment_bp.route("/add_appointment", methods=["GET", "POST"])
@admin_required
def add_appointment():

    if request.method == "POST":

        appointment = Appointment(
            patient_name=request.form["patient_name"],
            email=request.form["email"],
            doctor_name=request.form["doctor_name"],
            appointment_date=request.form["appointment_date"],
            status=request.form["status"]
        )

        db.session.add(appointment)
        db.session.commit()

        try:
            msg = Message(
                subject="Hospital Appointment Confirmation",
                recipients=[request.form["email"]]
            )

            msg.body = f"""
Hello {request.form['patient_name']},

Your appointment has been confirmed.

Doctor : {request.form['doctor_name']}
Date   : {request.form['appointment_date']}
Status : {request.form['status']}

Thank you,
Hospital Management System
"""

            mail.send(msg)

        except Exception as e:
            print("Email Error:", e)

        return redirect("/appointments")

    return render_template("add_appointment.html")


@appointment_bp.route("/edit_appointment/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_appointment(id):

    appointment = Appointment.query.get_or_404(id)

    if request.method == "POST":

        appointment.patient_name = request.form["patient_name"]
        appointment.email = request.form["email"]
        appointment.doctor_name = request.form["doctor_name"]
        appointment.appointment_date = request.form["appointment_date"]
        appointment.status = request.form["status"]

        db.session.commit()

        return redirect("/appointments")

    return render_template(
        "edit_appointment.html",
        appointment=appointment
    )


@appointment_bp.route("/delete_appointment/<int:id>")
@admin_required
def delete_appointment(id):

    appointment = Appointment.query.get_or_404(id)

    db.session.delete(appointment)
    db.session.commit()

    return redirect("/appointments")
