from flask import Blueprint, render_template, request, redirect, flash
from database import db
from models import Doctor
from auth import login_required, admin_required

doctor_bp = Blueprint("doctor", __name__)


@doctor_bp.route("/doctors")
@login_required
def doctors():
    search = request.args.get("search", "").strip()

    if search:
        doctor_list = Doctor.query.filter(
            Doctor.name.ilike(f"%{search}%")
        ).all()
    else:
        doctor_list = Doctor.query.all()

    return render_template(
        "doctors.html",
        doctors=doctor_list,
        search=search
    )


@doctor_bp.route("/add_doctor", methods=["GET", "POST"])
@admin_required
def add_doctor():
    if request.method == "POST":
        doctor = Doctor(
            name=request.form["name"],
            specialization=request.form["specialization"],
            experience=request.form["experience"]
        )

        db.session.add(doctor)
        db.session.commit()

        flash("Doctor added successfully!", "success")

        return redirect("/doctors")

    return render_template("add_doctor.html")


@doctor_bp.route("/edit_doctor/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_doctor(id):
    doctor = Doctor.query.get_or_404(id)

    if request.method == "POST":
        doctor.name = request.form["name"]
        doctor.specialization = request.form["specialization"]
        doctor.experience = request.form["experience"]

        db.session.commit()

        flash("Doctor updated successfully!", "success")

        return redirect("/doctors")

    return render_template(
        "edit_doctor.html",
        doctor=doctor
    )


@doctor_bp.route("/delete_doctor/<int:id>", methods=["GET", "POST"])
@admin_required
def delete_doctor(id):
    doctor = Doctor.query.get_or_404(id)

    db.session.delete(doctor)
    db.session.commit()

    flash("Doctor deleted successfully!", "danger")

    return redirect("/doctors")
