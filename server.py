import copy
import importlib.util
import json
import os
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


BASE_DIR = Path(__file__).resolve().parent
MAX_REQUEST_SIZE = 1024 * 1024


def load_case_module(filename, module_name):
    module_path = BASE_DIR / filename
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    if spec is None or spec.loader is None:
        raise ImportError("Could not load case-study module: " + filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


stack_case = load_case_module("1case_study_stack.py", "stack_case")
queue_case = load_case_module("2case_study_queue.py", "queue_case")
expression_case = load_case_module("3case_study_bt.py", "expression_case")
bst_case = load_case_module("4case_study_bst.py", "bst_case")
hanoi_case = load_case_module("5case_study_th.py", "hanoi_case")

sessions = {}
sessions_lock = threading.Lock()


def serialize_tree(node):
    if node is None:
        return None
    return {
        "value": node.value,
        "left": serialize_tree(node.left),
        "right": serialize_tree(node.right),
    }


def normalize_session_id(value):
    if not isinstance(value, str):
        raise ValueError("A valid session ID is required.")
    try:
        return str(uuid.UUID(value))
    except ValueError:
        raise ValueError("A valid session ID is required.")


class FarmSession:
    def __init__(self):
        self.stack = stack_case.StackParkingGarage()
        self.queue = queue_case.QueueParkingLine()

        self.expression = {
            "expression": "(A + B) * C",
            "tokens": [],
            "root": None,
            "error": "",
        }
        self._parse_expression(self.expression["expression"])

        self.bst = {"input": "8 3 10 1 6 14 4 7 13"}
        self._build_bst(self.bst["input"])

        self.hanoi = {"disks": 3, "moves": [], "moveIndex": 0, "pegs": []}
        self._reset_hanoi(3)

    def snapshot(self, case_number):
        if case_number == 1:
            return copy.deepcopy(self.stack.snapshot())
        if case_number == 2:
            return copy.deepcopy(self.queue.snapshot())
        if case_number == 3:
            return copy.deepcopy(self.expression)
        if case_number == 4:
            return copy.deepcopy(self.bst)
        if case_number == 5:
            return copy.deepcopy(self.hanoi)
        raise ValueError("Case number must be from 1 to 5.")

    def apply(self, case_number, action, payload):
        if case_number in (1, 2):
            return self._apply_parking(case_number, action, payload)
        if case_number == 3 and action == "parse":
            expression = payload.get("expression")
            if not isinstance(expression, str) or len(expression) > 500:
                self.expression.update({
                    "expression": str(expression or ""),
                    "tokens": [],
                    "root": None,
                    "error": "Enter an expression no longer than 500 characters.",
                })
                return False, self.expression["error"]
            return self._parse_expression(expression)
        if case_number == 4 and action == "build":
            values = payload.get("values")
            if not isinstance(values, str) or len(values) > 1000:
                self.bst.update({
                    "input": str(values or ""),
                    "values": [],
                    "root": None,
                    "inorder": [],
                    "error": "Enter values in a string no longer than 1,000 characters.",
                })
                return False, self.bst["error"]
            return self._build_bst(values)
        if case_number == 5 and action == "reset":
            disks = payload.get("disks")
            if isinstance(disks, bool) or not isinstance(disks, int):
                return False, "Choose a whole number of disks from 1 to 6."
            if disks < 1 or disks > 6:
                return False, "Choose a whole number of disks from 1 to 6."
            self._reset_hanoi(disks)
            return True, "{} disks set on peg A. The recursive solution needs {} moves.".format(
                disks, len(self.hanoi["moves"])
            )
        if case_number == 5 and action == "next":
            return self._advance_hanoi()
        raise ValueError("That action is not available for this case.")

    def _apply_parking(self, case_number, action, payload):
        parking = self.stack if case_number == 1 else self.queue
        plate = payload.get("plate")
        try:
            if action == "arrive":
                message = parking.arrive(plate)
            elif action == "depart":
                message = parking.depart(plate)
            else:
                raise ValueError("Choose an arrival or departure action.")
            return True, message
        except ValueError as error:
            return False, str(error)

    def _parse_expression(self, expression):
        self.expression["expression"] = expression
        try:
            tokens, root = expression_case.parse_expression(expression)
            self.expression.update({
                "tokens": tokens,
                "root": serialize_tree(root),
                "error": "",
            })
            return True, "Expression parsed by the Python expression-tree case study."
        except ValueError as error:
            self.expression.update({
                "tokens": [],
                "root": None,
                "error": str(error),
            })
            return False, str(error)
        except RecursionError:
            self.expression.update({
                "tokens": [],
                "root": None,
                "error": "Expression is nested too deeply to parse.",
            })
            return False, self.expression["error"]

    def _build_bst(self, text):
        self.bst["input"] = text
        try:
            values = bst_case.parse_values(text)
            if len(values) > 200:
                raise ValueError("Enter no more than 200 values.")
            root = bst_case.build_tree(values)
            self.bst.update({
                "values": [value for value, _ in values],
                "root": serialize_tree(root),
                "inorder": bst_case.inorder(root),
                "error": "",
            })
            return True, "BST built by the Python search-tree case study."
        except ValueError as error:
            self.bst.update({
                "values": [],
                "root": None,
                "inorder": [],
                "error": str(error),
            })
            return False, str(error)
        except RecursionError:
            self.bst.update({
                "values": [],
                "root": None,
                "inorder": [],
                "error": "This input creates a tree that is too deep to display.",
            })
            return False, self.bst["error"]

    def _reset_hanoi(self, disks):
        moves = list(hanoi_case.generate_hanoi_moves(disks, "A", "B", "C"))
        self.hanoi = {
            "disks": disks,
            "moves": moves,
            "moveIndex": 0,
            "pegs": [list(range(disks, 0, -1)), [], []],
        }

    def _advance_hanoi(self):
        if self.hanoi["moveIndex"] >= len(self.hanoi["moves"]):
            return False, "The puzzle is already complete."

        move = self.hanoi["moves"][self.hanoi["moveIndex"]]
        peg_names = "ABC"
        source = peg_names.index(move["from"])
        destination = peg_names.index(move["to"])
        disk = self.hanoi["pegs"][source][-1]
        if disk != move["disk"]:
            return False, "The recursive move does not match the current peg state."
        if (self.hanoi["pegs"][destination]
                and self.hanoi["pegs"][destination][-1] < disk):
            return False, "A larger disk cannot sit on a smaller disk."

        self.hanoi["pegs"][source].pop()
        self.hanoi["pegs"][destination].append(disk)
        self.hanoi["moveIndex"] += 1
        if self.hanoi["moveIndex"] == len(self.hanoi["moves"]):
            return True, "Puzzle solved in {} moves.".format(
                self.hanoi["moveIndex"]
            )
        return True, "Moved disk {} from peg {} to peg {}.".format(
            disk, move["from"], move["to"]
        )


def get_session(session_id):
    with sessions_lock:
        if session_id not in sessions:
            sessions[session_id] = FarmSession()
        return sessions[session_id]


class QuietThreadingHTTPServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        import sys
        exc_type, _, _ = sys.exc_info()
        if exc_type in (BrokenPipeError, ConnectionResetError):
            return
        super().handle_error(request, client_address)


class FarmRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, status, data):
        encoded = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            page_path = BASE_DIR / "index.html"
            if not page_path.is_file():
                self.send_json(404, {"error": "index.html not found."})
                return
            page = page_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(page)
            return

        if parsed.path != "/api/state":
            self.send_json(404, {"error": "Not found."})
            return

        params = parse_qs(parsed.query)
        try:
            session_id = normalize_session_id(
                params.get("sessionId", [None])[0]
            )
            case_number = int(params.get("case", ["0"])[0])
            if case_number < 1 or case_number > 5:
                raise ValueError("Case number must be from 1 to 5.")
            session = get_session(session_id)
            with sessions_lock:
                state = session.snapshot(case_number)
            self.send_json(200, {"state": state})
        except (ValueError, TypeError) as error:
            self.send_json(400, {"error": str(error)})

    def do_POST(self):
        if urlparse(self.path).path != "/api/action":
            self.send_json(404, {"error": "Not found."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length < 1 or content_length > MAX_REQUEST_SIZE:
                raise ValueError("Request body must be between 1 byte and 1 MB.")
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object.")
            session_id = normalize_session_id(payload.get("sessionId"))
            case_number = payload.get("case")
            action = payload.get("action")
            if isinstance(case_number, bool) or case_number not in range(1, 6):
                raise ValueError("Case number must be from 1 to 5.")
            if not isinstance(action, str):
                raise ValueError("An action is required.")
            session = get_session(session_id)
            with sessions_lock:
                ok, message = session.apply(case_number, action, payload)
                state = session.snapshot(case_number)
            self.send_json(200, {
                "ok": ok,
                "message": message,
                "state": state,
            })
        except (ValueError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as error:
            self.send_json(400, {"error": str(error)})


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    try:
        port = int(os.environ.get("PORT", "8000"))
    except ValueError as error:
        raise ValueError("PORT must be an integer.") from error
    if not 1 <= port <= 65535:
        raise ValueError("PORT must be between 1 and 65535.")

    address = (host, port)
    server = QuietThreadingHTTPServer(address, FarmRequestHandler)
    print("Fieldwork DSA is listening on {}:{}.".format(host, port))
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Fieldwork DSA.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
