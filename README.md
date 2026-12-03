# Travel Booking Data Organizer

IT Workshop (Python) mini project.

A web app to manage travel bookings (flight, train, bus, hotel).
**Backend:** Python (Flask) - validation, CSV storage, search, sort, summary.
**Frontend:** HTML, CSS, JavaScript.

## Features
- Add, update, cancel and delete bookings
- Search by passenger, source, destination or date
- Sort by ID, date or fare
- Summary: total, confirmed, cancelled, revenue, most visited destination
- Data saved in `bookings.csv`; download it from the page

## How to run
1. Install Python 3 from python.org
2. `pip install -r requirements.txt`
3. `python app.py`
4. Open http://127.0.0.1:5000 in your browser

## Project structure
```
app.py              Flask backend (Python)
templates/index.html  Page layout
static/style.css      Styling
static/script.js      Page behaviour (talks to the backend)
bookings.csv          Created automatically when you add a booking
```
