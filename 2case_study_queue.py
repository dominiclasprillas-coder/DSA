from collections import deque


PARKING_CAPACITY = 10


class QueueParkingLine:
    """Manage a parking line using front-departure and rear-arrival operations."""

    def __init__(self):
        self.cars = deque()
        self.arrival_count = {}
        self.departure_count = {}
        self.log = ["Queue ready. Add a car to begin."]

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
        self._record(plate + " arrived and joined the rear of the queue.")
        return plate + " arrived and joined the rear of the queue."

    def depart(self, plate):
        if not isinstance(plate, str):
            raise ValueError("Plate number must be text.")
        plate = plate.strip().upper()
        if not plate:
            raise ValueError("Plate number cannot be empty.")
        if not self.cars:
            raise ValueError("Parking garage is empty.")
        if plate not in self.cars:
            raise ValueError("Car is not in the parking queue.")

        while self.cars[0] != plate:
            moved_plate = self.cars.popleft()
            self.departure_count[moved_plate] = (
                self.departure_count.get(moved_plate, 0) + 1
            )
            self._record(moved_plate + " temporarily departed from the front.")

            self.cars.append(moved_plate)
            self.arrival_count[moved_plate] = (
                self.arrival_count.get(moved_plate, 0) + 1
            )
            self._record(moved_plate + " rejoined at the rear.")

        self.cars.popleft()
        self.departure_count[plate] = self.departure_count.get(plate, 0) + 1
        self._record(plate + " departed from the front of the queue.")
        return plate + " departed from the front of the queue."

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
    queue = QueueParkingLine()
    while True:
        print("\n===== PUP PARKING GARAGE =====")
        print("Cars parked:", len(queue.cars), "/", PARKING_CAPACITY)
        print("Queue (front to rear):", ", ".join(queue.cars) or "None")

        plate = input("Enter plate number: ")
        action = input("Enter arrival or departure ('a' or 'd'): ").strip().lower()

        try:
            if action == "a":
                print(queue.arrive(plate))
            elif action == "d":
                print(queue.depart(plate))
            else:
                print("Invalid action. Enter 'a' for arrival or 'd' for departure.")
        except ValueError as error:
            print(error)

        normalized_plate = plate.strip().upper()
        print("Arrival count for", normalized_plate, ":",
              queue.arrival_count.get(normalized_plate, 0))
        print("Departure count for", normalized_plate, ":",
              queue.departure_count.get(normalized_plate, 0))

        again = input("\nProcess another car? ('y' or 'n'): ").strip().lower()
        if again == "n":
            print("\n===== FINAL PARKING REPORT =====")
            print("Cars parked (front to rear):", ", ".join(queue.cars) or "None")
            for report_line in queue.final_report():
                print(report_line)
            break


if __name__ == "__main__":
    main()
