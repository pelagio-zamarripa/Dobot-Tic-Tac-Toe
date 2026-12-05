

from DobotEDU import *
import cv2
import numpy as np
import time

# =====================================
# SETTINGS
# =====================================

CAMERA_INDEX = 1

BOARD_SIZE = 450
CELL_SIZE = BOARD_SIZE // 3

CHANGE_THRESHOLD = 30
OCCUPANCY_THRESHOLD = 0.15

# Updated recognition thresholds
SOLIDITY_THRESHOLD = 0.90
CIRCULARITY_THRESHOLD = 0.70

MARGIN = 20

points = []
background = None

board_status = ["?"] * 9

# =====================================
# SELECT BOARD CORNERS
# =====================================

def select_corner(event, x, y, flags, param):

    if event == cv2.EVENT_LBUTTONDOWN:

        if len(points) < 4:

            points.append((x, y))

            print("Corner", len(points), ":", x, y)

# =====================================
# PERSPECTIVE CORRECTION
# =====================================

def get_board(frame):

    source = np.float32(points)

    destination = np.float32([
        [0, 0],
        [BOARD_SIZE - 1, 0],
        [BOARD_SIZE - 1, BOARD_SIZE - 1],
        [0, BOARD_SIZE - 1]
    ])

    matrix = cv2.getPerspectiveTransform(
        source, destination
    )

    return cv2.warpPerspective(
        frame,
        matrix,
        (BOARD_SIZE, BOARD_SIZE)
    )

# =====================================
# CLASSIFY X AND O
# =====================================

def classify_piece(cell):

    contours, _ = cv2.findContours(
        cell.copy(),
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        return "?", 0, 0

    contour = max(
        contours,
        key=cv2.contourArea
    )

    area = cv2.contourArea(contour)

    if area < 100:
        return "?", 0, 0

    perimeter = cv2.arcLength(
        contour, True
    )

    hull = cv2.convexHull(contour)

    hull_area = cv2.contourArea(hull)

    if hull_area == 0 or perimeter == 0:
        return "?", 0, 0

    solidity = area / hull_area

    circularity = (
        4 * np.pi * area /
        (perimeter ** 2)
    )

    # Identify X piece

    if solidity < SOLIDITY_THRESHOLD:

        piece = "X"

    # Identify O piece

    elif circularity >= CIRCULARITY_THRESHOLD:

        piece = "O"

    # Unrecognized piece

    else:

        piece = "?"

    return piece, solidity, circularity

# =====================================
# OPEN DOBOT CAMERA
# =====================================

print("Starting X and O recognition")

camera = cv2.VideoCapture(
    CAMERA_INDEX, cv2.CAP_DSHOW
)

try:

    if not camera.isOpened():

        print("Unable to open Dobot camera")

    else:

        time.sleep(2)

        cv2.namedWindow("Board Calibration")

        cv2.setMouseCallback(
            "Board Calibration",
            select_corner
        )

        print("Click the four board corners")
        print("1. Top left")
        print("2. Top right")
        print("3. Bottom right")
        print("4. Bottom left")

        print("B = Capture empty board")
        print("P = Print board status")
        print("R = Reset calibration")
        print("Q = Quit")

        # =====================================
        # MAIN CAMERA LOOP
        # =====================================

        while True:

            success, frame = camera.read()

            if not success:

                print("Unable to capture image")
                break

            display = frame.copy()

            # Display selected corners

            for i, point in enumerate(points):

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

            # =====================================
            # PROCESS CALIBRATED BOARD
            # =====================================

            if len(points) == 4:

                board_image = get_board(frame)

                gray = cv2.cvtColor(
                    board_image,
                    cv2.COLOR_BGR2GRAY
                )

                gray = cv2.GaussianBlur(
                    gray, (5, 5), 0
                )

                result = board_image.copy()

                # Compare current board
                # against empty board

                if background is not None:

                    difference = cv2.absdiff(
                        background, gray
                    )

                    _, mask = cv2.threshold(
                        difference,
                        CHANGE_THRESHOLD,
                        255,
                        cv2.THRESH_BINARY
                    )

                    cv2.imshow(
                        "Difference Mask", mask
                    )

                # =====================================
                # ANALYZE ALL NINE SQUARES
                # =====================================

                for row in range(3):

                    for col in range(3):

                        square = row * 3 + col

                        x1 = col * CELL_SIZE
                        y1 = row * CELL_SIZE

                        x2 = x1 + CELL_SIZE
                        y2 = y1 + CELL_SIZE

                        label = "?"
                        color = (0, 255, 255)

                        if background is not None:

                            cell = mask[
                                y1 + MARGIN:y2 - MARGIN,
                                x1 + MARGIN:x2 - MARGIN
                            ]

                            ratio = (
                                cv2.countNonZero(cell)
                                / cell.size
                            )

                            # =========================
                            # EMPTY SQUARE
                            # =========================

                            if ratio < OCCUPANCY_THRESHOLD:

                                label = "Empty"

                                color = (0, 255, 0)

                                board_status[square] = " "

                            # =========================
                            # OCCUPIED SQUARE
                            # =========================

                            else:

                                piece, solidity, circularity = (
                                    classify_piece(cell)
                                )

                                label = piece

                                board_status[square] = piece

                                # X = Blue

                                if piece == "X":

                                    color = (255, 0, 0)

                                # O = Red

                                elif piece == "O":

                                    color = (0, 0, 255)

                                # Unknown = Yellow

                                else:

                                    color = (0, 255, 255)

                                # Display solidity

                                cv2.putText(
                                    result,
                                    "S:" + str(round(solidity, 2)),
                                    (x1 + 8, y2 - 30),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.45,
                                    color,
                                    1
                                )

                                # Display circularity

                                cv2.putText(
                                    result,
                                    "C:" + str(round(circularity, 2)),
                                    (x1 + 8, y2 - 12),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.45,
                                    color,
                                    1
                                )

                        # Draw square outline

                        cv2.rectangle(
                            result,
                            (x1, y1),
                            (x2 - 1, y2 - 1),
                            color,
                            2
                        )

                        # Display square number
                        # and detected piece

                        cv2.putText(
                            result,
                            str(square) + " " + label,
                            (x1 + 8, y1 + 25),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            color,
                            2
                        )

                cv2.imshow(
                    "X and O Recognition", result
                )

                cv2.polylines(
                    display,
                    [np.array(points, dtype=np.int32)],
                    True,
                    (0, 255, 255),
                    2
                )

            cv2.imshow(
                "Board Calibration", display
            )

            key = cv2.waitKey(1) & 0xFF

            # =====================================
            # B - CAPTURE EMPTY BOARD
            # =====================================

            if key in (ord("b"), ord("B")):

                if len(points) == 4:

                    background = gray.copy()

                    print("Empty board captured")

                else:

                    print("Select four corners first")

            # =====================================
            # P - PRINT BOARD STATUS
            # =====================================

            if key in (ord("p"), ord("P")):

                print("Current board status:")

                print(board_status[0:3])
                print(board_status[3:6])
                print(board_status[6:9])

                print("Full board:", board_status)

            # =====================================
            # R - RESET CALIBRATION
            # =====================================

            if key in (ord("r"), ord("R")):

                points.clear()

                background = None

                board_status = ["?"] * 9

                print("Calibration reset")

            # =====================================
            # Q - EXIT PROGRAM
            # =====================================

            if key in (ord("q"), ord("Q")):

                break

finally:

    camera.release()

    cv2.destroyAllWindows()

    print("Recognition test completed")

























