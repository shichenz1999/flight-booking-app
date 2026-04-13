from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.db import fetch_all, fetch_one


BASE_DIR = Path(__file__).resolve().parent

SEARCH_FLIGHTS_QUERY = """
SELECT
    f.flight_number,
    f.departure_date,
    fs.airline_name,
    fs.origin_code,
    fs.dest_code,
    fs.departure_time,
    f.plane_type
FROM Flight AS f
JOIN FlightService AS fs
    ON f.flight_number = fs.flight_number
WHERE fs.origin_code = %(origin_code)s
  AND fs.dest_code = %(dest_code)s
  AND f.departure_date BETWEEN %(start_date)s AND %(end_date)s
ORDER BY f.departure_date, fs.departure_time, f.flight_number;
"""

FLIGHT_DETAIL_QUERY = """
SELECT
    f.flight_number,
    f.departure_date,
    fs.airline_name,
    fs.origin_code,
    fs.dest_code,
    fs.departure_time,
    f.plane_type,
    a.capacity,
    COUNT(b.pid) AS booked_seats,
    a.capacity - COUNT(b.pid) AS available_seats
FROM Flight AS f
JOIN FlightService AS fs
    ON f.flight_number = fs.flight_number
JOIN Aircraft AS a
    ON f.plane_type = a.plane_type
LEFT JOIN Booking AS b
    ON b.flight_number = f.flight_number
   AND b.departure_date = f.departure_date
WHERE f.flight_number = %(flight_number)s
  AND f.departure_date = %(departure_date)s
GROUP BY
    f.flight_number,
    f.departure_date,
    fs.airline_name,
    fs.origin_code,
    fs.dest_code,
    fs.departure_time,
    f.plane_type,
    a.capacity;
"""

app = FastAPI(title="Flight Booking App")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


def render_template(request: Request, template_name: str, **context: object) -> HTMLResponse:
    """Render a Jinja template with the supplied request and context data."""
    return templates.TemplateResponse(request, template_name, context)


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    """Render the start page with an empty flight search form."""
    return render_template(
        request,
        "index.html",
        form_data={"origin_code": "", "dest_code": "", "start_date": "", "end_date": ""},
        error_message=None,
    )


@app.get("/flights", response_class=HTMLResponse)
def search_flights(
    request: Request,
    origin_code: str = Query(..., min_length=3, max_length=3),
    dest_code: str = Query(..., min_length=3, max_length=3),
    start_date: date = Query(...),
    end_date: date = Query(...),
) -> HTMLResponse:
    """Search flights for a route and date range, then render the results page."""
    origin_code = origin_code.upper()
    dest_code = dest_code.upper()
    form_data = {
        "origin_code": origin_code,
        "dest_code": dest_code,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    }

    if start_date > end_date:
        return render_template(
            request,
            "index.html",
            form_data=form_data,
            error_message="Start date must be on or before end date.",
        )

    flights = fetch_all(
        SEARCH_FLIGHTS_QUERY,
        {
            "origin_code": origin_code,
            "dest_code": dest_code,
            "start_date": start_date,
            "end_date": end_date,
        },
    )

    return render_template(
        request,
        "flights.html",
        flights=flights,
        origin_code=origin_code,
        dest_code=dest_code,
        start_date=start_date,
        end_date=end_date,
    )


@app.get("/flights/{flight_number}/{departure_date}", response_class=HTMLResponse)
def flight_detail(request: Request, flight_number: str, departure_date: date) -> HTMLResponse:
    """Render seat availability and capacity for one flight on one departure date."""
    flight = fetch_one(
        FLIGHT_DETAIL_QUERY,
        {
            "flight_number": flight_number.upper(),
            "departure_date": departure_date,
        },
    )

    if flight is None:
        raise HTTPException(status_code=404, detail="Flight not found for the given date.")

    return render_template(request, "flight_detail.html", flight=flight)
