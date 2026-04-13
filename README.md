# Flight Booking App

This repository contains a simple web application for **CSGY-6083 PS3 Problem 1**.
It is built with **FastAPI**, **Jinja2**, and **PostgreSQL**.

The application supports the required workflow from the assignment:

1. The user enters an origin airport code, a destination airport code, and a continuous date range.
2. The app displays all matching flights in that range, including fully booked flights.
3. The user can click a specific flight to see the plane capacity, booked seats, and available seats.

## Repository Structure

```text
flight-booking-app/
├── app/
│   ├── __init__.py
│   ├── db.py
│   ├── main.py
│   ├── static/
│   │   └── style.css
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── flights.html
│       └── flight_detail.html
├── doc/
│   └── fastapi_plan.md
├── sql/
│   ├── flights.sql
│   └── add_foreign_keys.sql
├── .gitignore
├── README.md
└── requirements.txt
```

## What Each Part Does

### `app/main.py`

This is the main FastAPI application file.

It defines:

- the FastAPI app instance
- the SQL queries used by the app
- the route handlers
- the template rendering flow

Main routes:

- `GET /`
  - renders the start page with the search form
- `GET /flights`
  - receives the search parameters
  - queries matching flights
  - renders the results page
- `GET /flights/{flight_number}/{departure_date}`
  - queries one specific flight on one date
  - renders the detail page

### `app/db.py`

This file handles database access.

It contains:

- `DB_CONFIG`
  - default PostgreSQL connection settings
- `get_connection()`
  - creates a database connection
- `fetch_all()`
  - runs a query and returns all rows
- `fetch_one()`
  - runs a query and returns one row

### `app/templates/`

This folder contains the Jinja2 HTML templates.

- `base.html`
  - shared layout used by all pages
- `index.html`
  - the search form page
- `flights.html`
  - the results page
- `flight_detail.html`
  - the seat availability and capacity page

### `app/static/style.css`

This file contains the CSS styling for the app.

### `sql/`

This folder contains the SQL files used to set up the database.

- `flights.sql`
  - creates the tables and inserts the sample data
- `add_foreign_keys.sql`
  - adds foreign key constraints

## Main Application Logic

The app uses a simple three-page flow:

### 1. Start Page

The user opens `/` and sees a form with:

- origin airport code
- destination airport code
- start date
- end date

After submission, the browser sends a request like:

```text
/flights?origin_code=JFK&dest_code=LAX&start_date=2025-12-29&end_date=2025-12-31
```

### 2. Flights Results Page

The route `/flights` reads the query parameters and runs the first main SQL query.

Purpose of this query:

- find all flights in the selected date range
- match the selected route
- include all flights even if they are fully booked

The results page shows:

- flight number
- departure date
- origin code
- destination code
- departure time
- plane type

Each flight number is a link to the detail page.

### 3. Flight Detail Page

When the user clicks a flight, the app opens:

```text
/flights/{flight_number}/{departure_date}
```

Example:

```text
/flights/AA205/2025-12-31
```

The route runs the second main SQL query.

Purpose of this query:

- find the plane type for that flight on that date
- join with `Aircraft` to get capacity
- count matching rows in `Booking`
- compute available seats as:

```text
capacity - booked_seats
```

The detail page shows:

- airline
- origin
- destination
- departure time
- plane type
- capacity
- booked seats
- available seats

## Database Configuration

The current default local database settings in `app/db.py` are:

- host: `localhost`
- port: `5432`
- database: `mydb`
- user: `myuser`
- password: `mypassword`

These values can be overridden with environment variables:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`

## PostgreSQL Setup

This app expects a PostgreSQL database with the flights schema and sample data already loaded.

### 1. Make sure PostgreSQL is running

Start your local PostgreSQL server before running the app.

### 2. Create a database

For example:

```bash
createdb mydb
```

If you prefer a different database name, update the environment variables before starting the app.

### 3. Load the schema and sample data

Run the SQL files in this order:

```bash
psql -d mydb -f sql/flights.sql
psql -d mydb -f sql/add_foreign_keys.sql
```

If your PostgreSQL user is not the default local user, include `-U` as needed:

```bash
psql -U myuser -d mydb -f sql/flights.sql
psql -U myuser -d mydb -f sql/add_foreign_keys.sql
```

### 4. Set environment variables if needed

If your local PostgreSQL setup does not match the default values in `app/db.py`, set:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=mydb
export DB_USER=myuser
export DB_PASSWORD=mypassword
```

## Setup and Run

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Make sure PostgreSQL is running

The app expects the flights data to already exist in the configured database.

If needed, load the sample data from:

- `sql/flights.sql`
- `sql/add_foreign_keys.sql`

### 3. Start the development server

```bash
uvicorn app.main:app --reload
```

### 4. Open the app

```text
http://127.0.0.1:8000
```

## Example Test Input

Use this search to test the app:

- origin: `JFK`
- destination: `LAX`
- start date: `2025-12-29`
- end date: `2025-12-31`

Expected matching flights include:

- `AA101` on `2025-12-29`
- `AA101` on `2025-12-31`
- `AA205` on `2025-12-31`

Example detail page:

```text
/flights/AA205/2025-12-31
```

This should show:

- capacity: `20`
- booked seats: `4`
- available seats: `16`
