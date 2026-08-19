import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
import os

from database import get_employees
from modules.employee import EmployeeModule


class HRMSApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Tomer Softwares - HRMS")
        self.root.geometry("1400x850")
        self.root.minsize(1100, 700)

        self.root.configure(bg="#f5f7fb")

        self.create_sidebar()
        self.create_header()
        self.create_dashboard()

    # =========================================================
    # SIDEBAR
    # =========================================================

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg="#08213d",
            width=240
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        menu_button = tk.Button(
            self.sidebar,
            text="☰",
            font=("Arial", 25),
            fg="white",
            bg="#08213d",
            activebackground="#08213d",
            activeforeground="white",
            border=0,
            command=self.toggle_sidebar
        )

        menu_button.pack(
            anchor="w",
            padx=25,
            pady=(25, 20)
        )

        self.menu_buttons = []

        self.menu_items = [
            ("⌂", "Dashboard"),
            ("♟", "Employees"),
            ("✓", "Attendance"),
            ("▣", "Leave"),
            ("$", "Payroll"),
            ("↗", "Performance"),
            ("◆", "Training"),
            ("★", "Certificates")
        ]

        for icon, name in self.menu_items:

            button = tk.Button(
                self.sidebar,
                text=f"  {icon}    {name}",
                font=("Arial", 12),
                anchor="w",
                fg="white",
                bg="#08213d",
                activebackground="#1769d1",
                activeforeground="white",
                border=0,
                padx=15,
                pady=14,
                cursor="hand2",
                command=lambda n=name: self.menu_clicked(n)
            )

            button.pack(
                fill="x",
                padx=12,
                pady=2
            )

            self.menu_buttons.append(button)

        self.menu_buttons[0].configure(
            bg="#1769d1"
        )

    # =========================================================
    # HEADER
    # =========================================================

    def create_header(self):

        self.header = tk.Frame(
            self.root,
            bg="white",
            height=175
        )

        self.header.pack(
            side="top",
            fill="x"
        )

        self.header.pack_propagate(False)

        company_label = tk.Label(
            self.header,
            text="TOMER SOFTWARES",
            font=("Arial", 42, "bold"),
            fg="#071b35",
            bg="white"
        )

        company_label.pack(
            side="left",
            padx=(40, 0),
            pady=(25, 0)
        )

        subtitle = tk.Label(
            self.header,
            text="Enterprise Human Resource Management System",
            font=("Arial", 15),
            fg="#596574",
            bg="white"
        )

        subtitle.place(
            x=43,
            y=120
        )

        self.load_profile_photo()

    # =========================================================
    # PROFILE PHOTO
    # =========================================================

    def load_profile_photo(self):

        try:

            photo_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "profile.jpg"
            )

            image = Image.open(photo_path)

            image = image.resize(
                (130, 130),
                Image.Resampling.LANCZOS
            )

            mask = Image.new(
                "L",
                (130, 130),
                0
            )

            draw = ImageDraw.Draw(mask)

            draw.ellipse(
                (0, 0, 130, 130),
                fill=255
            )

            circular_image = Image.new(
                "RGBA",
                (130, 130),
                (255, 255, 255, 0)
            )

            circular_image.paste(
                image,
                (0, 0),
                mask
            )

            self.profile_photo = ImageTk.PhotoImage(
                circular_image
            )

            photo_label = tk.Label(
                self.header,
                image=self.profile_photo,
                bg="white"
            )

            photo_label.pack(
                side="right",
                padx=35
            )

        except FileNotFoundError:

            photo_label = tk.Label(
                self.header,
                text="PHOTO",
                font=("Arial", 14, "bold"),
                fg="#777777",
                bg="#eeeeee",
                width=10,
                height=5
            )

            photo_label.pack(
                side="right",
                padx=35
            )

        except Exception as e:

            print("Profile photo error:", e)

    # =========================================================
    # DASHBOARD
    # =========================================================

    def create_dashboard(self):

        self.content = tk.Frame(
            self.root,
            bg="#f5f7fb"
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        dashboard_title = tk.Label(
            self.content,
            text="Dashboard",
            font=("Arial", 26, "bold"),
            fg="#111111",
            bg="#f5f7fb"
        )

        dashboard_title.pack(
            anchor="w",
            padx=30,
            pady=(25, 15)
        )

        self.create_statistics()

        bottom = tk.Frame(
            self.content,
            bg="#f5f7fb"
        )

        bottom.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

        self.create_employee_table(bottom)
        self.create_system_overview(bottom)

    # =========================================================
    # STATISTICS
    # =========================================================

    def create_statistics(self):

        try:

            employees = get_employees()

            total_employees = len(employees)

            active_employees = sum(
                1
                for employee in employees
                if employee["status"] == "active"
            )

        except Exception as e:

            print("Database error:", e)

            total_employees = 0
            active_employees = 0

        cards_frame = tk.Frame(
            self.content,
            bg="#f5f7fb"
        )

        cards_frame.pack(
            fill="x",
            padx=30
        )

        cards = [

            (
                "👥",
                "Total Employees",
                str(total_employees),
                "All Registered Employees",
                "#1769d1"
            ),

            (
                "●",
                "Active Employees",
                str(active_employees),
                "Currently Active",
                "#148342"
            ),

            (
                "▣",
                "Pending Leaves",
                "Coming Soon",
                "Requires Approval",
                "#f27a00"
            ),

            (
                "$",
                "This Month Payroll",
                "Coming Soon",
                "Total Net Salary",
                "#6335b8"
            )
        ]

        for column, card in enumerate(cards):

            cards_frame.grid_columnconfigure(
                column,
                weight=1
            )

            self.create_stat_card(
                cards_frame,
                card,
                column
            )

    # =========================================================
    # STAT CARD
    # =========================================================

    def create_stat_card(
        self,
        parent,
        data,
        column
    ):

        icon, title, value, description, text_color = data

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#dddddd",
            highlightthickness=1
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            sticky="nsew"
        )

        icon_box = tk.Label(
            card,
            text=icon,
            font=("Arial", 24, "bold"),
            fg=text_color,
            bg="#eef4ff",
            width=4,
            height=2
        )

        icon_box.pack(
            side="left",
            padx=18,
            pady=20
        )

        right = tk.Frame(
            card,
            bg="white"
        )

        right.pack(
            side="left",
            fill="both",
            expand=True,
            pady=20
        )

        tk.Label(
            right,
            text=title,
            font=("Arial", 12, "bold"),
            fg=text_color,
            bg="white"
        ).pack(
            anchor="w"
        )

        tk.Label(
            right,
            text=value,
            font=("Arial", 24, "bold"),
            fg=text_color,
            bg="white"
        ).pack(
            anchor="w",
            pady=(5, 2)
        )

        tk.Label(
            right,
            text=description,
            font=("Arial", 9),
            fg="#555555",
            bg="white"
        ).pack(
            anchor="w"
        )

    # =========================================================
    # RECENT EMPLOYEES
    # =========================================================

    def create_employee_table(self, parent):

        table_frame = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#dddddd",
            highlightthickness=1
        )

        table_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        tk.Label(
            table_frame,
            text="Recent Employees",
            font=("Arial", 17, "bold"),
            bg="white",
            fg="#111111"
        ).pack(
            anchor="w",
            padx=20,
            pady=18
        )

        header = tk.Frame(
            table_frame,
            bg="#eef4fb"
        )

        header.pack(
            fill="x",
            padx=15
        )

        headings = [
            "ID",
            "Employee Code",
            "Name",
            "Department",
            "Status"
        ]

        widths = [
            6,
            18,
            20,
            15,
            12
        ]

        for heading, width in zip(headings, widths):

            tk.Label(
                header,
                text=heading,
                font=("Arial", 10, "bold"),
                bg="#eef4fb",
                anchor="w",
                width=width
            ).pack(
                side="left",
                padx=2,
                pady=10
            )

        try:

            employees = get_employees()

            employees = employees[:5]

            for employee in employees:

                row = tk.Frame(
                    table_frame,
                    bg="white"
                )

                row.pack(
                    fill="x",
                    padx=15
                )

                values = [
                    employee["employee_id"],
                    employee["employee_code"],
                    employee["first_name"] + " " + employee["last_name"],
                    employee.get("department_id", "-"),
                    employee["status"]
                ]

                for index, value in enumerate(values):

                    tk.Label(
                        row,
                        text=str(value),
                        font=("Arial", 10),
                        bg="white",
                        anchor="w",
                        width=widths[index]
                    ).pack(
                        side="left",
                        padx=2,
                        pady=8
                    )

        except Exception as e:

            tk.Label(
                table_frame,
                text=f"Unable to load employees: {e}",
                fg="red",
                bg="white"
            ).pack(
                pady=20
            )

        tk.Button(
            table_frame,
            text="View All Employees →",
            font=("Arial", 10, "bold"),
            fg="#1769d1",
            bg="white",
            border=0,
            cursor="hand2",
            command=lambda: self.menu_clicked("Employees")
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )

    # =========================================================
    # SYSTEM OVERVIEW
    # =========================================================

    def create_system_overview(self, parent):

        overview = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#dddddd",
            highlightthickness=1
        )

        overview.pack(
            side="right",
            fill="both",
            expand=True,
            padx=(10, 0)
        )

        tk.Label(
            overview,
            text="System Overview",
            font=("Arial", 17, "bold"),
            bg="white"
        ).pack(
            anchor="w",
            padx=20,
            pady=18
        )

        information = [
            ("▣", "Today's Date", "System Date"),
            ("👥", "Total Departments", "Coming Soon"),
            ("✓", "Today's Attendance", "Coming Soon"),
            ("$", "Pending Payroll", "Coming Soon"),
            ("★", "Certificates Issued", "Coming Soon")
        ]

        for icon, label, value in information:

            row = tk.Frame(
                overview,
                bg="white"
            )

            row.pack(
                fill="x",
                padx=20,
                pady=8
            )

            tk.Label(
                row,
                text=icon,
                font=("Arial", 15),
                bg="#eef4ff",
                fg="#1769d1",
                width=4,
                height=1
            ).pack(
                side="left",
                padx=(0, 12)
            )

            tk.Label(
                row,
                text=label,
                font=("Arial", 11),
                bg="white"
            ).pack(
                side="left"
            )

            tk.Label(
                row,
                text=value,
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#333333"
            ).pack(
                side="right"
            )

    # =========================================================
    # CLEAR CONTENT
    # =========================================================

    def clear_content(self):

        if hasattr(self, "content"):

            if self.content.winfo_exists():

                self.content.destroy()

    # =========================================================
    # SHOW DASHBOARD
    # =========================================================

    def show_dashboard(self):

        self.clear_content()

        self.create_dashboard()

    # =========================================================
    # SHOW EMPLOYEE MODULE
    # =========================================================

    def show_employee_module(self):

        self.clear_content()

        self.content = tk.Frame(
            self.root,
            bg="#f5f7fb"
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        EmployeeModule(self.content)

    # =========================================================
    # SIDEBAR TOGGLE
    # =========================================================

    def toggle_sidebar(self):

        if self.sidebar.winfo_width() > 100:

            self.sidebar.config(
                width=70
            )

            for button, (icon, name) in zip(
                self.menu_buttons,
                self.menu_items
            ):

                button.config(
                    text=icon,
                    anchor="center"
                )

        else:

            self.sidebar.config(
                width=240
            )

            for button, (icon, name) in zip(
                self.menu_buttons,
                self.menu_items
            ):

                button.config(
                    text=f"  {icon}    {name}",
                    anchor="w"
                )

    # =========================================================
    # MENU CLICK
    # =========================================================

    def menu_clicked(self, name):

        menu_names = [
            "Dashboard",
            "Employees",
            "Attendance",
            "Leave",
            "Payroll",
            "Performance",
            "Training",
            "Certificates"
        ]

        if name in menu_names:

            index = menu_names.index(name)

            for button in self.menu_buttons:

                button.configure(
                    bg="#08213d"
                )

            self.menu_buttons[index].configure(
                bg="#1769d1"
            )

        if name == "Dashboard":

            self.show_dashboard()

            return

        if name == "Employees":

            self.show_employee_module()

            return

        messagebox.showinfo(
            name,
            f"{name} module will be developed next."
        )


# =============================================================
# START APPLICATION
# =============================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = HRMSApp(root)

    root.mainloop()