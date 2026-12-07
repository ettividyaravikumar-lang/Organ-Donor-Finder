import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-demo-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost/life_link"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Donor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    organ = db.Column(db.String(40), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    available = db.Column(db.Boolean, default=True, nullable=False)
    consent = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PatientRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    blood_group = db.Column(db.String(5), nullable=False)
    organ = db.Column(db.String(40), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    hospital_contact = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default="Open", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # Demo only: configure ADMIN_PASSWORD_HASH with a Werkzeug password hash.
        password_hash = os.getenv("ADMIN_PASSWORD_HASH", "")
        if password_hash and check_password_hash(password_hash, request.form.get("password", "")):
            session["admin"] = True
            return redirect(url_for("dashboard"))
        flash("Login failed. Set a valid ADMIN_PASSWORD_HASH environment variable.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@admin_required
def dashboard():
    return render_template(
        "dashboard.html",
        donor_count=Donor.query.count(),
        request_count=PatientRequest.query.count(),
        open_count=PatientRequest.query.filter_by(status="Open").count()
    )

@app.route("/donors", methods=["GET", "POST"])
@admin_required
def donors():
    if request.method == "POST":
        donor = Donor(
            name=request.form["name"].strip(),
            age=int(request.form["age"]),
            blood_group=request.form["blood_group"],
            organ=request.form["organ"],
            city=request.form["city"].strip(),
            phone=request.form["phone"].strip(),
            consent=("consent" in request.form)
        )
        if not donor.consent:
            flash("Record not saved: donor consent must be confirmed.")
        else:
            db.session.add(donor)
            db.session.commit()
            flash("Donor record saved.")
        return redirect(url_for("donors"))
    return render_template("donors.html", donors=Donor.query.order_by(Donor.id.desc()).all())

@app.route("/requests", methods=["GET", "POST"])
@admin_required
def requests_page():
    if request.method == "POST":
        item = PatientRequest(
            patient_name=request.form["patient_name"].strip(),
            blood_group=request.form["blood_group"],
            organ=request.form["organ"],
            city=request.form["city"].strip(),
            hospital_contact=request.form["hospital_contact"].strip()
        )
        db.session.add(item)
        db.session.commit()
        flash(f"Request created. Reference ID: {item.id}")
        return redirect(url_for("requests_page"))
    items = PatientRequest.query.order_by(PatientRequest.id.desc()).all()
    return render_template("requests.html", requests=items)

@app.route("/search")
@admin_required
def search():
    organ = request.args.get("organ", "")
    blood_group = request.args.get("blood_group", "")
    city = request.args.get("city", "").strip()
    query = Donor.query.filter_by(available=True, consent=True)
    if organ:
        query = query.filter_by(organ=organ)
    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if city:
        query = query.filter(Donor.city.ilike(f"%{city}%"))
    results = query.order_by(Donor.city, Donor.name).all()
    return render_template("search.html", donors=results, organ=organ,
                           blood_group=blood_group, city=city)

@app.route("/request/<int:request_id>/status", methods=["POST"])
@admin_required
def update_status(request_id):
    item = PatientRequest.query.get_or_404(request_id)
    status = request.form.get("status")
    if status in ("Open", "Under Review", "Closed"):
        item.status = status
        db.session.commit()
        flash("Request status updated.")
    return redirect(url_for("requests_page"))

@app.route("/donor/<int:donor_id>/delete", methods=["POST"])
@admin_required
def delete_donor(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    db.session.delete(donor)
    db.session.commit()
    flash("Donor record deleted.")
    return redirect(url_for("donors"))

@app.cli.command("init-db")
def init_db():
    """Create database tables after creating the MySQL database."""
    db.create_all()
    print("Life Link tables created.")

if __name__ == "__main__":
    app.run(debug=True)
