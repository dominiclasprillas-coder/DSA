PARKING_CAPACITY = 10


class StackParkingGarage:
    """Manage a one-lane parking garage using a last-in, first-out stack."""

    def __init__(self):
        self.cars = []
        self.arrival_count = {}
        self.departure_count = {}
        self.log = ["Garage ready. Add a car to begin."]

    def _record(self, message):
        self.log.insert(0, message)
        del self.log[30:]

    def arrive(self, plate):
        if not isinstance(plate, str):
            raise ValueError("Plate number must be text.")
        plate = plate.strip().upper()
        if not plate:
            raise ValueError("Plate number cannot be empty.")
        if plate in self.cars:
            raise ValueError("Car is already parked.")
        if len(self.cars) >= PARKING_CAPACITY:
            raise ValueError("Parking garage is full.")

        self.cars.append(plate)
        self.arrival_count[plate] = self.arrival_count.get(plate, 0) + 1
        self._record(plate + " arrived and joined the top of the stack.")
        return plate + " arrived."

    def depart(self, plate):
        if not isinstance(plate, str):
            raise ValueError("Plate number must be text.")
        plate = plate.strip().upper()
        if not plate:
            raise ValueError("Plate number cannot be empty.")
        if not self.cars:
            raise ValueError("Parking garage is empty.")
        if plate not in self.cars:
            raise ValueError("Car is not in the parking garage.")

        displaced = []
        while self.cars[-1] != plate:
            moved_plate = self.cars.pop()
            displaced.append(moved_plate)
            self.departure_count[moved_plate] = (
                self.departure_count.get(moved_plate, 0) + 1
            )
            self._record(moved_plate + " temporarily departed to clear the stack.")

        self.cars.pop()
        self.departure_count[plate] = self.departure_count.get(plate, 0) + 1
        self._record(plate + " departed from the garage.")

        while displaced:
            moved_plate = displaced.pop()
            self.cars.append(moved_plate)
            self.arrival_count[moved_plate] = (
                self.arrival_count.get(moved_plate, 0) + 1
            )
            self._record(moved_plate + " re-entered the garage.")

        return plate + " departed."

    def snapshot(self):
        return {
            "cars": list(self.cars),
            "arrivals": dict(self.arrival_count),
            "departures": dict(self.departure_count),
            "log": list(self.log),
        }

    def final_report(self):
        plates = set(self.arrival_count) | set(self.departure_count)
        return [
            "{} - arrivals: {} - departures: {}".format(
                plate,
                self.arrival_count.get(plate, 0),
                self.departure_count.get(plate, 0),
            )
            for plate in sorted(plates)
        ]


def main():
    garage = StackParkingGarage()
    while True:
        print("\n===== PUP PARKING GARAGE =====")
        print("Cars parked:", len(garage.cars), "/", PARKING_CAPACITY)
        print("Garage (bottom to top):", ", ".join(garage.cars) or "None")

        plate = input("Enter plate number: ")
        action = input("Enter arrival or departure ('a' or 'd'): ").strip().lower()

        try:
            if action == "a":
                print(garage.arrive(plate))
            elif action == "d":
                print(garage.depart(plate))
            else:
                print("Invalid action. Enter 'a' for arrival or 'd' for departure.")
        except ValueError as error:
            print(error)

        normalized_plate = plate.strip().upper()
        print("Arrival count for", normalized_plate, ":",
              garage.arrival_count.get(normalized_plate, 0))
        print("Departure count for", normalized_plate, ":",
              garage.departure_count.get(normalized_plate, 0))

        again = input("\nProcess another car? ('y' or 'n'): ").strip().lower()
        if again == "n":
            print("\n===== FINAL PARKING REPORT =====")
            print("Cars parked:", ", ".join(garage.cars) or "None")
            for report_line in garage.final_report():
                print(report_line)
            break


if __name__ == "__main__":
    main()
