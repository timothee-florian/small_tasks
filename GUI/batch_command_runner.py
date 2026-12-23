"""A small desktop launcher for three predefined command batches.

Edit COMMAND_BATCHES below to replace the placeholder commands with your own.
Each command is a list of arguments, which avoids shell quoting issues. For
example: ["python", "my_script.py", "--mode", "daily"].
"""

from __future__ import annotations

import argparse
import queue
import subprocess
import sys
import threading
import tkinter as tk
from dataclasses import dataclass
from tkinter import scrolledtext
from typing import Sequence


# Replace these example commands with the commands you want to run.
# Commands in one batch execute in order; the next command only starts after
# the previous one finishes successfully. The "cd" example uses bash because
# cd is a shell built-in; change /tmp to the folder you want to inspect.
COMMAND_BATCHES: dict[str, list[list[str]]] = {
    "Echo example": [
        ["echo", "Hello from the batch command runner"],
        ["echo", "Replace this text with your own command"],
    ],
    "List files example": [
        ["ls", "-la"],
    ],
    "Change folder example": [
        ["bash", "-lc", "cd /tmp && pwd && ls -la"],
    ],
}


@dataclass
class OutputMessage:
    text: str
    finished: bool = False


class BatchCommandRunner(tk.Tk):
    """Tkinter window that runs one command batch at a time."""

    def __init__(self, batches: dict[str, list[list[str]]]) -> None:
        super().__init__()
        self.title("Batch Command Runner")
        self.geometry("760x480")
        self.minsize(600, 360)

        self.batches = batches
        self.messages: queue.Queue[OutputMessage] = queue.Queue()
        self.buttons: list[tk.Button] = []
        self.is_running = False

        tk.Label(
            self,
            text="Choose a command batch to run",
            font=("Arial", 15, "bold"),
        ).pack(pady=(16, 8))

        button_frame = tk.Frame(self)
        button_frame.pack(pady=(0, 12))
        for name, commands in self.batches.items():
            button = tk.Button(
                button_frame,
                text=name,
                command=lambda n=name, c=commands: self.start_batch(n, c),
                padx=14,
                pady=8,
            )
            button.pack(side=tk.LEFT, padx=5)
            self.buttons.append(button)

        self.status = tk.StringVar(value="Ready")
        tk.Label(self, textvariable=self.status, anchor="w").pack(
            fill=tk.X, padx=14
        )

        self.output = scrolledtext.ScrolledText(
            self, height=18, wrap=tk.WORD, state=tk.DISABLED
        )
        self.output.pack(fill=tk.BOTH, expand=True, padx=14, pady=(4, 14))
        self.after(100, self.display_messages)

    def start_batch(self, name: str, commands: Sequence[Sequence[str]]) -> None:
        if self.is_running:
            return

        self.is_running = True
        self.status.set(f"Running {name}...")
        self.set_buttons_state(tk.DISABLED)
        self.write_output(f"\n--- {name} started ---\n")
        threading.Thread(
            target=self.run_batch, args=(name, commands), daemon=True
        ).start()

    def run_batch(self, name: str, commands: Sequence[Sequence[str]]) -> None:
        """Run commands outside the Tkinter event loop and queue their output."""
        for number, command in enumerate(commands, start=1):
            self.messages.put(OutputMessage(f"\n$ {' '.join(command)}\n"))
            try:
                process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                )
                assert process.stdout is not None
                for line in process.stdout:
                    self.messages.put(OutputMessage(line))
                return_code = process.wait()
            except OSError as error:
                self.messages.put(OutputMessage(f"Could not start command: {error}\n"))
                self.messages.put(OutputMessage("", finished=True))
                return

            if return_code != 0:
                self.messages.put(
                    OutputMessage(
                        f"Command {number} failed (exit code {return_code}). "
                        "Remaining commands were not run.\n"
                    )
                )
                self.messages.put(OutputMessage("", finished=True))
                return

        self.messages.put(OutputMessage(f"--- {name} finished successfully ---\n", True))

    def display_messages(self) -> None:
        """Safely add worker-thread messages to the text widget."""
        try:
            while True:
                message = self.messages.get_nowait()
                if message.text:
                    self.write_output(message.text)
                if message.finished:
                    self.is_running = False
                    self.status.set("Ready")
                    self.set_buttons_state(tk.NORMAL)
        except queue.Empty:
            pass
        self.after(100, self.display_messages)

    def set_buttons_state(self, state: str) -> None:
        for button in self.buttons:
            button.configure(state=state)

    def write_output(self, text: str) -> None:
        self.output.configure(state=tk.NORMAL)
        self.output.insert(tk.END, text)
        self.output.see(tk.END)
        self.output.configure(state=tk.DISABLED)


def run_all_batches(batches: dict[str, list[list[str]]]) -> int:
    """Run every configured batch in the terminal, returning a shell exit code."""
    for name, commands in batches.items():
        print(f"\n--- {name} started ---")
        for number, command in enumerate(commands, start=1):
            print(f"$ {' '.join(command)}")
            try:
                completed = subprocess.run(command, check=False)
            except OSError as error:
                print(f"Could not start command: {error}", file=sys.stderr)
                return 1

            if completed.returncode != 0:
                print(
                    f"Command {number} failed (exit code {completed.returncode}).",
                    file=sys.stderr,
                )
                return completed.returncode
        print(f"--- {name} finished successfully ---")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run predefined command batches.")
    run_group = parser.add_mutually_exclusive_group()
    run_group.add_argument(
        "--run-all",
        action="store_true",
        help="run every batch in the terminal instead of opening the UI",
    )
    run_group.add_argument(
        "--run",
        action="append",
        choices=COMMAND_BATCHES,
        metavar="BATCH_NAME",
        help="run one named batch in the terminal (may be used more than once)",
    )
    arguments = parser.parse_args()

    if arguments.run_all:
        raise SystemExit(run_all_batches(COMMAND_BATCHES))
    if arguments.run:
        selected_batches = {name: COMMAND_BATCHES[name] for name in arguments.run}
        raise SystemExit(run_all_batches(selected_batches))
    BatchCommandRunner(COMMAND_BATCHES).mainloop()
