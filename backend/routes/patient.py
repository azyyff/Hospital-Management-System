from flask import Blueprint, render_template, request, redirect, flash
from database import db
from models import Patient
from auth import login_required, admin_required

patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/patients")
@login_required
def patients():
    search = request.args.get("search", "").strip()

    if search:
        patient_list = Patient.query.filter(
            Patient.name.ilike(f"%{search}%")
        ).all()
    else:
        patient_list = Patient.query.all()

    return render_template(
        "patients.html",
        patients=patient_list,
        search=search
    )


@patient_bp.route("/add_patient", methods=["GET", "POST"])
@admin_required
def add_patient():
    if request.method == "POST":
        patient = Patient(
            name=request.form["name"],
            age=request.form["age"],
            gender=request.form["gender"],
            disease=request.form["disease"]
        )

        db.session.add(patient)
        db.session.commit()

        flash("Patient added successfully!", "success")

        return redirect("/patients")

    return render_template("add_patient.html")


@patient_bp.route("/edit_patient/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_patient(id):
    patient = Patient.query.get_or_404(id)

    if request.method == "POST":
        patient.name = request.form["name"]
        patient.age = request.form["age"]
        patient.gender = request.form["gender"]
        patient.disease = request.form["disease"]

        db.session.commit()

        flash("Patient updated successfully!", "success")

        return redirect("/patients")

    return render_template(
        "edit_patient.html",
        patient=patient
    )


@patient_bp.route("/delete_patient/<int:id>", methods=["GET", "POST"])
@admin_required
def delete_patient(id):
    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)
    db.session.commit()

    flash("Patient deleted successfully!", "danger")

    return redirect("/patients")
