
from DobotEDU import *
import time

# =====================================
# ROBOT SETTINGS
# =====================================

R = 0

TRAVEL_Z = 52.34
BOARD_Z = -47.81
TEST_Z = BOARD_Z + 10

MOVEMENT_DELAY = 2
INSPECTION_TIME = 2
STARTUP_DELAY = 3

# =====================================
# UPDATED PAPER BOARD COORDINATES
# =====================================

BOARD_POSITIONS = [
    (328.75, 38.20),   # Square 00
    (328.75, 2.42),    # Square 01
    (328.75, -33.36),  # Square 02

    (295.05, 38.20),   # Square 03
    (295.05, 2.42),    # Square 04
    (295.05, -33.36),  # Square 05

    (261.35, 38.20),   # Square 06
    (261.35, 2.42),    # Square 07
    (261.35, -33.36)   # Square 08
]

# =====================================
# MOVEMENT FUNCTION
# =====================================

def move_to(x, y, z):

    m_lite.set_ptpcmd(1, x, y, z, R)

    time.sleep(MOVEMENT_DELAY)

# =====================================
# FAST COORDINATE VERIFICATION TEST
# =====================================

print("Starting fast coordinate test")
print("Make sure the board is empty")
print("Keep hands away from the robot")

time.sleep(STARTUP_DELAY)

for square in range(9):

    x, y = BOARD_POSITIONS[square]

    print("-------------------------")
    print("Testing square:", square)
    print("X:", x)
    print("Y:", y)
    print("Z:", TEST_Z)

    # Move above the square

    move_to(x, y, TRAVEL_Z)

    # Lower for inspection

    move_to(x, y, TEST_Z)

    # Inspect alignment

    time.sleep(INSPECTION_TIME)

    # Raise before moving horizontally

    move_to(x, y, TRAVEL_Z)

    print("Square", square, "completed")

print("-------------------------")
print("All nine squares tested")
print("Coordinate test completed")



























