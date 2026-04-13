ALTER TABLE FlightService
ADD CONSTRAINT fk_flightservice_origin
FOREIGN KEY (origin_code) REFERENCES Airport(airport_code);

ALTER TABLE FlightService
ADD CONSTRAINT fk_flightservice_dest
FOREIGN KEY (dest_code) REFERENCES Airport(airport_code);

ALTER TABLE Flight
ADD CONSTRAINT fk_flight_flightservice
FOREIGN KEY (flight_number) REFERENCES FlightService(flight_number);

ALTER TABLE Flight
ADD CONSTRAINT fk_flight_aircraft
FOREIGN KEY (plane_type) REFERENCES Aircraft(plane_type);

ALTER TABLE Booking
ADD CONSTRAINT fk_booking_passenger
FOREIGN KEY (pid) REFERENCES Passenger(pid);

ALTER TABLE Booking
ADD CONSTRAINT fk_booking_flight
FOREIGN KEY (flight_number, departure_date)
REFERENCES Flight(flight_number, departure_date);
