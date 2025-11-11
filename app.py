from uuid import UUID
import os
from flask import Flask, render_template, redirect, session, url_for, request, flash
from src.users.services import UsersService
from src.users.models import UserRequest
from src.places.services import PlacesService

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret-key")

user_service = UsersService()
places_service = PlacesService()


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET"])
def login():
    return render_template("login.html")


@app.route("/login_process", methods=["POST"])
def login_process():
    email = request.form.get("email")
    password = request.form.get("password")
    if not email or not password:
        flash("Email and password are required", "error")
        return redirect(url_for("login"))

    try:
        user = user_service.authenticate_user(email, password)
    except Exception as exc:
        flash(str(exc), "error")
        return redirect(url_for("login"))

    if user:
        user_id = str(user.get("id"))
        session["user_id"] = user_id
        return redirect(url_for("places", user_id=user_id))
    flash("Invalid credentials", "error")
    return redirect(url_for("login"))


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))


@app.route("/register", methods=["GET"])
def register():
    return render_template("register.html")


@app.route("/register_process", methods=["POST"])
def register_process():
    name = request.form.get("name")
    email = request.form.get("email")
    password = request.form.get("password")

    if not name or not email or not password:
        flash("Name, email and password are required", "error")
        return redirect(url_for("register"))

    user_req = UserRequest(name=name, email=email, password=password)
    try:
        row = user_service.register_user(user_req)
    except Exception as exc:
        flash(str(exc), "error")
        return redirect(url_for("register"))

    if not row:
        flash("Registration failed", "error")
        return redirect(url_for("register"))
    flash("Registration successful. Please log in.", "success")
    return redirect(url_for("login"))


@app.route("/places/<user_id>", methods=["GET"])
def places(user_id):
    sess_user_id = session.get("user_id")
    if not sess_user_id or str(sess_user_id) != str(user_id):
        return redirect(url_for("login"))
    places_list = places_service.list_places_owned(user_id)
    return render_template("places.html", user_id=user_id, places=places_list)


@app.route("/api/places/<user_id>", methods=["GET"])
def api_get_places(user_id):
    sess_user_id = session.get("user_id")
    if not sess_user_id or str(sess_user_id) != str(user_id):
        return {"error": "unauthorized"},
    places = places_service.list_places_owned(user_id)
    return {"places": places},


@app.route("/api/place", methods=["POST"])
def api_create_place():
    sess_user_id = session.get("user_id")
    if not sess_user_id:
        return {"error": "unauthorized"},

    name = request.form.get("name")
    description = request.form.get("description")
    country = request.form.get("country")
    place_field = request.form.get("place")

    if not name or country is None:
        return {"error": "name, country and place are required"},

    values = {
        "name": name,
        "description": description,
        "country": country,
        "place": place_field,
        "user_id": sess_user_id,
    }

    new_place = places_service.create_place(values)
    return {"place": new_place}, 


@app.route("/api/place/<place_id>", methods=["PUT"])
def api_update_place(place_id):
    sess_user_id = session.get("user_id")
    if not sess_user_id:
        return {"error": "unauthorized"},

    data = request.get_json() or {}
    place = places_service.get_place(place_id)
    if not place:
        return {"error": "not found"},
    if str(place.get("user_id")) != str(sess_user_id):
        return {"error": "forbidden"},

    updated = places_service.update_place(place_id, data)
    return {"place": updated}, 


@app.route("/api/place/<place_id>", methods=["DELETE"])
def api_delete_place(place_id):
    sess_user_id = session.get("user_id")
    if not sess_user_id:
        return {"error": "unauthorized"},

    place = places_service.get_place(place_id)
    if not place:
        return {"error": "not found"},
    if str(place.get("user_id")) != str(sess_user_id):
        return {"error": "forbidden"},

    places_service.delete_place(place_id)
    return {"ok": True},


if __name__ == "__main__":
    app.run(debug=True)