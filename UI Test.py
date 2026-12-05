
from DobotEDU import *
import tkinter as tk

def start_game():

    nickname = nickname_entry.get().strip()

    if nickname:

        message.config(
            text="Welcome, " + nickname + "!",
            fg="#22c55e"
        )

    else:

        message.config(
            text="Please enter a nickname",
            fg="#ef4444"
        )

root = tk.Tk()

root.title("Dobot Tic-Tac-Toe")

root.geometry("500x400")

root.configure(bg="#101827")

title = tk.Label(
    root,
    text="DOBOT TIC-TAC-TOE",
    font=("Arial", 24, "bold"),
    bg="#101827",
    fg="white"
)

title.pack(pady=35)

subtitle = tk.Label(
    root,
    text="Human vs. Robot",
    font=("Arial", 16),
    bg="#101827",
    fg="#60a5fa"
)

subtitle.pack(pady=10)

nickname_label = tk.Label(
    root,
    text="Enter your nickname:",
    font=("Arial", 13),
    bg="#101827",
    fg="white"
)

nickname_label.pack(pady=10)

nickname_entry = tk.Entry(
    root,
    font=("Arial", 16),
    justify="center"
)

nickname_entry.pack(pady=10)

start_button = tk.Button(
    root,
    text="START GAME",
    font=("Arial", 14, "bold"),
    bg="#2563eb",
    fg="white",
    width=20,
    command=start_game
)

start_button.pack(pady=20)

message = tk.Label(
    root,
    text="",
    font=("Arial", 14),
    bg="#101827",
    fg="white"
)

message.pack(pady=10)

root.mainloop()

























