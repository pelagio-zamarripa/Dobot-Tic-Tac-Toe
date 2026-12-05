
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
MARGIN = 20

points = []
background = None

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
# OPEN CAMERA
# =====================================

print("Starting piece detection")

camera = cv2.VideoCapture(
    CAMERA_INDEX, cv2.CAP_DSHOW
)

try:

    if not camera.isOpened():

        print("Unable to open camera")

    else:

        time.sleep(2)

        cv2.namedWindow("Board Calibration")

        cv2.setMouseCallback(
            "Board Calibration",
            select_corner
        )

        print("Click the four board corners")
        print("B = Capture empty board")
        print("R = Reset calibration")
        print("P = Print board status")
        print("Q = Quit")

        board_status = ["?"] * 9

        while True:

            success, frame = camera.read()

            if not success:
                print("Unable to capture image")
                break

            display = frame.copy()

            for point in points:

                cv2.circle(
                    display, point, 5,
                    (0, 255, 255), -1
                )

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

                if background is not None:

                    # Compare current board
                    # with empty board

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

                for row in range(3):

                    for col in range(3):

                        square = row * 3 + col

                        x1 = col * CELL_SIZE
                        y1 = row * CELL_SIZE

                        x2 = x1 + CELL_SIZE
                        y2 = y1 + CELL_SIZE

                        color = (0, 255, 255)
                        label = "?"

                        if background is not None:

                            cell = mask[
                                y1 + MARGIN:y2 - MARGIN,
                                x1 + MARGIN:x2 - MARGIN
                            ]

                            changed_pixels = (
                                cv2.countNonZero(cell)
                            )

                            ratio = (
                                changed_pixels / cell.size
                            )

                            if ratio > OCCUPANCY_THRESHOLD:

                                color = (0, 0, 255)
                                label = "Occupied"
                                board_status[square] = "*"

                            else:

                                color = (0, 255, 0)
                                label = "Empty"
                                board_status[square] = " "

                            cv2.putText(
                                result,
                                str(round(ratio * 100)) + "%",
                                (x1 + 10, y2 - 15),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.5,
                                color,
                                1
                            )

                        cv2.rectangle(
                            result,
                            (x1, y1),
                            (x2 - 1, y2 - 1),
                            color,
                            2
                        )

                        cv2.putText(
                            result,
                            str(square) + " " + label,
                            (x1 + 8, y1 + 25),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            color,
                            2
                        )

                cv2.imshow(
                    "Piece Detection", result
                )

            cv2.imshow(
                "Board Calibration", display
            )

            key = cv2.waitKey(1) & 0xFF

            # Capture empty board

            if key == ord("b"):

                if len(points) == 4:

                    background = gray.copy()

                    print("Empty board captured")

                else:

                    print("Select four corners first")

            # Print current board status

            if key == ord("p"):

                print("Current board status:")
                print(board_status[0:3])
                print(board_status[3:6])
                print(board_status[6:9])

            # Reset calibration

            if key == ord("r"):

                points.clear()
                background = None
                board_status = ["?"] * 9

                print("Calibration reset")

            # Exit program

            if key == ord("q"):
                break

finally:

    camera.release()
    cv2.destroyAllWindows()

    print("Piece detection test completed")

























