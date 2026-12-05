
from DobotEDU import *
import tkinter as tk
from tkinter import messagebox
import cv2
import numpy as np
import time
import os
import csv
import uuid
from datetime import datetime

# =====================================
# ROBOT SETTINGS
# =====================================

ROBOT_SPEED = 60

MOVEMENT_DELAY = 0.2
SUCTION_DELAY = 1.0
HOME_DELAY = 0.5
CAMERA_STABILIZATION_DELAY = 2.0

R = 0

TRAVEL_Z = 52.34

PICKUP_Z = -43.58
PICKUP_HOVER_Z = -23.58

PLACE_Z = -44.02

BOARD_PICKUP_Z = -44.02
BOARD_HOVER_Z = -24.02

STORAGE_PLACE_Z = -43.58

HOME_X = 240
HOME_Y = 0
HOME_Z = 140
HOME_R = 0

# =====================================
# BOARD COORDINATES
# =====================================

BOARD_POSITIONS = [
    (328.75, 38.20),
    (328.75, 2.42),
    (328.75, -33.36),

    (295.05, 38.20),
    (295.05, 2.42),
    (295.05, -33.36),

    (261.35, 38.20),
    (261.35, 2.42),
    (261.35, -33.36)
]

# =====================================
# ORIGINAL O STORAGE POSITIONS
# =====================================

O_POSITIONS = [
    (276.93, -111.66),
    (245.99, -111.66),
    (300.74, -111.66),
    (324.62, -111.66),
    (350.13, -111.66)
]

# =====================================
# CAMERA SETTINGS
# =====================================

CAMERA_INDEX = 1

BOARD_SIZE = 450
CELL_SIZE = 150

DISPLAY_WIDTH = 480
DISPLAY_HEIGHT = 360

CHANGE_THRESHOLD = 30
OCCUPANCY_THRESHOLD = 0.15
SOLIDITY_THRESHOLD = 0.90
CIRCULARITY_THRESHOLD = 0.70

MARGIN = 20
STABLE_FRAMES = 15
VERIFICATION_TIMEOUT = 15

# =====================================
# GUI COLORS
# =====================================

BG = "#101827"
PANEL = "#1e293b"
BLUE = "#2563eb"
LIGHT_BLUE = "#60a5fa"
RED = "#f87171"
GREEN = "#22c55e"
GOLD = "#fbbf24"
WHITE = "#ffffff"
GRAY = "#94a3b8"

# =====================================
# RESULTS STORAGE
# =====================================

RESULTS_FOLDER = os.path.join(
    os.path.expanduser("~"),
    "Dobot_Game_Results"
)

HISTORY_FILE = os.path.join(
    RESULTS_FOLDER,
    "game_history.csv"
)

# =====================================
# GAME LOGIC
# =====================================

WINNING_COMBINATIONS = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),

    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),

    (0, 4, 8),
    (2, 4, 6)
]


def check_winner(board):

    for a, b, c in WINNING_COMBINATIONS:

        if (
            board[a] == board[b] == board[c]
            and board[a] in ("X", "O")
        ):
            return board[a]

    if " " not in board and "?" not in board:
        return "Draw"

    return None


def winning_line(board):

    for a, b, c in WINNING_COMBINATIONS:

        if (
            board[a] == board[b] == board[c]
            and board[a] in ("X", "O")
        ):
            return a, b, c

    return None


def minimax(board, depth, maximizing):

    winner = check_winner(board)

    if winner == "O":
        return 10 - depth

    if winner == "X":
        return depth - 10

    if winner == "Draw":
        return 0

    if maximizing:

        score = -1000

        for i in range(9):

            if board[i] == " ":

                board[i] = "O"

                score = max(
                    score,
                    minimax(board, depth + 1, False)
                )

                board[i] = " "

        return score

    else:

        score = 1000

        for i in range(9):

            if board[i] == " ":

                board[i] = "X"

                score = min(
                    score,
                    minimax(board, depth + 1, True)
                )

                board[i] = " "

        return score


def best_move(board):

    best_score = -1000
    selected_square = None

    move_order = [
        4, 0, 2, 6, 8, 1, 3, 5, 7
    ]

    for i in move_order:

        if board[i] == " ":

            board[i] = "O"

            score = minimax(board, 0, False)

            board[i] = " "

            if score > best_score:

                best_score = score
                selected_square = i

    return selected_square


def valid_human_move(previous, current):

    if "?" in current:
        return False

    changes = [
        i for i in range(9)
        if previous[i] != current[i]
    ]

    if len(changes) != 1:
        return False

    square = changes[0]

    return (
        previous[square] == " "
        and current[square] == "X"
    )

# =====================================
# ROBOT MOVEMENT FUNCTIONS
# =====================================


def configure_speed():

    result = m_lite.set_armspeed_ratio(
        set_type=1,
        set_value=ROBOT_SPEED
    )

    if result is not True:
        raise RuntimeError("Speed setting failed")

    print("Robot speed:", ROBOT_SPEED, "%")


def move_to(x, y, z, r=R, delay=MOVEMENT_DELAY):

    print("Moving to:", x, y, z)

    result = m_lite.set_ptpcmd(
        1, x, y, z, r
    )

    if result is not True:

        raise RuntimeError(
            "Movement failed at "
            + str((x, y, z))
        )

    time.sleep(delay)


def suction_on():

    result = m_lite.set_endeffector_suctioncup(
        enable=True,
        on=True
    )

    if result is False:
        raise RuntimeError("Suction ON failed")

    time.sleep(SUCTION_DELAY)


def suction_off():

    result = m_lite.set_endeffector_suctioncup(
        enable=True,
        on=False
    )

    if result is False:
        raise RuntimeError("Suction OFF failed")

    time.sleep(SUCTION_DELAY)


def go_home():

    move_to(
        HOME_X,
        HOME_Y,
        TRAVEL_Z
    )

    move_to(
        HOME_X,
        HOME_Y,
        HOME_Z,
        HOME_R,
        HOME_DELAY
    )

    time.sleep(CAMERA_STABILIZATION_DELAY)


def pick_and_place(index, square):

    start = time.monotonic()

    pick_x, pick_y = O_POSITIONS[index]

    place_x, place_y = BOARD_POSITIONS[square]

    suction_off()

    move_to(HOME_X, HOME_Y, TRAVEL_Z)

    move_to(pick_x, pick_y, TRAVEL_Z)

    move_to(pick_x, pick_y, PICKUP_HOVER_Z)

    move_to(pick_x, pick_y, PICKUP_Z)

    suction_on()

    move_to(pick_x, pick_y, TRAVEL_Z)

    move_to(place_x, place_y, TRAVEL_Z)

    move_to(place_x, place_y, PLACE_Z)

    suction_off()

    move_to(place_x, place_y, TRAVEL_Z)

    go_home()

    elapsed = time.monotonic() - start

    print("Placement time:", round(elapsed, 2))

    return elapsed


def retrieve_o(index, square):

    start = time.monotonic()

    pick_x, pick_y = BOARD_POSITIONS[square]

    place_x, place_y = O_POSITIONS[index]

    suction_off()

    move_to(HOME_X, HOME_Y, TRAVEL_Z)

    move_to(pick_x, pick_y, TRAVEL_Z)

    move_to(pick_x, pick_y, BOARD_HOVER_Z)

    move_to(pick_x, pick_y, BOARD_PICKUP_Z)

    suction_on()

    move_to(pick_x, pick_y, TRAVEL_Z)

    move_to(place_x, place_y, TRAVEL_Z)

    move_to(place_x, place_y, STORAGE_PLACE_Z)

    suction_off()

    move_to(place_x, place_y, TRAVEL_Z)

    go_home()

    elapsed = time.monotonic() - start

    print("Retrieval time:", round(elapsed, 2))

    return elapsed

# =====================================
# CAMERA RECOGNITION
# =====================================


def warp_board(frame, points):

    source = np.float32(points)

    destination = np.float32([
        [0, 0],
        [BOARD_SIZE - 1, 0],
        [BOARD_SIZE - 1, BOARD_SIZE - 1],
        [0, BOARD_SIZE - 1]
    ])

    matrix = cv2.getPerspectiveTransform(
        source,
        destination
    )

    return cv2.warpPerspective(
        frame,
        matrix,
        (BOARD_SIZE, BOARD_SIZE)
    )


def grayscale(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    return cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )


def classify_piece(cell):

    contours, _ = cv2.findContours(
        cell.copy(),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        return "?"

    contour = max(
        contours,
        key=cv2.contourArea
    )

    area = cv2.contourArea(contour)

    if area < 100:
        return "?"

    perimeter = cv2.arcLength(
        contour,
        True
    )

    hull = cv2.convexHull(contour)

    hull_area = cv2.contourArea(hull)

    if perimeter == 0 or hull_area == 0:
        return "?"

    solidity = area / hull_area

    circularity = (
        4 * np.pi * area
        / perimeter ** 2
    )

    if solidity < SOLIDITY_THRESHOLD:
        return "X"

    if circularity >= CIRCULARITY_THRESHOLD:
        return "O"

    return "?"


def detect_board(board_image, background):

    gray = grayscale(board_image)

    difference = cv2.absdiff(
        background,
        gray
    )

    _, mask = cv2.threshold(
        difference,
        CHANGE_THRESHOLD,
        255,
        cv2.THRESH_BINARY
    )

    board = [" "] * 9

    for row in range(3):

        for col in range(3):

            square = row * 3 + col

            x1 = col * CELL_SIZE
            y1 = row * CELL_SIZE

            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE

            cell = mask[
                y1 + MARGIN:y2 - MARGIN,
                x1 + MARGIN:x2 - MARGIN
            ]

            ratio = (
                cv2.countNonZero(cell)
                / cell.size
            )

            if ratio < OCCUPANCY_THRESHOLD:

                board[square] = " "

            else:

                board[square] = classify_piece(cell)

    return board


def convert_image(frame, width, height):

    resized = cv2.resize(
        frame,
        (width, height)
    )

    success, encoded = cv2.imencode(
        ".png",
        resized
    )

    if not success:
        raise RuntimeError("Image conversion failed")

    return tk.PhotoImage(
        data=encoded.tobytes(),
        format="png"
    )

# =====================================
# MAIN GUI APPLICATION
# =====================================


class TicTacToeApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Dobot Tic-Tac-Toe")

        self.root.geometry("900x700")

        self.root.configure(bg=BG)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_program
        )

        self.camera = None
        self.running = True
        self.busy = False

        self.player_name = ""

        self.results_window = None
        self.latest_frame = None
        self.latest_board_image = None

        self.camera_ok = False

        self.reset_variables()

        self.welcome_screen()

        self.root.after(
            30,
            self.update_camera
        )

    # =================================
    # RESET GAME VARIABLES
    # =================================

    def reset_variables(self):

        self.points = []
        self.background = None

        self.game_board = [" "] * 9
        self.detected_board = ["?"] * 9

        self.pending_board = None
        self.stable_count = 0

        self.expected_board = None
        self.verification_deadline = None

        self.piece_index = 0

        self.placement_history = []

        self.pending_placement = None
        self.pending_retrieval = None

        self.robot_times = []
        self.clearing_times = []

        self.game_start_time = None
        self.clearing_start_time = None

        self.final_photo = None
        self.result_card = None
        self.result_path = None

        self.state = "WELCOME"

    # =================================
    # GUI HELPERS
    # =================================

    def clear_window(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    def make_button(
        self,
        parent,
        text,
        command,
        color=BLUE
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 11, "bold"),
            bg=color,
            fg=WHITE,
            activebackground=color,
            padx=12,
            pady=8
        )

    def set_status(self, text, color=WHITE):

        print(text)

        self.status_label.config(
            text=text,
            fg=color
        )

    def stable(self):

        return (
            self.camera_ok
            and self.stable_count >= STABLE_FRAMES
            and "?" not in self.detected_board
        )

    def invalidate_camera(self):

        self.camera_ok = False
        self.latest_frame = None
        self.latest_board_image = None

        self.detected_board = ["?"] * 9

        self.pending_board = None
        self.stable_count = 0

    # =================================
    # WELCOME SCREEN
    # =================================

    def welcome_screen(self):

        self.clear_window()

        self.state = "WELCOME"

        tk.Label(
            self.root,
            text="DOBOT TIC-TAC-TOE",
            font=("Arial", 32, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=(65, 15))

        tk.Label(
            self.root,
            text="HUMAN VS. ROBOT",
            font=("Arial", 20, "bold"),
            bg=BG,
            fg=LIGHT_BLUE
        ).pack(pady=10)

        tk.Label(
            self.root,
            text="X   vs.   O",
            font=("Arial", 65, "bold"),
            bg=BG,
            fg=GOLD
        ).pack(pady=20)

        tk.Label(
            self.root,
            text="Enter your nickname",
            font=("Arial", 16),
            bg=BG,
            fg=WHITE
        ).pack(pady=10)

        self.nickname_entry = tk.Entry(
            self.root,
            font=("Arial", 20),
            justify="center",
            width=24
        )

        self.nickname_entry.pack(pady=10)

        self.nickname_entry.focus_set()

        self.make_button(
            self.root,
            "CONTINUE",
            self.open_game
        ).pack(pady=20)

        self.nickname_entry.bind(
            "<Return>",
            lambda event: self.open_game()
        )

        tk.Label(
            self.root,
            text="You play X | Dobot plays O",
            font=("Arial", 13),
            bg=BG,
            fg=GRAY
        ).pack(pady=10)

    # =================================
    # OPEN GAME
    # =================================

    def open_game(self):

        if self.state != "WELCOME":
            return

        name = self.nickname_entry.get().strip()

        if not name:

            messagebox.showwarning(
                "Nickname required",
                "Please enter a nickname."
            )

            return

        if len(name) > 24:

            messagebox.showwarning(
                "Nickname",
                "Use a maximum of 24 characters."
            )

            return

        ready = messagebox.askyesno(
            "Robot preparation",
            "Is the Dobot at home (240, 0, 140, 0)?\n"
            "Is the board empty?\n"
            "Are all five O pieces in storage?\n"
            "Is the suction cup empty and off?\n"
            "Is the workspace clear?"
        )

        if not ready:
            return

        self.player_name = name

        self.reset_variables()

        self.invalidate_camera()

        try:

            if self.camera is None:

                self.camera = cv2.VideoCapture(
                    CAMERA_INDEX,
                    cv2.CAP_DSHOW
                )

            if not self.camera.isOpened():

                raise RuntimeError(
                    "Unable to open Dobot camera"
                )

            configure_speed()

        except Exception as error:

            if self.camera is not None:

                self.camera.release()
                self.camera = None

            messagebox.showerror(
                "Setup error",
                str(error)
            )

            return

        self.game_screen()

    # =================================
    # MAIN GAME SCREEN
    # =================================

    def game_screen(self):

        self.clear_window()

        self.state = "CALIBRATION"

        tk.Label(
            self.root,
            text="DOBOT TIC-TAC-TOE",
            font=("Arial", 25, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=8)

        players = tk.Frame(
            self.root,
            bg=BG
        )

        players.pack(pady=4)

        tk.Label(
            players,
            text="X | " + self.player_name,
            font=("Arial", 16, "bold"),
            bg=PANEL,
            fg=LIGHT_BLUE,
            width=22
        ).grid(row=0, column=0, padx=8)

        tk.Label(
            players,
            text="O | Dobot",
            font=("Arial", 16, "bold"),
            bg=PANEL,
            fg=RED,
            width=22
        ).grid(row=0, column=1, padx=8)

        # Controls at bottom

        controls = tk.Frame(
            self.root,
            bg=BG
        )

        controls.pack(
            side="bottom",
            pady=10
        )

        self.buttons = {}

        button_settings = [
            ("B", "Capture Empty (B)", self.capture_background),
            ("S", "Start (S)", self.start_game),
            ("N", "Confirm Move (N)", self.confirm_move),
            ("C", "Retrieve O (C)", self.clear_next),
            ("V", "Verify Storage (V)", self.verify_storage),
            ("R", "Play Again (R)", self.play_again),
            ("P", "View Results (P)", self.show_results),
            ("Q", "Exit (Q)", self.close_program)
        ]

        for i, (key, text, command) in enumerate(
            button_settings
        ):

            button = self.make_button(
                controls,
                text,
                command
            )

            button.grid(
                row=i // 4,
                column=i % 4,
                padx=4,
                pady=4,
                sticky="ew"
            )

            self.buttons[key] = button

        self.status_label = tk.Label(
            self.root,
            text="Click the four board corners",
            font=("Arial", 12, "bold"),
            bg=BG,
            fg=GOLD,
            wraplength=800
        )

        self.status_label.pack(
            side="bottom",
            pady=5
        )

        self.state_label = tk.Label(
            self.root,
            text="CALIBRATION",
            font=("Arial", 13, "bold"),
            bg=BG,
            fg=GREEN
        )

        self.state_label.pack(pady=4)

        # Live camera canvas

        self.camera_canvas = tk.Canvas(
            self.root,
            width=DISPLAY_WIDTH,
            height=DISPLAY_HEIGHT,
            bg=PANEL,
            highlightthickness=0
        )

        self.camera_canvas.pack(pady=5)

        self.canvas_image = (
            self.camera_canvas.create_image(
                0, 0,
                anchor="nw"
            )
        )

        self.camera_canvas.bind(
            "<Button-1>",
            self.select_corner
        )

        self.info_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 11),
            bg=BG,
            fg=GRAY
        )

        self.info_label.pack(pady=3)

        self.root.bind(
            "<KeyPress>",
            self.keyboard_control
        )

        self.set_status(
            "Select top left, top right, "
            "bottom right, bottom left.",
            GOLD
        )

        self.update_controls()

    # =================================
    # KEYBOARD CONTROLS
    # =================================

    def keyboard_control(self, event):

        if self.state == "WELCOME":
            return

        if self.busy:
            return

        key = event.char.upper()

        button = self.buttons.get(key)

        if button is not None:

            if str(button["state"]) == "normal":
                button.invoke()

    def update_controls(self):

        if self.state == "WELCOME":
            return

        allowed = {"Q"}

        if not self.busy:

            if self.state == "CALIBRATION":

                if len(self.points) == 4:
                    allowed.add("B")

            elif self.state == "READY":

                allowed.update(["B", "S"])

            elif self.state == "HUMAN TURN":

                allowed.add("N")

            elif self.state in (
                "GAME OVER",
                "CLEAR READY"
            ):

                allowed.add("C")

            elif self.state == "CHECK STORAGE":

                allowed.add("V")

            elif self.state == "BOARD CLEARED":

                allowed.add("R")

            if self.final_photo is not None:

                allowed.add("P")

        else:

            allowed = set()

        for key, button in self.buttons.items():

            button.config(
                state=(
                    "normal"
                    if key in allowed
                    else "disabled"
                )
            )

        self.state_label.config(
            text=self.state
        )

        self.info_label.config(
            text=(
                "Robot moves: "
                + str(len(self.robot_times))
                + "  |  Robot time: "
                + str(round(sum(self.robot_times), 2))
                + " s"
            )
        )

    # =================================
    # CAMERA CALIBRATION
    # =================================

    def select_corner(self, event):

        if self.state != "CALIBRATION":
            return

        if self.latest_frame is None:
            return

        if len(self.points) >= 4:
            return

        if not (
            0 <= event.x < DISPLAY_WIDTH
            and 0 <= event.y < DISPLAY_HEIGHT
        ):
            return

        height, width = self.latest_frame.shape[:2]

        x = int(
            event.x * width / DISPLAY_WIDTH
        )

        y = int(
            event.y * height / DISPLAY_HEIGHT
        )

        self.points.append((x, y))

        print("Corner", len(self.points), x, y)

        if len(self.points) == 4:

            polygon = np.array(
                self.points,
                dtype=np.int32
            )

            if (
                not cv2.isContourConvex(polygon)
                or cv2.contourArea(polygon) < 1000
            ):

                self.points.clear()

                self.set_status(
                    "Invalid corners. Select them again.",
                    RED
                )

                return

            self.set_status(
                "Corners selected. Empty the board "
                "and press B.",
                GREEN
            )

        else:

            self.set_status(
                str(len(self.points))
                + " of 4 corners selected",
                GOLD
            )

        self.update_controls()

    def capture_background(self):

        if self.state not in (
            "CALIBRATION",
            "READY"
        ):
            return

        if (
            len(self.points) != 4
            or self.latest_frame is None
            or not self.camera_ok
        ):

            self.set_status(
                "Camera calibration required.",
                RED
            )

            return

        confirmed = messagebox.askyesno(
            "Empty board",
            "Confirm the board is completely empty "
            "and your hands are out of view."
        )

        if not confirmed:
            return

        success, frame = self.camera.read()

        if not success:

            self.invalidate_camera()

            self.set_status(
                "Unable to capture empty board.",
                RED
            )

            return

        self.background = grayscale(
            warp_board(frame, self.points)
        )

        self.pending_board = None
        self.stable_count = 0

        self.state = "READY"

        self.set_status(
            "Empty board captured. Press S "
            "when recognition is stable.",
            GREEN
        )

        self.update_controls()

    # =================================
    # LIVE CAMERA
    # =================================

    def update_camera(self):

        if not self.running:
            return

        try:

            if (
                self.camera is not None
                and self.state != "WELCOME"
                and not self.busy
            ):

                success, frame = self.camera.read()

                if not success:

                    self.invalidate_camera()

                    self.set_status(
                        "Camera disconnected or unreadable.",
                        RED
                    )

                    self.check_verification()

                else:

                    self.camera_ok = True

                    self.latest_frame = frame.copy()

                    display = frame.copy()

                    if self.background is None:

                        for i, point in enumerate(
                            self.points
                        ):

                            cv2.circle(
                                display,
                                point,
                                5,
                                (0, 255, 255),
                                -1
                            )

                            cv2.putText(
                                display,
                                str(i + 1),
                                (point[0] + 8, point[1] - 8),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                (0, 255, 255),
                                2
                            )

                        if len(self.points) == 4:

                            cv2.polylines(
                                display,
                                [np.array(
                                    self.points,
                                    dtype=np.int32
                                )],
                                True,
                                (0, 255, 255),
                                2
                            )

                    else:

                        board_image = warp_board(
                            frame,
                            self.points
                        )

                        self.latest_board_image = (
                            board_image.copy()
                        )

                        self.detected_board = detect_board(
                            board_image,
                            self.background
                        )

                        if "?" in self.detected_board:

                            self.pending_board = None
                            self.stable_count = 0

                        elif (
                            self.detected_board
                            == self.pending_board
                        ):

                            self.stable_count += 1

                        else:

                            self.pending_board = (
                                self.detected_board.copy()
                            )

                            self.stable_count = 1

                        display = board_image.copy()

                        self.draw_recognition(display)

                    photo = convert_image(
                        display,
                        DISPLAY_WIDTH,
                        DISPLAY_HEIGHT
                    )

                    self.camera_canvas.itemconfig(
                        self.canvas_image,
                        image=photo
                    )

                    self.camera_canvas.image = photo

                    self.check_verification()

                self.update_controls()

        except Exception as error:

            self.fail(str(error))

        finally:

            if self.running:

                self.root.after(
                    30,
                    self.update_camera
                )

    def draw_recognition(self, image):

        for i, piece in enumerate(
            self.detected_board
        ):

            row = i // 3
            col = i % 3

            x1 = col * CELL_SIZE
            y1 = row * CELL_SIZE

            x2 = x1 + CELL_SIZE - 1
            y2 = y1 + CELL_SIZE - 1

            if piece == "X":

                color = (255, 0, 0)
                label = "X"

            elif piece == "O":

                color = (0, 0, 255)
                label = "O"

            elif piece == " ":

                color = (0, 255, 0)
                label = "Empty"

            else:

                color = (0, 255, 255)
                label = "?"

            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                color,
                2
            )

            cv2.putText(
                image,
                str(i) + " " + label,
                (x1 + 8, y1 + 22),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                color,
                2
            )

    # =================================
    # START GAME
    # =================================

    def start_game(self):

        if self.state != "READY":
            return

        if (
            not self.stable()
            or self.detected_board != [" "] * 9
        ):

            self.set_status(
                "Wait for a stable empty board.",
                RED
            )

            return

        self.game_start_time = time.monotonic()

        self.state = "HUMAN TURN"

        self.set_status(
            self.player_name
            + ", place your X, remove your hands "
            "and press N.",
            LIGHT_BLUE
        )

        self.update_controls()

    # =================================
    # HUMAN MOVE
    # =================================

    def confirm_move(self):

        if self.state != "HUMAN TURN":
            return

        if self.busy:
            return

        if not self.stable():

            self.set_status(
                "Wait for stable camera recognition.",
                GOLD
            )

            return

        if not valid_human_move(
            self.game_board,
            self.detected_board
        ):

            self.set_status(
                "Invalid move. Add exactly one X "
                "without moving existing pieces.",
                RED
            )

            return

        self.game_board = self.detected_board.copy()

        winner = check_winner(self.game_board)

        if winner is not None:

            self.finish_game(winner)

            return

        square = best_move(
            self.game_board.copy()
        )

        if (
            square is None
            or self.piece_index >= len(O_POSITIONS)
        ):

            self.fail("No valid robot move.")

            return

        self.expected_board = self.game_board.copy()

        self.expected_board[square] = "O"

        self.pending_placement = (
            self.piece_index,
            square
        )

        self.run_robot(
            lambda: pick_and_place(
                self.piece_index,
                square
            ),
            "VERIFYING O",
            self.robot_times,
            "Dobot is placing O in square "
            + str(square)
        )

    # =================================
    # ROBOT MOVEMENT LOCKOUT
    # =================================

    def run_robot(
        self,
        operation,
        next_state,
        timing_list,
        message
    ):

        if self.busy:
            return

        self.busy = True

        self.state = "ROBOT MOVING"

        self.set_status(
            message + ". Keep hands away.",
            GOLD
        )

        self.update_controls()

        self.root.update_idletasks()

        try:

            elapsed = operation()

            timing_list.append(elapsed)

            # Discard old camera frames

            for i in range(15):

                if not self.camera.grab():

                    raise RuntimeError(
                        "Camera refresh failed"
                    )

            self.invalidate_camera()

            self.verification_deadline = (
                time.monotonic()
                + VERIFICATION_TIMEOUT
            )

            self.state = next_state

            self.set_status(
                "Robot returned home. "
                "Verifying board...",
                GOLD
            )

        except Exception as error:

            self.fail(str(error))

        finally:

            self.busy = False

            self.update_controls()

    # =================================
    # VERIFY ROBOT MOVEMENTS
    # =================================

    def check_verification(self):

        if self.state not in (
            "VERIFYING O",
            "VERIFYING CLEAR"
        ):
            return

        if (
            self.stable()
            and self.detected_board
            == self.expected_board
        ):

            self.game_board = (
                self.expected_board.copy()
            )

            self.expected_board = None

            if self.state == "VERIFYING O":

                self.placement_history.append(
                    self.pending_placement
                )

                self.pending_placement = None

                self.piece_index += 1

                winner = check_winner(
                    self.game_board
                )

                if winner is not None:

                    self.finish_game(winner)

                else:

                    self.state = "HUMAN TURN"

                    self.set_status(
                        self.player_name
                        + ", your turn. "
                        "Place X and press N.",
                        LIGHT_BLUE
                    )

            else:

                index, square = (
                    self.pending_retrieval
                )

                self.state = "CHECK STORAGE"

                self.set_status(
                    "O" + str(index + 1)
                    + " removed. Inspect its storage "
                    "position and press V.",
                    GOLD
                )

        elif (
            time.monotonic()
            > self.verification_deadline
        ):

            self.fail(
                "Camera verification failed. "
                "Inspect the board and robot."
            )

    # =================================
    # GAME OVER
    # =================================

    def finish_game(self, winner):

        if self.latest_board_image is None:

            self.fail(
                "Final board photograph unavailable."
            )

            return

        self.state = "GAME OVER"

        self.winner = winner

        self.game_duration = (
            time.monotonic()
            - self.game_start_time
        )

        self.total_moves = sum(
            piece != " "
            for piece in self.game_board
        )

        self.finish_date = datetime.now()

        # Freeze the actual final photograph

        self.final_photo = (
            self.latest_board_image.copy()
        )

        # Highlight winning combination

        line = winning_line(
            self.game_board
        )

        if line is not None:

            first = line[0]
            last = line[2]

            start_point = (
                first % 3 * CELL_SIZE + 75,
                first // 3 * CELL_SIZE + 75
            )

            end_point = (
                last % 3 * CELL_SIZE + 75,
                last // 3 * CELL_SIZE + 75
            )

            cv2.line(
                self.final_photo,
                start_point,
                end_point,
                (0, 220, 0),
                7,
                cv2.LINE_AA
            )

        if winner == "X":

            self.result_text = (
                self.player_name + " wins!"
            )

        elif winner == "O":

            self.result_text = "Dobot wins!"

        else:

            self.result_text = "It's a draw!"

        self.result_card = self.create_result_card()

        try:

            self.save_results()

        except Exception as error:

            messagebox.showwarning(
                "Save error",
                "Results are still available, but "
                "automatic saving failed:\n"
                + str(error)
            )

        self.set_status(
            self.result_text
            + " Leave pieces in place. "
            "Check storage and press C to retrieve O.",
            GOLD
        )

        self.update_controls()

        self.show_results()

    # =================================
    # PERSONALIZED RESULT IMAGE
    # =================================

    def create_result_card(self):

        card = np.zeros(
            (780, 760, 3),
            dtype=np.uint8
        )

        card[:] = (39, 24, 16)

        def centered(text, y, scale, color):

            font = cv2.FONT_HERSHEY_SIMPLEX

            size = cv2.getTextSize(
                text,
                font,
                scale,
                2
            )[0]

            while size[0] > 710 and scale > 0.3:

                scale -= 0.05

                size = cv2.getTextSize(
                    text,
                    font,
                    scale,
                    2
                )[0]

            x = max(
                10,
                (760 - size[0]) // 2
            )

            cv2.putText(
                card,
                text,
                (x, y),
                font,
                scale,
                color,
                2,
                cv2.LINE_AA
            )

        centered(
            "DOBOT TIC-TAC-TOE",
            45,
            1.1,
            (255, 255, 255)
        )

        centered(
            self.player_name + " vs. Dobot",
            85,
            0.8,
            (250, 165, 96)
        )

        centered(
            self.result_text,
            130,
            1.0,
            (36, 191, 251)
        )

        # Actual photograph from Dobot camera

        photo = cv2.resize(
            self.final_photo,
            (450, 450)
        )

        card[155:605, 155:605] = photo

        centered(
            "Total moves: " + str(self.total_moves),
            640,
            0.7,
            (255, 255, 255)
        )

        centered(
            "Robot time: "
            + str(round(sum(self.robot_times), 2))
            + " seconds",
            675,
            0.7,
            (255, 255, 255)
        )

        centered(
            "Game duration: "
            + str(round(self.game_duration, 2))
            + " seconds",
            710,
            0.7,
            (255, 255, 255)
        )

        centered(
            self.finish_date.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            750,
            0.55,
            (180, 180, 180)
        )

        return card

    # =================================
    # SAVE GAME RESULTS
    # =================================

    def save_results(self):

        os.makedirs(
            RESULTS_FOLDER,
            exist_ok=True
        )

        safe_name = "".join(
            c for c in self.player_name
            if c.isalnum() or c in "-_"
        )

        if not safe_name:
            safe_name = "Player"

        timestamp = self.finish_date.strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = (
            "Game_"
            + safe_name
            + "_"
            + timestamp
            + "_"
            + uuid.uuid4().hex[:6]
            + ".png"
        )

        path = os.path.join(
            RESULTS_FOLDER,
            filename
        )

        success, encoded = cv2.imencode(
            ".png",
            self.result_card
        )

        if not success:

            raise RuntimeError(
                "Result image encoding failed"
            )

        with open(path, "wb") as file:

            file.write(encoded.tobytes())

        self.result_path = path

        new_file = (
            not os.path.exists(HISTORY_FILE)
            or os.path.getsize(HISTORY_FILE) == 0
        )

        # Protect spreadsheet applications from
        # nicknames interpreted as formulas.

        csv_name = self.player_name

        if csv_name.startswith(
            ("=", "+", "-", "@")
        ):

            csv_name = "'" + csv_name

        with open(
            HISTORY_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            if new_file:

                writer.writerow([
                    "Date",
                    "Player",
                    "Winner",
                    "Total Moves",
                    "Robot Moves",
                    "Robot Time",
                    "Game Duration",
                    "Photo"
                ])

            winner_name = {
                "X": csv_name,
                "O": "Dobot",
                "Draw": "Draw"
            }[self.winner]

            writer.writerow([
                self.finish_date.strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                csv_name,
                winner_name,
                self.total_moves,
                len(self.robot_times),
                round(sum(self.robot_times), 2),
                round(self.game_duration, 2),
                filename
            ])

        print("Results saved:", path)

    # =================================
    # RESULTS WINDOW
    # =================================

    def show_results(self):

        if self.result_card is None:
            return

        if (
            self.results_window is not None
            and self.results_window.winfo_exists()
        ):

            self.results_window.lift()

            return

        results = tk.Toplevel(self.root)

        self.results_window = results

        results.title("Dobot Game Results")

        results.geometry("620x700")

        results.configure(bg=BG)

        controls = tk.Frame(
            results,
            bg=BG
        )

        controls.pack(
            side="bottom",
            pady=10
        )

        self.make_button(
            controls,
            "OPEN RESULTS FOLDER",
            self.open_results_folder,
            "#15803d"
        ).grid(row=0, column=0, padx=5)

        self.make_button(
            controls,
            "RETURN TO GAME",
            results.destroy,
            BLUE
        ).grid(row=0, column=1, padx=5)

        photo = convert_image(
            self.result_card,
            530,
            544
        )

        image_label = tk.Label(
            results,
            image=photo,
            bg=BG
        )

        image_label.image = photo

        image_label.pack(pady=8)

        tk.Label(
            results,
            text=self.result_text,
            font=("Arial", 16, "bold"),
            bg=BG,
            fg=GOLD
        ).pack(pady=3)

        tk.Label(
            results,
            text=(
                "Result image saved"
                if self.result_path
                else "Result image not saved"
            ),
            font=("Arial", 11),
            bg=BG,
            fg=GREEN if self.result_path else RED
        ).pack(pady=3)

    def open_results_folder(self):

        try:

            os.makedirs(
                RESULTS_FOLDER,
                exist_ok=True
            )

            os.startfile(RESULTS_FOLDER)

        except Exception as error:

            messagebox.showerror(
                "Folder error",
                str(error)
            )

    # =================================
    # CLEAR BOARD
    # =================================

    def clear_next(self):

        if self.state not in (
            "GAME OVER",
            "CLEAR READY"
        ):
            return

        if self.busy:
            return

        if (
            not self.stable()
            or self.detected_board
            != self.game_board
        ):

            self.set_status(
                "Board does not match recorded game. "
                "Do not move the pieces.",
                RED
            )

            return

        recorded_squares = sorted(
            square
            for index, square
            in self.placement_history
        )

        actual_squares = [
            i for i in range(9)
            if self.game_board[i] == "O"
        ]

        if recorded_squares != actual_squares:

            self.fail("O placement history mismatch.")

            return

        if not self.placement_history:

            self.state = "BOARD CLEARED"

            self.set_status(
                "Remove the X pieces manually.",
                GREEN
            )

            self.update_controls()

            return

        if self.clearing_start_time is None:

            self.clearing_start_time = (
                time.monotonic()
            )

        index, square = (
            self.placement_history[0]
        )

        self.pending_retrieval = (
            index,
            square
        )

        self.expected_board = (
            self.game_board.copy()
        )

        self.expected_board[square] = " "

        self.run_robot(
            lambda: retrieve_o(index, square),
            "VERIFYING CLEAR",
            self.clearing_times,
            "Returning O" + str(index + 1)
            + " to storage"
        )

    # =================================
    # VERIFY STORAGE
    # =================================

    def verify_storage(self):

        if self.state != "CHECK STORAGE":
            return

        if (
            not self.stable()
            or self.detected_board
            != self.game_board
        ):

            self.set_status(
                "Wait for board verification.",
                RED
            )

            return

        index, square = (
            self.pending_retrieval
        )

        self.placement_history.remove(
            self.pending_retrieval
        )

        self.pending_retrieval = None

        print(
            "Storage return confirmed for O",
            index + 1
        )

        if self.placement_history:

            self.state = "CLEAR READY"

            self.set_status(
                str(len(self.placement_history))
                + " O pieces remaining. "
                "Check next storage slot, "
                "remove hands and press C.",
                GOLD
            )

        else:

            self.state = "BOARD CLEARED"

            print(
                "Total robot clearing time:",
                round(sum(self.clearing_times), 2)
            )

            print(
                "Total elapsed clearing time:",
                round(
                    time.monotonic()
                    - self.clearing_start_time,
                    2
                )
            )

            self.set_status(
                "All O pieces returned! "
                "Remove X pieces, check storage "
                "and press R.",
                GREEN
            )

        self.update_controls()

    # =================================
    # PLAY AGAIN
    # =================================

    def play_again(self):

        if self.state != "BOARD CLEARED":
            return

        if (
            not self.stable()
            or self.detected_board != [" "] * 9
        ):

            self.set_status(
                "Remove all X pieces and wait "
                "for a stable empty board.",
                RED
            )

            return

        if (
            self.placement_history
            or self.pending_placement is not None
            or self.pending_retrieval is not None
        ):

            self.fail(
                "Unresolved piece history."
            )

            return

        confirmed = messagebox.askyesno(
            "New game",
            "Are all five O pieces correctly "
            "returned to their original positions?\n"
            "Is the robot at home?"
        )

        if not confirmed:
            return

        if (
            self.results_window is not None
            and self.results_window.winfo_exists()
        ):

            self.results_window.destroy()

        self.results_window = None

        self.reset_variables()

        self.invalidate_camera()

        self.root.unbind("<KeyPress>")

        self.welcome_screen()

    # =================================
    # ERROR HANDLING
    # =================================

    def fail(self, message):

        self.state = "ERROR"

        self.invalidate_camera()

        print("PROGRAM STOPPED:", message)

        if hasattr(self, "status_label"):

            self.set_status(
                message
                + " Manual inspection required.",
                RED
            )

            self.update_controls()

    # =================================
    # CLOSE PROGRAM
    # =================================

    def close_program(self):

        if self.busy:

            return

        if (
            self.placement_history
            or self.pending_placement is not None
            or self.pending_retrieval is not None
            or self.state == "ERROR"
        ):

            confirmed = messagebox.askyesno(
                "Exit game",
                "The board or storage may require "
                "manual recovery.\n"
                "Exit the program?"
            )

            if not confirmed:
                return

        self.running = False

        if self.camera is not None:

            self.camera.release()

            self.camera = None

        self.root.destroy()

        print("Dobot Tic-Tac-Toe closed")

# =====================================
# START APPLICATION
# =====================================

root = tk.Tk()

app = TicTacToeApp(root)

root.mainloop()

























