from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
from extensions import mail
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

# ---------------- Mail Configuration ---------------- #

app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "asifsanal81@gmail.com"
app.config["MAIL_PASSWORD"] = "vdivsczuzfgyqhgb"
app.config["MAIL_DEFAULT_SENDER"] = "asifsanal81@gmail.com"

db.init_app(app)

mail.init_app(app)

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

    total_revenue = db.session.query(
        db.func.sum(Bill.amount)
    ).scalar() or 0

    paid_bills = Bill.query.filter_by(status="Paid").count()
    pending_bills = Bill.query.filter_by(status="Pending").count()

    recent_patients = Patient.query.order_by(Patient.id.desc()).limit(5).all()
    recent_doctors = Doctor.query.order_by(Doctor.id.desc()).limit(5).all()
    recent_appointments = Appointment.query.order_by(Appointment.id.desc()).limit(5).all()
    recent_bills = Bill.query.order_by(Bill.id.desc()).limit(5).all()

    return render_template(
        "index.html",
        username=session["user"],
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        total_bills=total_bills,
        total_revenue=total_revenue,
        paid_bills=paid_bills,
        pending_bills=pending_bills,
        recent_patients=recent_patients,
        recent_doctors=recent_doctors,
        recent_appointments=recent_appointments,
        recent_bills=recent_bills
    )


@app.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        user = User.query.filter_by(username=session["user"]).first()

        if not check_password_hash(user.password, current_password):
            flash("Current password is incorrect.", "danger")
            return redirect("/change_password")

        if new_password != confirm_password:
            flash("New passwords do not match.", "warning")
            return redirect("/change_password")

        user.password = generate_password_hash(new_password)
        db.session.commit()

        flash("Password changed successfully.", "success")

        return redirect("/")

    return render_template("change_password.html")


@app.route("/profile")
@login_required
def profile():

    user = User.query.filter_by(username=session["user"]).first()

    return render_template(
        "profile.html",
        user=user
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
