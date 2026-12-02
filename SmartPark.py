import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
import math
from datetime import datetime

# =========================================================
# SMARTPARK - PARKING MANAGEMENT SYSTEM
# Frontend: Tkinter | Storage: JSON file
# =========================================================

TOTAL_SLOTS=10
RATE_PER_HOUR = 30
DATA_FILE = "parking_data.json"
SLOTS = [f"P{i:02d}" for i in range(1, TOTAL_SLOTS + 1)]

# ------------------------- COLOURS -------------------------

BG = "#0B1120"
SIDEBAR = "#101A2B"
PANEL = "#151F30"
CARD = "#1D2A3D"
BORDER = "#2B3B52"
GREEN = "#27C78A"
RED = "#FF6174"
BLUE = "#5B9DFF"
WHITE = "#F2F5FA"
MUTED = "#93A4BA"
YELLOW = "#F4C76B"


# ---------------------- DATA MANAGEMENT --------------------

def load_data():
    """Load saved parking information from the JSON file."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as file:
                loaded = json.load(file)

            if isinstance(loaded, dict):
                if not isinstance(loaded.get("active"), dict):
                    loaded["active"] = {}
                if not isinstance(loaded.get("history"), list):
                    loaded["history"] = []
                return loaded

        except (json.JSONDecodeError, OSError):
            messagebox.showwarning(
                "Data Warning",
                "The saved data could not be read. A new parking record will be created."
            )

    return {"active": {}, "history": []}


data = load_data()


def save_data():
    """Save current information to the JSON file."""
    try:
        with open(DATA_FILE, "w") as file:
            json.dump(data, file, indent=4)
        return True
    except OSError as error:
        messagebox.showerror("Save Error", f"Could not save data:\n{error}")
        return False


# ---------------------- HELPER FUNCTIONS -------------------

def find_vehicle(number):
    number = number.upper().strip()

    for slot, details in data["active"].items():
        if details.get("vehicle_number", "").upper() == number:
            return slot, details

    return None, None


def available_slots():
    return [slot for slot in SLOTS if slot not in data["active"]]


def format_time(time_string):
    return datetime.fromisoformat(time_string).strftime("%d-%m-%Y %I:%M %p")


# ------------------------- MAIN APP ------------------------

class SmartParkApp:

    def __init__(self, root):
        self.root = root
        self.root.title("SmartPark | Parking Management System")
        self.root.geometry("1200x790")
        self.root.minsize(1000, 700)
        self.root.configure(bg=BG)

        self.setup_style()
        self.build_ui()
        self.refresh_dashboard()
        self.update_clock()

    # ------------------------- STYLES ----------------------

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=WHITE,
            fieldbackground=PANEL,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background=CARD,
            foreground=WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=9
        )
        style.map(
            "Treeview",
            background=[("selected", BLUE)],
            foreground=[("selected", WHITE)]
        )
        style.configure(
            "Vertical.TScrollbar",
            background=CARD,
            troughcolor=PANEL,
            bordercolor=PANEL,
            arrowcolor=WHITE
        )

    def make_button(self, parent, text, color, command,
                    text_color=WHITE, width=None):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=text_color,
            activebackground=color,
            activeforeground=text_color,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=15,
            pady=11,
            cursor="hand2",
            width=width
        )

    def make_label(self, parent, text, size=10, color=WHITE,
                   weight="normal", bg=None):
        return tk.Label(
            parent,
            text=text,
            bg=bg if bg else PANEL,
            fg=color,
            font=("Segoe UI", size, weight)
        )

    # -------------------------- FRONTEND -------------------

    def build_ui(self):
        # Main layout: navigation panel on the left, dashboard on the right.
        self.sidebar = tk.Frame(self.root, bg=SIDEBAR, width=215)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

        self.build_sidebar()
        self.build_dashboard()

    def build_sidebar(self):
        logo = tk.Frame(self.sidebar, bg=SIDEBAR)
        logo.pack(fill="x", padx=22, pady=(30, 35))

        tk.Label(
            logo, text="◈", bg=SIDEBAR, fg=GREEN,
            font=("Segoe UI", 27, "bold")
        ).pack(anchor="w")

        tk.Label(
            logo, text="SMARTPARK", bg=SIDEBAR, fg=WHITE,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            logo, text="PARKING MANAGEMENT", bg=SIDEBAR, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(2, 0))

        tk.Label(
            self.sidebar, text="MAIN MENU", bg=SIDEBAR, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=23, pady=(0, 12))

        self.sidebar_button("▦   Dashboard", self.refresh_dashboard, BLUE)
        self.sidebar_button("＋   Vehicle Entry", self.vehicle_entry)
        self.sidebar_button("↗   Vehicle Exit", self.vehicle_exit)
        self.sidebar_button("⌕   Search Vehicle", self.search_vehicle)
        self.sidebar_button("▤   Parking History", self.show_history)
        self.sidebar_button("₹   Revenue Report", self.show_revenue)

        bottom = tk.Frame(self.sidebar, bg=SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=20, pady=22)

        tk.Frame(bottom, bg=BORDER, height=1).pack(fill="x", pady=(0, 15))
        tk.Label(
            bottom, text="SMARTPARK SYSTEM", bg=SIDEBAR,
            fg=MUTED, font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")
        tk.Label(
            bottom, text="Parking made simpler.", bg=SIDEBAR,
            fg=MUTED, font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(4, 0))

    def sidebar_button(self, text, command, color=CARD):
        button = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            anchor="w",
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=CARD,
            activeforeground=GREEN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=22,
            pady=13,
            cursor="hand2"
        )
        button.pack(fill="x", padx=8, pady=2)

    def build_dashboard(self):
        # Top header
        header = tk.Frame(self.main, bg=BG)
        header.pack(fill="x", padx=28, pady=(25, 18))

        title_area = tk.Frame(header, bg=BG)
        title_area.pack(side="left")

        tk.Label(
            title_area, text="Dashboard", bg=BG, fg=WHITE,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w")

        tk.Label(
            title_area, text="Monitor your parking space at a glance.",
            bg=BG, fg=MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(4, 0))

        self.clock_label = tk.Label(
            header, text="", bg=BG, fg=MUTED,
            font=("Segoe UI", 10, "bold")
        )
        self.clock_label.pack(side="right", pady=10)

        # Statistics cards
        stats = tk.Frame(self.main, bg=BG)
        stats.pack(fill="x", padx=22, pady=(0, 18))

        self.total_label = self.create_stat(stats, "TOTAL SLOTS", "10", BLUE, "▦")
        self.occupied_label = self.create_stat(stats, "OCCUPIED", "0", RED, "●")
        self.available_label = self.create_stat(stats, "AVAILABLE", "10", GREEN, "✓")
        self.revenue_label = self.create_stat(stats, "TOTAL REVENUE", "₹0", YELLOW, "₹")

        # Parking slots section
        parking_panel = tk.Frame(
            self.main, bg=PANEL,
            highlightthickness=1, highlightbackground=BORDER
        )
        parking_panel.pack(fill="both", expand=True, padx=28, pady=(0, 15))

        section_top = tk.Frame(parking_panel, bg=PANEL)
        section_top.pack(fill="x", padx=22, pady=(18, 5))

        tk.Label(
            section_top, text="Parking Overview", bg=PANEL, fg=WHITE,
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")

        tk.Label(
            section_top, text="LIVE SLOT STATUS", bg=PANEL, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", pady=6)

        legend = tk.Frame(parking_panel, bg=PANEL)
        legend.pack(anchor="w", padx=22, pady=(4, 10))

        tk.Label(legend, text="● Available", bg=PANEL, fg=GREEN,
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 18))
        tk.Label(legend, text="● Occupied", bg=PANEL, fg=RED,
                 font=("Segoe UI", 9, "bold")).pack(side="left")

        self.slot_frame = tk.Frame(parking_panel, bg=PANEL)
        self.slot_frame.pack(fill="both", expand=True, padx=18, pady=(5, 18))

        self.slot_cards = {}

        for i, slot in enumerate(SLOTS):
            card = tk.Frame(
                self.slot_frame, bg=CARD,
                highlightthickness=2, highlightbackground=GREEN
            )
            card.grid(
                row=i // 5, column=i % 5,
                padx=8, pady=9, sticky="nsew"
            )

            icon = tk.Label(
                card, text="▣", bg=CARD, fg=BLUE,
                font=("Segoe UI", 17, "bold")
            )
            icon.pack(pady=(10, 0))

            name_label = tk.Label(
                card, text=slot, bg=CARD, fg=WHITE,
                font=("Segoe UI", 14, "bold")
            )
            name_label.pack(pady=(3, 0))

            status_label = tk.Label(
                card, text="AVAILABLE", bg=CARD, fg=GREEN,
                font=("Segoe UI", 8, "bold")
            )
            status_label.pack(pady=(4, 10))

            self.slot_cards[slot] = (card, name_label, status_label)

        for col in range(5):
            self.slot_frame.grid_columnconfigure(col, weight=1)
        for row in range(2):
            self.slot_frame.grid_rowconfigure(row, weight=1)

        # Bottom action bar
        action_bar = tk.Frame(self.main, bg=BG)
        action_bar.pack(fill="x", padx=28, pady=(0, 22))

        self.make_button(
            action_bar, "+  Vehicle Entry", GREEN,
            self.vehicle_entry
        ).pack(side="left", padx=(0, 8))

        self.make_button(
            action_bar, "Vehicle Exit", RED,
            self.vehicle_exit
        ).pack(side="left", padx=8)

        self.make_button(
            action_bar, "Refresh", CARD,
            self.refresh_dashboard
        ).pack(side="right")

    def create_stat(self, parent, title, value, color, symbol):
        box = tk.Frame(
            parent, bg=PANEL, height=105,
            highlightthickness=1, highlightbackground=BORDER
        )
        box.pack(side="left", fill="x", expand=True, padx=5)
        box.pack_propagate(False)

        top = tk.Frame(box, bg=PANEL)
        top.pack(fill="x", padx=14, pady=(13, 0))

        tk.Label(
            top, text=title, bg=PANEL, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="left")

        tk.Label(
            top, text=symbol, bg=PANEL, fg=color,
            font=("Segoe UI", 15, "bold")
        ).pack(side="right")

        value_label = tk.Label(
            box, text=value, bg=PANEL, fg=color,
            font=("Segoe UI", 23, "bold")
        )
        value_label.pack(anchor="w", padx=14, pady=(5, 0))
        return value_label

    # ---------------------- DASHBOARD LOGIC -----------------

    def refresh_dashboard(self):
        occupied = len(data["active"])
        free = TOTAL_SLOTS - occupied
        revenue = sum(record.get("fee", 0) for record in data["history"])

        self.total_label.config(text=str(TOTAL_SLOTS))
        self.occupied_label.config(text=str(occupied))
        self.available_label.config(text=str(free))
        self.revenue_label.config(text=f"₹{revenue}")

        for slot, card_info in self.slot_cards.items():
            card, name, status = card_info

            if slot in data["active"]:
                vehicle = data["active"][slot].get("vehicle_number", "Unknown")
                card.config(highlightbackground=RED)
                status.config(text="OCCUPIED", fg=RED)
                name.config(text=vehicle, fg=WHITE)
            else:
                card.config(highlightbackground=GREEN)
                status.config(text="AVAILABLE", fg=GREEN)
                name.config(text=slot, fg=WHITE)

    def update_clock(self):
        now = datetime.now().strftime("%A, %d %B %Y   |   %I:%M:%S %p")
        self.clock_label.config(text=now)
        self.root.after(1000, self.update_clock)

    # ------------------------ VEHICLE ENTRY -----------------

    def vehicle_entry(self):
        number = simpledialog.askstring(
            "Vehicle Entry",
            "Enter vehicle registration number:",
            parent=self.root
        )

        if number is None:
            return

        number = number.upper().strip()

        if not number:
            messagebox.showwarning("Invalid Input", "Vehicle number cannot be empty.")
            return

        if find_vehicle(number)[0]:
            messagebox.showwarning("Already Parked", f"{number} is already parked.")
            return

        free = available_slots()

        if not free:
            messagebox.showerror("Parking Full", "All parking slots are occupied!")
            return

        slot = free[0]
        data["active"][slot] = {
            "vehicle_number": number,
            "entry_time": datetime.now().isoformat(timespec="seconds")
        }

        if not save_data():
            del data["active"][slot]
            return

        self.refresh_dashboard()
        messagebox.showinfo(
            "Vehicle Parked",
            f"Vehicle Number: {number}\n"
            f"Assigned Slot: {slot}\n"
            f"Rate: ₹{RATE_PER_HOUR} per hour"
        )

    # ------------------------- VEHICLE EXIT -----------------

    def vehicle_exit(self):
        number = simpledialog.askstring(
            "Vehicle Exit",
            "Enter vehicle registration number:",
            parent=self.root
        )

        if number is None:
            return

        number = number.upper().strip()

        if not number:
            messagebox.showwarning("Invalid Input", "Vehicle number cannot be empty.")
            return

        slot, details = find_vehicle(number)

        if not slot:
            messagebox.showerror(
                "Vehicle Not Found",
                f"{number} is not currently parked."
            )
            return

        entry_time = datetime.fromisoformat(details["entry_time"])
        exit_time = datetime.now()

        duration = (exit_time - entry_time).total_seconds() / 3600
        charged_hours = max(1, math.ceil(duration))
        fee = charged_hours * RATE_PER_HOUR

        bill = (
            f"Vehicle: {number}\n"
            f"Slot: {slot}\n"
            f"Entry: {entry_time.strftime('%d-%m-%Y %I:%M %p')}\n"
            f"Exit: {exit_time.strftime('%d-%m-%Y %I:%M %p')}\n"
            f"Duration: {duration:.2f} hours\n"
            f"Charged Hours: {charged_hours}\n"
            f"Rate: ₹{RATE_PER_HOUR}/hour\n\n"
            f"TOTAL FEE: ₹{fee}\n\n"
            "Confirm vehicle exit?"
        )

        if not messagebox.askyesno("Parking Bill", bill):
            return

        record = {
            "vehicle_number": number,
            "slot": slot,
            "entry_time": details["entry_time"],
            "exit_time": exit_time.isoformat(timespec="seconds"),
            "duration_hours": round(duration, 2),
            "charged_hours": charged_hours,
            "fee": fee
        }

        data["history"].append(record)
        del data["active"][slot]

        if not save_data():
            data["history"].pop()
            data["active"][slot] = details
            return

        self.refresh_dashboard()
        messagebox.showinfo(
            "Exit Completed",
            f"{number} has exited successfully.\n"
            f"Slot {slot} is now available.\n"
            f"Amount collected: ₹{fee}"
        )

    # ------------------------ VEHICLE SEARCH ----------------

    def search_vehicle(self):
        number = simpledialog.askstring(
            "Search Vehicle",
            "Enter vehicle registration number:",
            parent=self.root
        )

        if number is None:
            return

        number = number.upper().strip()

        if not number:
            messagebox.showwarning("Invalid Input", "Enter a vehicle number.")
            return

        slot, details = find_vehicle(number)

        if slot:
            entry = datetime.fromisoformat(details["entry_time"])
            messagebox.showinfo(
                "Vehicle Currently Parked",
                f"Vehicle: {number}\n"
                f"Slot: {slot}\n"
                f"Entry Time: {entry.strftime('%d-%m-%Y %I:%M %p')}"
            )
            return

        previous = [
            record for record in data["history"]
            if record.get("vehicle_number", "").upper() == number
        ]

        if previous:
            last = previous[-1]
            messagebox.showinfo(
                "Previous Record Found",
                f"Vehicle: {number}\n"
                "Status: Not currently parked\n"
                f"Previous sessions: {len(previous)}\n"
                f"Last slot: {last.get('slot', '-')}\n"
                f"Last fee: ₹{last.get('fee', 0)}\n"
                f"Last exit: {format_time(last['exit_time'])}"
            )
        else:
            messagebox.showwarning("Not Found", f"No records found for {number}.")

    # ------------------------ PARKING HISTORY ---------------

    def show_history(self):
        window = tk.Toplevel(self.root)
        window.title("SmartPark - Parking History")
        window.geometry("950x520")
        window.minsize(800, 420)
        window.configure(bg=BG)

        tk.Label(
            window, text="Parking History", bg=BG, fg=WHITE,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w", padx=24, pady=(22, 4))

        tk.Label(
            window, text="A record of completed parking sessions.",
            bg=BG, fg=MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", padx=25, pady=(0, 15))

        table_frame = tk.Frame(window, bg=BG)
        table_frame.pack(fill="both", expand=True, padx=22, pady=(0, 22))

        columns = ("vehicle", "slot", "entry", "exit", "duration", "fee")
        table = ttk.Treeview(
            table_frame, columns=columns, show="headings"
        )

        headings = {
            "vehicle": "Vehicle Number",
            "slot": "Slot",
            "entry": "Entry Time",
            "exit": "Exit Time",
            "duration": "Duration (hrs)",
            "fee": "Fee (₹)"
        }

        widths = {
            "vehicle": 140, "slot": 70, "entry": 190,
            "exit": 190, "duration": 120, "fee": 100
        }

        for column in columns:
            table.heading(column, text=headings[column])
            table.column(column, width=widths[column], anchor="center")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=table.yview
        )
        table.configure(yscrollcommand=scrollbar.set)
        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for record in reversed(data["history"]):
            table.insert(
                "", "end",
                values=(
                    record.get("vehicle_number", ""),
                    record.get("slot", ""),
                    format_time(record["entry_time"]),
                    format_time(record["exit_time"]),
                    record.get("duration_hours", 0),
                    record.get("fee", 0)
                )
            )

        if not data["history"]:
            tk.Label(
                table_frame,
                text="No completed parking records yet.",
                bg=BG, fg=MUTED, font=("Segoe UI", 11)
            ).place(relx=0.5, rely=0.5, anchor="center")

    # ------------------------- REVENUE REPORT ---------------

    def show_revenue(self):
        total = sum(record.get("fee", 0) for record in data["history"])
        sessions = len(data["history"])
        occupied = len(data["active"])

        window = tk.Toplevel(self.root)
        window.title("SmartPark - Revenue Report")
        window.geometry("430x340")
        window.resizable(False, False)
        window.configure(bg=BG)

        tk.Label(
            window, text="Revenue Report", bg=BG, fg=WHITE,
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        tk.Label(
            window, text="Summary of parking collections.",
            bg=BG, fg=MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", padx=26, pady=(0, 18))

        details = tk.Frame(
            window, bg=PANEL,
            highlightthickness=1, highlightbackground=BORDER
        )
        details.pack(fill="both", expand=True, padx=22, pady=(0, 22))

        rows = [
            ("Completed Sessions", str(sessions)),
            ("Currently Parked", str(occupied)),
            ("Rate Per Hour", f"₹{RATE_PER_HOUR}")
        ]

        for label, value in rows:
            row = tk.Frame(details, bg=PANEL)
            row.pack(fill="x", padx=18, pady=10)
            tk.Label(
                row, text=label, bg=PANEL, fg=MUTED,
                font=("Segoe UI", 10)
            ).pack(side="left")
            tk.Label(
                row, text=value, bg=PANEL, fg=WHITE,
                font=("Segoe UI", 10, "bold")
            ).pack(side="right")

        tk.Frame(details, bg=BORDER, height=1).pack(fill="x", padx=18, pady=5)

        tk.Label(
            details, text="TOTAL REVENUE", bg=PANEL, fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=18, pady=(8, 0))

        tk.Label(
            details, text=f"₹{total}", bg=PANEL, fg=YELLOW,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=18, pady=(0, 12))


# -------------------------- RUN APP -------------------------

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartParkApp(root)
    root.mainloop()
