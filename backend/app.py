from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import check_password_hash
from database import db
from models import Patient, Doctor, Appointment, Bill, User
from routes.patient import patient_bp
from routes.doctor import doctor_bp
from routes.appointment import appointment_bp
from routes.billing import billing_bp
from auth import login_required

app = Flask(__name__)
app.secret_key = "hospital_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///hospital.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(patient_bp)
app.register_blueprint(doctor_bp)
app.register_blueprint(appointment_bp)
app.register_blueprint(billing_bp)

with app.app_context():
    db.create_all()

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):

            session["user"] = user.username
            session["role"] = user.role

            return redirect("/")

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template("login.html")

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


@app.route("/")
@login_required
def home():

    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_appointments = Appointment.query.count()
    total_bills = Bill.query.count()

    return render_template(
        "index.html",
        username=session["user"],
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        total_bills=total_bills
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
