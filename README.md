
# Automated Tic-Tac-Toe Game – Dobot Magician Lite

![Python](https://img.shields.io/badge/Python-Programming-3776AB?logo=python&logoColor=white)
![Robotics](https://img.shields.io/badge/Robotics-Automation-blue)
![Computer Vision](https://img.shields.io/badge/Computer%20Vision-Object%20Detection-green)
![Status](https://img.shields.io/badge/Status-Completed-success)

## Project Overview

This project was developed as the final project for RAS101 – Robotics and Autonomous Systems at Arizona State University.

The objective was to design and implement an automated Tic-Tac-Toe game using the Dobot Magician Lite, integrating Python programming, computer vision, coordinate calibration, and robotic motion control.

The system allows a human player to compete against a robotic arm that automatically selects and places O pieces on a physical playing board using a suction cup.


## Project Gallery

The following images showcase the different development and testing stages of our automated robotic system.

| Detection Testing | X and O Recognition |
| :---: | :---: |
| ![Detection](Detection.png) | ![Object Detection](Object%20Detection.png) |
| Initial computer vision testing | Recognition and classification of game pieces |

| Coordinate Calibration | User Interface |
| :---: | :---: |
| ![Calibration](Calibration.png) | ![User Interface](UI%20Preview.png) |
| Physical board coordinate calibration | Interactive gameplay interface |

---

## Key Features

- Computer vision and object detection
- Recognition of X and O game pieces
- Calibration of a physical 3 × 3 playing board
- Automated game decision-making
- Robotic pick-and-place operations
- Interactive user interface
- User confirmation for safe robot operation
- Automatic board reset after gameplay

## Hardware and Software

| Component | Technology |
|---|---|
| Robotic Arm | Dobot Magician Lite |
| End Effector | Suction Cup |
| Programming Language | Python |
| Development Environment | Dobot IDE |
| Detection System | Computer Vision |
| Playing Board | Physical 3 × 3 Grid |

## Development Process

### 1. Detection Testing
Initial testing of the computer vision system to identify objects within the playing area.

### 2. X and O Recognition
Testing the detection system to distinguish between the two types of game pieces.

### 3. Coordinate Calibration
Determining the physical coordinates of the nine playing squares and the pickup locations of the O pieces.

### 4. Robotic Motion Control
Programming the Dobot to perform accurate pick-and-place movements while maintaining safe clearance above the playing board.

### 5. Game Integration
Combining game logic, computer vision, robotic motion control, and the user interface into a complete interactive system.

### 6. Board Reset
Implementing an automated process that returns the O pieces to their original pickup locations after the game ends.

## Repository Contents

| File | Description |
|---|---|
| [Final Project - RAS101.py](Final%20Project%20-%20RAS101.py) | Complete Tic-Tac-Toe program |
| [Calibration Test.py](Calibration%20Test.py) | Coordinate calibration testing |
| [Detection Test.py](Detection%20Test.py) | Initial detection testing |
| [Object Detection Test.py](Object%20Detection%20Test.py) | Game piece detection testing |
| [UI Test.py](UI%20Test.py) | User interface testing |
| [Project Report](RAS101_Dobot_Project_Report.docx) | Final project documentation |

## Challenges and Lessons Learned

- Improving the reliability of suction cup operations.
- Establishing accurate robotic coordinates.
- Preventing collisions with the playing board.
- Integrating computer vision with robotic motion.
- Developing safe and reliable automated sequences.
- Strengthening teamwork, troubleshooting, and programming skills.

## Safety Considerations

The robot uses a user confirmation procedure before continuing certain movements. Coordinates and movement heights were tested to reduce the risk of collisions.

The program contains coordinates specific to our experimental setup. Recalibration is required before operating the robot in a different environment.

## Project Demonstration

The project demonstration video will be available on LinkedIn.

## Project Contributors

- Ricardo Zamarripa Pelagio
- Manuel Valle Jarquin

## Academic Information

- **University:** Arizona State University
- **Course:** RAS101 – Robotics and Autonomous Systems
- **Project:** Automated Tic-Tac-Toe Game

---

This project demonstrates the practical integration of robotics, computer vision, programming, and autonomous systems through an interactive engineering application.

