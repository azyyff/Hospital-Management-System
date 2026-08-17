from flask import Blueprint, render_template, request, redirect, flash
from flask_mail import Message
from extensions import mail
from database import db
from models import Appointment
from auth import login_required, admin_required

appointment_bp = Blueprint("appointment", __name__)


@appointment_bp.route("/appointments")
@login_required
def appointments():

    appointment_list = Appointment.query.order_by(
        Appointment.id.desc()
    ).all()

    return render_template(
        "appointments.html",
        appointments=appointment_list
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
            status=request.form.get("status", "Scheduled")
        )

        db.session.add(appointment)
        db.session.commit()

        # Send appointment confirmation email
        try:
            msg = Message(
                subject="Hospital Appointment Confirmation",
                recipients=[appointment.email]
            )

            msg.body = f"""
Hello {appointment.patient_name},

Your hospital appointment has been successfully scheduled.

Appointment Details:

Patient: {appointment.patient_name}
Doctor: {appointment.doctor_name}
Date: {appointment.appointment_date}
Status: {appointment.status}

Thank you for choosing our hospital.

Regards,
Hospital Management System
"""

            mail.send(msg)

            flash(
                "Appointment added successfully and confirmation email sent!",
                "success"
            )

        except Exception as e:
            print("EMAIL ERROR:", str(e), flush=True)

            flash(
                "Appointment added, but email could not be sent.",
                "warning"
            )

        return redirect("/appointments")

    return render_template("add_appointment.html")


@appointment_bp.route(
    "/edit_appointment/<int:id>",
    methods=["GET", "POST"]
)
@admin_required
def edit_appointment(id):

    appointment = Appointment.query.get_or_404(id)

    if request.method == "POST":

        appointment.patient_name = request.form["patient_name"]
        appointment.email = request.form["email"]
        appointment.doctor_name = request.form["doctor_name"]
        appointment.appointment_date = request.form["appointment_date"]
        appointment.status = request.form.get(
            "status",
            appointment.status
        )

        db.session.commit()

        flash(
            "Appointment updated successfully!",
            "success"
        )

        return redirect("/appointments")

    return render_template(
        "edit_appointment.html",
        appointment=appointment
    )


@appointment_bp.route(
    "/delete_appointment/<int:id>",
    methods=["GET", "POST"]
)
@admin_required
def delete_appointment(id):

    appointment = Appointment.query.get_or_404(id)

    db.session.delete(appointment)
    db.session.commit()

    flash(
        "Appointment deleted successfully!",
        "danger"
    )

    return redirect("/appointments")
