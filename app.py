"""
Travel Booking Data Organizer - Flask backend
IT Workshop (Python) - Mini Project

Python handles all the data work: validation, CSV file storage,
searching, sorting and the summary. HTML/CSS/JavaScript only show the page.
Run:  python app.py   then open http://127.0.0.1:5000
"""

import csv
import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request, send_file

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "bookings.csv")
FIELDS = ["id", "name", "type", "source", "destination", "date", "fare", "status"]
TRAVEL_TYPES = ["Flight", "Train", "Bus", "Hotel"]


# ---------- File handling ----------
def load_bookings():
    """Read all bookings from the CSV file."""
    bookings = []
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, newline="") as f:
            for row in csv.DictReader(f):
                row["id"] = int(row["id"])
                row["fare"] = float(row["fare"])
                bookings.append(row)
    return bookings


def save_bookings(bookings):
    """Write all bookings to the CSV file."""
    with open(FILE_NAME, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(bookings)


# ---------- Helper functions ----------
def validate(data):
    """Check the data sent from the form. Returns (clean_data, error_message)."""
    name = str(data.get("name", "")).strip()
    source = str(data.get("source", "")).strip()
    destination = str(data.get("destination", "")).strip()
    travel_type = str(data.get("type", "")).strip().title()
    date = str(data.get("date", "")).strip()

    if not name or not source or not destination:
        return None, "Name, source and destination are required."
    if travel_type not in TRAVEL_TYPES:
        return None, "Travel type must be one of: " + ", ".join(TRAVEL_TYPES) + "."
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return None, "Date must be in YYYY-MM-DD format."
    try:
        fare = float(data.get("fare"))
    except (TypeError, ValueError):
        return None, "Fare must be a number."
    if fare <= 0:
        return None, "Fare must be greater than 0."

    clean = {"name": name, "type": travel_type, "source": source,
             "destination": destination, "date": date, "fare": fare}
    return clean, None


def find_by_id(bookings, booking_id):
    for b in bookings:
        if b["id"] == booking_id:
            return b
    return None


# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/bookings", methods=["GET"])
def get_bookings():
    """List bookings with optional search (?q=) and sort (?sort=id|date|fare)."""
    bookings = load_bookings()
    query = request.args.get("q", "").strip().lower()
    sort_by = request.args.get("sort", "id")

    if query:
        bookings = [b for b in bookings
                    if query in " ".join([b["name"], b["source"],
                                          b["destination"], b["date"]]).lower()]
    if sort_by == "date":
        bookings.sort(key=lambda b: b["date"])
    elif sort_by == "fare":
        bookings.sort(key=lambda b: b["fare"], reverse=True)
    else:
        bookings.sort(key=lambda b: b["id"])
    return jsonify(bookings)


@app.route("/api/bookings", methods=["POST"])
def add_booking():
    clean, error = validate(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 400
    bookings = load_bookings()
    new_id = max([b["id"] for b in bookings], default=0) + 1
    booking = {"id": new_id, **clean, "status": "Confirmed"}
    bookings.append(booking)
    save_bookings(bookings)
    return jsonify(booking), 201


@app.route("/api/bookings/<int:booking_id>", methods=["PUT"])
def update_booking(booking_id):
    clean, error = validate(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 400
    bookings = load_bookings()
    booking = find_by_id(bookings, booking_id)
    if booking is None:
        return jsonify({"error": "Booking not found."}), 404
    booking.update(clean)
    save_bookings(bookings)
    return jsonify(booking)


@app.route("/api/bookings/<int:booking_id>/cancel", methods=["PATCH"])
def cancel_booking(booking_id):
    bookings = load_bookings()
    booking = find_by_id(bookings, booking_id)
    if booking is None:
        return jsonify({"error": "Booking not found."}), 404
    booking["status"] = "Cancelled"
    save_bookings(bookings)
    return jsonify(booking)


@app.route("/api/bookings/<int:booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    bookings = load_bookings()
    booking = find_by_id(bookings, booking_id)
    if booking is None:
        return jsonify({"error": "Booking not found."}), 404
    bookings.remove(booking)
    save_bookings(bookings)
    return jsonify({"deleted": booking_id})


@app.route("/api/summary")
def summary():
    """Total bookings, confirmed, cancelled, revenue and most visited destination."""
    bookings = load_bookings()
    confirmed = [b for b in bookings if b["status"] == "Confirmed"]

    counts = {}  # dictionary: destination -> number of bookings
    for b in confirmed:
        counts[b["destination"]] = counts.get(b["destination"], 0) + 1
    top = max(counts, key=counts.get) if counts else None

    return jsonify({
        "total": len(bookings),
        "confirmed": len(confirmed),
        "cancelled": len(bookings) - len(confirmed),
        "revenue": sum(b["fare"] for b in confirmed),
        "top_destination": top,
        "top_count": counts.get(top, 0) if top else 0,
    })


@app.route("/api/export")
def export_csv():
    if not os.path.exists(FILE_NAME):
        save_bookings([])
    return send_file(FILE_NAME, as_attachment=True, download_name="bookings.csv")


if __name__ == "__main__":
    app.run(debug=True)
