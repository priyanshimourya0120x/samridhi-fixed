import os
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from sqlalchemy import desc
from app import db
from app.models import Enquiry, Service, Testimonial, AdminUser

main = Blueprint("main", __name__)

PHONE_DISPLAY = "+91 98734 66205"
PHONE_DIGITS = "919873466205"
INSTAGRAM_URL = "https://www.instagram.com/smredhi9/"

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("main.admin_login"))
        return fn(*args, **kwargs)
    return wrapper

@main.context_processor
def inject_globals():
    return dict(phone_display=PHONE_DISPLAY, phone_digits=PHONE_DIGITS,
                instagram_url=INSTAGRAM_URL)

@main.route("/")
def home():
    services = Service.query.filter_by(active=True).order_by(Service.id).all()
    testimonials = Testimonial.query.filter_by(active=True).order_by(desc(Testimonial.created_at)).limit(6).all()
    return render_template("index.html", services=services, testimonials=testimonials)

@main.route("/about")
def about():
    return render_template("about.html")

@main.route("/services")
def services_page():
    services = Service.query.filter_by(active=True).order_by(Service.id).all()
    return render_template("services.html", services=services)

@main.route("/contact", methods=["GET", "POST"])
def contact():
    services = Service.query.filter_by(active=True).order_by(Service.id).all()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        service = request.form.get("service", "").strip()
        mode = request.form.get("mode", "Not specified").strip()
        message = request.form.get("message", "").strip()
        if not name or not phone or not service:
            flash("Please fill in your name, phone number and consultation type.", "error")
            return render_template("contact.html", services=services)
        if len(phone) < 7 or len(phone) > 20:
            flash("Please enter a valid contact number.", "error")
            return render_template("contact.html", services=services)
        db.session.add(Enquiry(name=name, phone=phone, email=email or None,
                               service=service, preferred_mode=mode, message=message))
        db.session.commit()
        flash("Thank you! Your consultation enquiry has been received.", "success")
        return redirect(url_for("main.contact"))
    return render_template("contact.html", services=services)

@main.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = AdminUser.query.filter_by(username=username).first()
        # Bootstrap first admin from environment configuration on first login attempt.
        if not user and username == current_app.config["ADMIN_USERNAME"]:
            user = AdminUser(username=username)
            user.set_password(current_app.config["ADMIN_PASSWORD"])
            db.session.add(user)
            db.session.commit()
        if user and user.check_password(password):
            session["admin_id"] = user.id
            session["admin_username"] = user.username
            return redirect(url_for("main.admin_dashboard"))
        flash("Incorrect username or password.", "error")
    return render_template("admin_login.html")

@main.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("main.admin_login"))

@main.route("/admin")
@admin_required
def admin_dashboard():
    enquiries = Enquiry.query.order_by(desc(Enquiry.created_at)).all()
    services = Service.query.order_by(Service.id).all()
    testimonials = Testimonial.query.order_by(desc(Testimonial.created_at)).all()
    return render_template("admin.html", enquiries=enquiries, services=services,
                           testimonials=testimonials)

@main.route("/admin/enquiry/<int:enquiry_id>/status", methods=["POST"])
@admin_required
def update_enquiry(enquiry_id):
    enquiry = Enquiry.query.get_or_404(enquiry_id)
    status = request.form.get("status", "New")
    if status in ["New", "Contacted", "Booked", "Closed"]:
        enquiry.status = status
        db.session.commit()
        flash("Enquiry status updated.", "success")
    return redirect(url_for("main.admin_dashboard") + "#enquiries")

@main.route("/admin/service/add", methods=["POST"])
@admin_required
def add_service():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if title and description:
        db.session.add(Service(title=title, description=description,
                                icon=request.form.get("icon", "✦")[:20], active=True))
        db.session.commit()
        flash("Service added.", "success")
    return redirect(url_for("main.admin_dashboard") + "#services")

@main.route("/admin/service/<int:item_id>/toggle", methods=["POST"])
@admin_required
def toggle_service(item_id):
    item = Service.query.get_or_404(item_id)
    item.active = not item.active
    db.session.commit()
    return redirect(url_for("main.admin_dashboard") + "#services")

@main.route("/admin/testimonial/add", methods=["POST"])
@admin_required
def add_testimonial():
    name = request.form.get("client_name", "").strip()
    feedback = request.form.get("feedback", "").strip()
    if name and feedback:
        db.session.add(Testimonial(client_name=name, feedback=feedback, active=True))
        db.session.commit()
        flash("Testimonial added. Publish only with the client's permission.", "success")
    return redirect(url_for("main.admin_dashboard") + "#testimonials")

@main.route("/admin/testimonial/<int:item_id>/toggle", methods=["POST"])
@admin_required
def toggle_testimonial(item_id):
    item = Testimonial.query.get_or_404(item_id)
    item.active = not item.active
    db.session.commit()
    return redirect(url_for("main.admin_dashboard") + "#testimonials")
