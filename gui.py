#Purpose: GUI for ClinicCare application using customtkinter and tkinter.
# These imports provide the necessary modules for creating the graphical user interface, handling events, and managing data related to patients, staff, and appointments.
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import json
from models import Patient, Doctor, Nurse, MedicalRecord, Appointment
from storage import DATA_FILE, load_data, save_data


# Colors that support visibility, consistency, and feedback in the GUI.
NAVY = "#111C35"
NAVY_LIGHT = "#1D3157"
BLUE = "#2563EB"
BLUE_HOVER = "#1D4ED8"
BG = "#F4F7FC"
WHITE = "#FFFFFF"
TEXT = "#17243D"
MUTED = "#61718A"
BORDER = "#DFE6F0"
GREEN = "#16804A"
RED = "#BE3030"
PALE_BLUE = "#EDF4FF"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ClinicGUI class is the main application window for ClinicCare, providing a user interface for managing patients, staff, records, and appointments.

class ClinicGUI(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("ClinicCare | Clinic Management")
        self.geometry("1260x820")
        self.minsize(980, 640)
        self.configure(fg_color=BG)

        # Active clinic records, restored from JSON when the app starts.
        self.patients = {}
        self.doctors = {}
        self.nurses = {}
        self.appointments = {}

        self.storage_error = None
        self.saved_data = {}
        try:
            self.saved_data = load_data()
            if not isinstance(self.saved_data, dict):
                raise ValueError("The clinic JSON file must contain an object.")

            # The existing storage module returns empty data on invalid JSON.
            # Detect that condition before a later save could replace the file.
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                json.load(file)

            self.restore_saved_data()
        except (OSError, ValueError, TypeError, KeyError) as error:
            self.storage_error = str(error)
            self.patients = {}
            self.doctors = {}
            self.nurses = {}
            self.appointments = {}
            messagebox.showerror(
                "Unable to Load Saved Information",
                "The saved information could not be loaded. "
                "Saving is disabled to protect the existing file.\n\n"
                f"Details: {error}",
                parent=self
            )

        self.selected_patient_id = None
        self.record_patient_id = None
        self.active_page = "Dashboard"
        self.page_buttons = {}
        self.first_invalid_field = None

        self.setup_table_style()
        self.create_layout()
        self.show_page("Dashboard")

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.bind_all("<Control-s>", lambda _event: self.save_progress())
        self.bind_all("<Command-s>", lambda _event: self.save_progress())

   # This method sets up the visual style for Treeview tables to ensure consistency with the application's design.
    def setup_table_style(self):
        # Keep native Treeview tables visually consistent with the CTk cards.
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Clinic.Treeview", font=("Arial", 10), rowheight=36,
            background=WHITE, fieldbackground=WHITE,
            foreground=TEXT, borderwidth=0
        )
        style.configure(
            "Clinic.Treeview.Heading", font=("Arial", 10, "bold"),
            background=PALE_BLUE, foreground=TEXT,
            padding=(10, 12), relief="flat"
        )
        style.map(
            "Clinic.Treeview",
            background=[("selected", "#DCEAFF")],
            foreground=[("selected", "#13223A")]
        )
    # This method creates the main layout of the application, including the sidebar, header, main content area, and status bar.
    def create_layout(self):

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Dark sidebar
        sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=NAVY
        )
        sidebar.grid(
            row=0, column=0, sticky="nsew"
        )
        sidebar.grid_propagate(False)

        # Application logo
        ctk.CTkLabel(
            sidebar,
            text="✚  ClinicCare",
            text_color=WHITE,
            font=("Arial", 24, "bold")
        ).pack(
            anchor="w",
            padx=24,
            pady=(32, 2)
        )

        ctk.CTkLabel(
            sidebar,
            text="CLINIC MANAGEMENT",
            text_color="#AAB8CD",
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 30)
        )

        # Sidebar navigation
        pages = [
            ("Dashboard", "Overview"),
            ("Patients", "Patients"),
            ("Staff", "Doctors & Nurses"),
            ("Records", "Medical Records"),
            ("Appointments", "Appointments")
        ]
        # Create buttons for each page in the sidebar, allowing users to navigate between different sections of the application.
        for page, label in pages:

            button = ctk.CTkButton(
                sidebar,
                text=label,
                height=43,
                corner_radius=10,
                anchor="w",
                font=("Arial", 12, "bold"),
                fg_color="transparent",
                hover_color=NAVY_LIGHT,
                text_color="#DDE6F5",
                command=lambda p=page: self.show_page(p)
            )

            button.pack(
                fill="x",
                padx=13,
                pady=4
            )

            self.page_buttons[page] = button

        ctk.CTkButton(
            sidebar,
            text="Save Progress",
            command=self.save_progress,
            height=43,
            corner_radius=10,
            fg_color=GREEN,
            hover_color="#116B3D",
            text_color=WHITE,
            font=("Arial", 12, "bold")
        ).pack(fill="x", padx=13, pady=(20, 4))

        # Bind Ctrl+1–5 to switch between pages for keyboard accessibility.
        for index, (page, _) in enumerate(pages, start=1):
            self.bind_all(
                f"<Control-Key-{index}>",
                lambda _event, p=page: self.show_page(p)
            )

        ctk.CTkLabel(
            sidebar,
            text="MIS 6382\nMedical Clinic Group Project\nCtrl+1–5: switch sections",
            text_color="#AAB8CD",
            font=("Arial", 10)
        ).pack(
            side="bottom",
            padx=18,
            pady=28
        )

        # Main content area
        self.main_area = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=BG
        )
        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        # Top header
        header = ctk.CTkFrame(
            self.main_area,
            fg_color=WHITE,
            corner_radius=0,
            height=120
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew"
        )
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)

        self.heading = ctk.CTkLabel(
            header,
            text="",
            text_color=TEXT,
            font=("Arial", 24, "bold"),
            anchor="w"
        )
        self.heading.grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=(15, 0)
        )

        self.subheading = ctk.CTkLabel(
            header,
            text="",
            text_color=MUTED,
            font=("Arial", 13),
            height=40,
            anchor="w"
        )
        self.subheading.grid(
            row=1,
            column=0,
            sticky="w",
            padx=31,
            pady=(0, 12)
)

        self.body = None

        # Bottom feedback bar
        statusbar = ctk.CTkFrame(
            self.main_area,
            fg_color=WHITE,
            corner_radius=0,
            height=58
        )
        statusbar.grid(
            row=2,
            column=0,
            sticky="ew"
        )
        statusbar.grid_propagate(False)

        self.status = ctk.CTkLabel(
            statusbar,
            text=(
                "Saving is unavailable until the JSON file is repaired."
                if self.storage_error else
                "Ready. Select Save Progress to keep your changes."
            ),
            text_color=MUTED,
            font=("Arial", 11),
            height=40,
            anchor="w"
        )
        self.status.pack(
            fill="x",
            padx=26,
            pady=7
        )

    
    # This method creates a card-like frame with a title and optional subtitle, used for displaying grouped information in the GUI.
    def create_card(self, parent, title, subtitle=None):

        card = ctk.CTkFrame(
            parent,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 16, "bold"),
            height=36,
            text_color=TEXT,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(17, 3 if subtitle else 13)
        )

        if subtitle:

            ctk.CTkLabel(
                card,
                text=subtitle,
                font=("Arial", 10),
                text_color=MUTED,
                anchor="w",
                wraplength=590,
                justify="left"
            ).pack(
                fill="x",
                padx=20,
                pady=(0, 14)
            )

        return card

    # This method creates a labeled input field with a placeholder and optional required indicator, returning the entry widget for further use.
    def create_input(self, parent, label, placeholder="", required=True):
        # Label remains visible while typing; * shows a required field.
        ctk.CTkLabel(
            parent,
            text=label + (" *" if required else " (Optional)"),
            text_color=TEXT,
            font=("Arial", 11, "bold"), anchor="w"
        ).pack(fill="x", pady=(10, 4))

        entry = ctk.CTkEntry(
            parent, placeholder_text=placeholder,
            height=42, corner_radius=9,
            border_width=1, border_color=BORDER,
            fg_color="#FAFCFF", text_color=TEXT,
            font=("Arial", 11)
        )
        entry.pack(fill="x")

        # A visible focus outline gives keyboard users feedback.
        entry.bind(
            "<FocusIn>",
            lambda _e, w=entry: w.configure(border_color=BLUE, border_width=2)
        )
        entry.bind(
            "<FocusOut>",
            lambda _e, w=entry: w.configure(border_color=BORDER, border_width=1)
        )
        return entry

    # This method creates a button with a label and command, suitable for use in the GUI.
    def create_button(
        self, parent, label, command, secondary=False, width=140
    ):
        button = ctk.CTkButton(
            parent, text=label, command=command,
            height=42, width=width, corner_radius=9,
            font=("Arial", 11, "bold"),
            fg_color=PALE_BLUE if secondary else BLUE,
            text_color=BLUE if secondary else WHITE,
            hover_color="#DCE9FF" if secondary else BLUE_HOVER,
            border_width=0
        )
        # Enter/Space can activate focused action buttons.
        button.bind("<Return>", lambda _e: button.invoke())
        button.bind("<space>", lambda _e: button.invoke())
        button.bind("<FocusIn>", lambda _e: button.configure(
            border_width=2, border_color="#0F172A"
        ))
        button.bind("<FocusOut>", lambda _e: button.configure(border_width=0))
        return button

    # This method creates a table with the specified columns and styling.
    def create_table(self, parent, columns, widths=None, height=10):
        holder = ctk.CTkFrame(
            parent, fg_color=WHITE, corner_radius=0
        )
        holder.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        table = ttk.Treeview(
            holder, columns=columns, show="headings",
            style="Clinic.Treeview", height=height,
            selectmode="browse"
        )
        for i, column in enumerate(columns):
            table.heading(column, text=column)
            table.column(
                column, width=widths[i] if widths else 115,
                minwidth=75, stretch=True, anchor="w"
            )

        # Both scroll directions prevent columns being cut off.
        v_scroll = ttk.Scrollbar(holder, orient="vertical", command=table.yview)
        h_scroll = ttk.Scrollbar(holder, orient="horizontal", command=table.xview)
        table.configure(
            yscrollcommand=v_scroll.set,
            xscrollcommand=h_scroll.set
        )
        holder.grid_rowconfigure(0, weight=1)
        holder.grid_columnconfigure(0, weight=1)
        table.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        return table

    # This method checks that all required fields in a form are filled, highlighting the first missing field and raising an error if any are incomplete.
    def check_required(self, fields, optional=()):
        """Highlight the first missing required field and explain the fix."""
        for key, field in fields.items():
            if key in optional or field.cget("state") == "disabled":
                continue
            if not field.get().strip():
                field.configure(border_color=RED, border_width=2)
                field.focus_set()
                raise ValueError(
                    "Please complete the required fields marked with *."
                )

    def show_success(self, message):

        self.status.configure(
            text="✓  " + message,
            text_color=GREEN
        )

    def show_error(self, error):

        self.status.configure(
            text="Please check your input and try again.",
            text_color=RED
        )

        messagebox.showerror(
            "Check your information",
            str(error),
            parent=self
        )


    # This method displays the specified page in the main content area, updating the header and highlighting the active page in the sidebar.
    def show_page(self, page):

        self.active_page = page

        titles = {
            "Dashboard": (
                "Dashboard",
                "Your clinic at a glance"
            ),
            "Patients": (
                "Patients",
                "Register patients and keep details up to date"
            ),
            "Staff": (
                "Doctors & Nurses",
                "Register staff and link nurses to doctors"
            ),
            "Records": (
                "Medical Records",
                "Track diagnoses and prescriptions"
            ),
            "Appointments": (
                "Appointments",
                "Manage patient appointments"
            )
        }

        self.heading.configure(text=titles[page][0])
        self.subheading.configure(text=titles[page][1])

        # Highlight the active page.
        for name, button in self.page_buttons.items():

            button.configure(
                fg_color=(
                    BLUE if name == page else "transparent"
                ),
                text_color=(
                    WHITE if name == page else "#DDE6F5"
                )
            )

        # Replace the current page.
        if self.body is not None:
            self.body.destroy()

        self.body = ctk.CTkScrollableFrame(
            self.main_area,
            fg_color="transparent",
            corner_radius=0
        )

        self.body.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=24,
            pady=18
        )

        builders = {
            "Dashboard": self.build_dashboard,
            "Patients": self.build_patients,
            "Staff": self.build_staff,
            "Records": self.build_records,
            "Appointments": self.build_appointments
        }

        builders[page]()

    # This method builds the dashboard page, displaying key metrics and quick action buttons for managing the clinic.

    def build_dashboard(self):

        for column in range(3):
            self.body.grid_columnconfigure(
                column, weight=1
            )

        metrics = [
            ("REGISTERED PATIENTS", len(self.patients)),
            ("DOCTORS", len(self.doctors)),
            ("NURSES", len(self.nurses))
        ]

        # Statistic cards
        for column, (label, count) in enumerate(metrics):

            card = self.create_card(
                self.body, label
            )

            card.grid(
                row=0,
                column=column,
                padx=7,
                pady=(5, 20),
                sticky="nsew"
            )

            ctk.CTkLabel(
                card,
                text=str(count),
                text_color=BLUE,
                font=("Arial", 36, "bold")
            ).pack(
                anchor="w",
                padx=20,
                pady=(0, 22)
            )

        welcome = self.create_card(
            self.body,
            "Welcome to ClinicCare",
            "Choose a task below to manage your clinic."
        )
        welcome.grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=7
        )

        actions = ctk.CTkFrame(
            welcome,
            fg_color="transparent"
        )
        actions.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        quick_actions = [
            ("Register a Patient", "Patients"),
            ("Manage Clinic Staff", "Staff"),
            ("Update Medical Records", "Records")
        ]

        for label, page in quick_actions:

            self.create_button(
                actions,
                label,
                lambda p=page: self.show_page(p),
                width=180
            ).pack(
                side="left",
                padx=(0, 10)
            )

        info = self.create_card(
            self.body,
            "System Features"
        )
        info.grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=7,
            pady=20
        )

        ctk.CTkLabel(
            info,
            text=(
                "The system allows clinic staff to register and update patients, manage doctors and nurses, assign nurses to doctors, schedule appointments, and maintain medical records.\n\n"
                "Users can also save their progress and load previously saved information when reopening the application."
                
            ),
            text_color=MUTED,
            justify="left",
            anchor="w",
            font=("Arial", 11),
            wraplength=690
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

   # This method builds the patients page, allowing users to register new patients, update existing patient information, and manage the patient directory.

    def build_patients(self):

        self.body.grid_columnconfigure(
            0, weight=0, minsize=350
        )
        self.body.grid_columnconfigure(
            1, weight=1
        )

        left = self.create_card(
            self.body,
            "Register or Update Patient",
            "Required fields are marked with *."
        )
        left.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 12),
            pady=4
        )

        form = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )
        form.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        self.patient_fields = {
            "person_id": self.create_input(
                form, "Patient ID", "e.g., P100"
            ),
            "name": self.create_input(
                form, "Full Name", "e.g., Alex Rivera"
            ),
            "dob": self.create_input(
                form, "Date of Birth", "YYYY-MM-DD"
            ),
            "phone": self.create_input(
                form, "Phone", "e.g., 555-123-4567"
            ),
            "email": self.create_input(
                form, "Email", "name@example.com"
            )
        }

        # Patient form buttons
        actions = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )
        actions.pack(
            fill="x",
            padx=20,
            pady=(8, 20)
        )

        self.create_button(
            actions, "Register",
            self.add_patient, width=90
        ).pack(side="left", padx=(0, 6))

        self.create_button(
            actions, "Update",
            self.update_patient,
            secondary=True, width=90
        ).pack(side="left", padx=(0, 6))

        self.create_button(
            actions, "Clear Form",
            self.clear_patient,
            secondary=True, width=95
        ).pack(side="left")

        # Patient directory card
        right = self.create_card(
            self.body,
            "Patient Directory",
            "Select a patient from the table to update or delete their information."
        )
        right.grid(
            row=0,
            column=1,
            sticky="nsew",
            pady=4
        )

        # Destructive action is separate from the registration buttons.
        # This clear red signifier and confirmation prevent accidental deletion.
        ctk.CTkButton(
            right,
            text="Delete Selected Patient",
            command=self.delete_patient,
            width=190,
            height=40,
            corner_radius=9,
            fg_color=RED,
            hover_color="#991B1B",
            text_color=WHITE,
            font=("Arial", 11, "bold")
        ).pack(anchor="e", padx=18, pady=(0, 12))

        self.patient_table = self.create_table(
            right,
            ("ID", "Name", "DOB", "Phone", "Email"),
            (70, 140, 100, 115, 175),
            height=13
        )

        for patient in self.patients.values():

            self.patient_table.insert(
                "",
                "end",
                values=(
                    patient.person_id,
                    patient.name,
                    patient.dob,
                    patient.phone,
                    patient.email
                )
            )

        self.patient_table.bind(
            "<<TreeviewSelect>>",
            self.select_patient
        )

        self.selected_patient_id = None


    # This method handles the selection of a patient from the directory table, populating the form fields with the selected patient's information for viewing or editing.
    def select_patient(self, event=None):

        selected = self.patient_table.selection()

        if not selected:
            return

        patient_id = self.patient_table.item(
            selected[0], "values"
        )[0]

        patient = self.patients[patient_id]
        self.selected_patient_id = patient_id

        values = {
            "person_id": patient.person_id,
            "name": patient.name,
            "dob": patient.dob,
            "phone": patient.phone,
            "email": patient.email
        }

        for key, widget in self.patient_fields.items():

            widget.configure(state="normal")
            widget.delete(0, "end")
            widget.insert(0, values[key])

        # Prevent accidental changes to the unique ID.
        self.patient_fields["person_id"].configure(
            state="disabled"
        )

    # This method clears the patient form fields and resets the selection in the directory table.
    def clear_patient(self):

        self.selected_patient_id = None

        for widget in self.patient_fields.values():
            widget.configure(state="normal")
            widget.delete(0, "end")

        for item in self.patient_table.selection():
            self.patient_table.selection_remove(item)
    # This method deletes a selected patient from the directory and removes their medical record from the current session, with confirmation to prevent accidental deletion.
    def delete_patient(self):
        """Delete a selected patient and their medical record in this session."""
        selected = self.patient_table.selection()

        if not selected:
            self.show_error(
                ValueError("Please select the patient you want to delete.")
            )
            return

        patient_id = self.patient_table.item(selected[0], "values")[0]
        patient = self.patients.get(patient_id)

        if patient is None:
            self.show_error(ValueError("This patient no longer exists."))
            self.show_page("Patients")
            return

        if any(
            appointment.patient_id == patient_id
            for appointment in self.appointments.values()
        ):
            self.show_error(ValueError(
                "This patient has appointments. Delete those appointments "
                "before removing the patient."
            ))
            return

        confirmed = messagebox.askyesno(
            "Confirm patient deletion",
            f"Delete {patient.name} (ID: {patient_id})?\n\n"
            "This will also remove their medical record from the current session.\n"
            "This action cannot be undone.",
            icon="warning",
            parent=self
        )

        if not confirmed:
            return

        del self.patients[patient_id]

        if self.record_patient_id == patient_id:
            self.record_patient_id = None

        # Rebuild the directory to clear the selection and refresh its rows.
        self.show_page("Patients")
        self.show_success(f"Patient {patient.name} was deleted.")

    # This method adds a new patient to the directory after validating the input fields, ensuring that the patient ID is unique and all required information is provided.
    def add_patient(self):

        try:
            if self.selected_patient_id:
                raise ValueError(
                    "Please clear the form before registering another patient."
                )

            self.check_required(self.patient_fields)
            values = {
                key: widget.get().strip()
                for key, widget in self.patient_fields.items()
            }

            patient = Patient(**values)

            if patient.person_id in self.patients:
                raise ValueError(
                    "That patient ID is already registered."
                )

            self.patients[patient.person_id] = patient

            self.show_page("Patients")
            self.show_success(
                f"Patient {patient.name} registered successfully."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    # This method updates the information of a selected patient in the directory after validating the input fields, ensuring that all required information is provided and the patient exists.
    def update_patient(self):

        try:
            if not self.selected_patient_id:
                raise ValueError(
                    "Select a patient from the table to update."
                )

            self.check_required(self.patient_fields)
            patient = self.patients[
                self.selected_patient_id
            ]

            patient.update_info(
                name=self.patient_fields["name"].get(),
                dob=self.patient_fields["dob"].get(),
                phone=self.patient_fields["phone"].get(),
                email=self.patient_fields["email"].get()
            )

            self.show_page("Patients")
            self.show_success(
                f"Patient {patient.person_id} updated successfully."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

   
    # This method builds the staff page, allowing users to register doctors and nurses, assign nurses to doctors, and view the staff directory with their respective details.
    def build_staff(self):
        self.selected_doctor_id = None
        self.selected_nurse_id = None

        for column in range(2):
            self.body.grid_columnconfigure(
                column, weight=1
            )

        doctor_card = self.create_card(
            self.body,
            "Doctor Information",
            "Register or update a doctor."
        )

        nurse_card = self.create_card(
            self.body,
            "Nurse Information",
            "Register or update a nurse."
        )

        doctor_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8),
            pady=4
        )

        nurse_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0),
            pady=4
        )

        self.doctor_fields = self.create_staff_form(
            doctor_card,
            ("Specialty", "Schedule (comma-separated)")
        )

        self.nurse_fields = self.create_staff_form(
            nurse_card,
            ("Department",)
        )

        for card, add_label, add_action, update_label, update_action, clear_action in (
            (doctor_card, "Register Doctor", self.add_doctor,
             "Update Doctor", self.update_doctor, self.clear_doctor),
            (nurse_card, "Register Nurse", self.add_nurse,
             "Update Nurse", self.update_nurse, self.clear_nurse)
        ):
            buttons = ctk.CTkFrame(card, fg_color="transparent")
            buttons.pack(fill="x", padx=20, pady=(8, 22))
            for column in (0, 1):
                buttons.grid_columnconfigure(column, weight=1)
            self.create_button(
                buttons, add_label, add_action, width=135
            ).grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")
            self.create_button(
                buttons, update_label, update_action,
                secondary=True, width=135
            ).grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")
            self.create_button(
                buttons, "Clear Form", clear_action,
                secondary=True, width=135
            ).grid(row=1, column=0, columnspan=2, pady=4, sticky="ew")

        # Doctor–nurse aggregation section
        assignment = self.create_card(
            self.body,
            "Manage Nurse Assignments",
            "Assign, remove, or move an existing nurse to a different doctor."
        )
        assignment.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=16
        )

        # Mapping + signifiers: each dropdown has a clear, permanent label.
        bar = ctk.CTkFrame(assignment, fg_color="transparent")
        bar.pack(fill="x", padx=20, pady=(0, 20))
        bar.grid_columnconfigure(0, weight=1)
        bar.grid_columnconfigure(1, weight=1)

        self.doctor_choices = {
            f"{d.person_id} | {d.name}": d.person_id
            for d in self.doctors.values()
        }
        self.nurse_choices = {
            f"{n.person_id} | {n.name}": n.person_id
            for n in self.nurses.values()
        }

        # Helper function to create a labeled dropdown menu for selecting doctors or nurses.
        def chooser(column, heading, options, empty_label):
            field = ctk.CTkFrame(bar, fg_color="transparent")
            field.grid(row=0, column=column, sticky="ew", padx=(0, 16))
            ctk.CTkLabel(
                field, text=heading + " *", text_color=TEXT,
                font=("Arial", 11, "bold"), anchor="w"
            ).pack(fill="x", pady=(0, 6))
            menu = ctk.CTkOptionMenu(
                field, values=list(options) or [empty_label],
                height=42, corner_radius=9, fg_color=PALE_BLUE,
                button_color=BLUE, button_hover_color=BLUE_HOVER,
                text_color=TEXT
            )
            menu.pack(fill="x")
            menu.set(empty_label)
            return menu

        self.doctor_menu = chooser(
            0, "Select Doctor", self.doctor_choices, "Choose a doctor"
        )
        self.nurse_menu = chooser(
            1, "Select Nurse", self.nurse_choices, "Choose a nurse"
        )
        self.create_button(
            bar, "Assign Nurse", self.assign_nurse, width=160
        ).grid(row=1, column=0, padx=(0, 8), sticky="ew", pady=(16, 0))
        self.create_button(
            bar, "Remove Assignment", self.unassign_nurse,
            secondary=True, width=160
        ).grid(row=1, column=1, sticky="ew", pady=(16, 0))
        self.create_button(
            bar, "Move Nurse to Selected Doctor", self.reassign_nurse,
            secondary=True, width=240
        ).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0)
        )

        # Staff directory
        directory = self.create_card(
            self.body,
            "Staff Directory"
        )
        directory.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="nsew"
        )

        ctk.CTkLabel(
            directory,
            text="Doctors",
            font=("Arial", 12, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        self.doctor_table = self.create_table(
            directory,
            (
                "ID", "Name", "Specialty",
                "Schedule", "Assigned nurses"
            ),
            (70, 140, 130, 180, 150),
            height=5
        )

        for doctor in self.doctors.values():

            self.doctor_table.insert(
                "",
                "end",
                values=(
                    doctor.person_id,
                    doctor.name,
                    doctor.specialty,
                    ", ".join(doctor.schedule) or "Not set",
                    ", ".join(
                        nurse.person_id
                        for nurse in doctor.nurses
                    ) or "None"
                )
            )

        ctk.CTkLabel(
            directory,
            text="Nurses",
            font=("Arial", 12, "bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        self.nurse_table = self.create_table(
            directory,
            ("ID", "Name", "Department"),
            (90, 210, 180),
            height=5
        )

        for nurse in self.nurses.values():

            self.nurse_table.insert(
                "",
                "end",
                values=(
                    nurse.person_id,
                    nurse.name,
                    nurse.department
                )
            )

        self.doctor_table.bind("<<TreeviewSelect>>", self.select_doctor)
        self.nurse_table.bind("<<TreeviewSelect>>", self.select_nurse)

    def create_staff_form(self, card, extras):

        form = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        form.pack(
            fill="x",
            padx=20,
            pady=(0, 8)
        )

        fields = {
            "person_id": self.create_input(
                form, "Staff ID", "e.g., D100 or N100"
            ),
            "name": self.create_input(
                form, "Full Name", "Full Name"
            ),
            "phone": self.create_input(
                form, "Phone", "555-123-4567"
            ),
            "email": self.create_input(
                form, "Email", "name@clinic.org"
            )
        }

        fields["special"] = self.create_input(
            form, extras[0]
        )

        if len(extras) > 1:

            fields["schedule"] = self.create_input(
                form,
                extras[1],
                "Mon 9-12, Tue 1-4",
                required=False
            )

        return fields


    # This method adds a new doctor to the staff directory after validating the input fields, ensuring that the doctor ID is unique and all required information is provided. 
    # It also handles optional scheduling information.
    def add_doctor(self):

        try:
            self.check_required(self.doctor_fields, optional=("schedule",))
            values = {
                key: widget.get().strip()
                for key, widget in self.doctor_fields.items()
            }

            schedule = [
                item.strip()
                for item in values["schedule"].split(",")
                if item.strip()
            ]

            doctor = Doctor(
                values["person_id"],
                values["name"],
                values["phone"],
                values["email"],
                values["special"],
                schedule
            )

            if doctor.person_id in self.doctors:
                raise ValueError(
                    "That doctor ID is already registered."
                )

            self.doctors[doctor.person_id] = doctor

            self.show_page("Staff")
            self.show_success(
                f"Doctor {doctor.name} registered successfully."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    # This method adds a new nurse to the staff directory after validating the input fields, ensuring that the nurse ID is unique and all required information is provided.
    def add_nurse(self):

        try:
            self.check_required(self.nurse_fields)
            values = {
                key: widget.get().strip()
                for key, widget in self.nurse_fields.items()
            }

            nurse = Nurse(
                values["person_id"],
                values["name"],
                values["phone"],
                values["email"],
                values["special"]
            )

            if nurse.person_id in self.nurses:
                raise ValueError(
                    "That nurse ID is already registered."
                )

            self.nurses[nurse.person_id] = nurse

            self.show_page("Staff")
            self.show_success(
                f"Nurse {nurse.name} registered successfully."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    def select_doctor(self, _event=None):
        selected = self.doctor_table.selection()
        if not selected:
            return
        doctor_id = self.doctor_table.item(selected[0], "values")[0]
        doctor = self.doctors.get(doctor_id)
        if doctor is None:
            return

        self.selected_doctor_id = doctor_id
        values = {
            "person_id": doctor.person_id,
            "name": doctor.name,
            "phone": doctor.phone,
            "email": doctor.email,
            "special": doctor.specialty,
            "schedule": ", ".join(doctor.schedule)
        }
        for key, field in self.doctor_fields.items():
            field.configure(state="normal")
            field.delete(0, "end")
            field.insert(0, values[key])
        self.doctor_fields["person_id"].configure(state="disabled")

    def select_nurse(self, _event=None):
        selected = self.nurse_table.selection()
        if not selected:
            return
        nurse_id = self.nurse_table.item(selected[0], "values")[0]
        nurse = self.nurses.get(nurse_id)
        if nurse is None:
            return

        self.selected_nurse_id = nurse_id
        values = {
            "person_id": nurse.person_id,
            "name": nurse.name,
            "phone": nurse.phone,
            "email": nurse.email,
            "special": nurse.department
        }
        for key, field in self.nurse_fields.items():
            field.configure(state="normal")
            field.delete(0, "end")
            field.insert(0, values[key])
        self.nurse_fields["person_id"].configure(state="disabled")

    def clear_doctor(self):
        self.selected_doctor_id = None
        for field in self.doctor_fields.values():
            field.configure(state="normal")
            field.delete(0, "end")
        for item in self.doctor_table.selection():
            self.doctor_table.selection_remove(item)

    def clear_nurse(self):
        self.selected_nurse_id = None
        for field in self.nurse_fields.values():
            field.configure(state="normal")
            field.delete(0, "end")
        for item in self.nurse_table.selection():
            self.nurse_table.selection_remove(item)

    def update_doctor(self):
        try:
            if not self.selected_doctor_id:
                raise ValueError("Select a doctor from the directory to update.")

            self.check_required(
                self.doctor_fields, optional=("schedule",)
            )
            values = {
                key: field.get().strip()
                for key, field in self.doctor_fields.items()
            }
            if values["person_id"] != self.selected_doctor_id:
                raise ValueError("Doctor IDs cannot be changed.")

            schedule = [
                item.strip() for item in values["schedule"].split(",")
                if item.strip()
            ]
            # Validate every new field before changing the existing object.
            candidate = Doctor(
                self.selected_doctor_id, values["name"], values["phone"],
                values["email"], values["special"], schedule
            )
            doctor = self.doctors[self.selected_doctor_id]
            doctor.update_contact(
                name=candidate.name, phone=candidate.phone,
                email=candidate.email
            )
            doctor.specialty = candidate.specialty
            doctor.schedule = candidate.schedule

            self.show_page("Staff")
            self.show_success(
                "Doctor information updated. Select Save Progress to keep it."
            )
        except (ValueError, TypeError, KeyError) as error:
            self.show_error(error)

    def update_nurse(self):
        try:
            if not self.selected_nurse_id:
                raise ValueError("Select a nurse from the directory to update.")

            self.check_required(self.nurse_fields)
            values = {
                key: field.get().strip()
                for key, field in self.nurse_fields.items()
            }
            if values["person_id"] != self.selected_nurse_id:
                raise ValueError("Nurse IDs cannot be changed.")

            candidate = Nurse(
                self.selected_nurse_id, values["name"], values["phone"],
                values["email"], values["special"]
            )
            nurse = self.nurses[self.selected_nurse_id]
            nurse.update_contact(
                name=candidate.name, phone=candidate.phone,
                email=candidate.email
            )
            nurse.department = candidate.department

            self.show_page("Staff")
            self.show_success(
                "Nurse information updated. Select Save Progress to keep it."
            )
        except (ValueError, TypeError, KeyError) as error:
            self.show_error(error)

    def selected_nurse_assignment(self):
        doctor_id = self.doctor_choices.get(self.doctor_menu.get())
        nurse_id = self.nurse_choices.get(self.nurse_menu.get())
        if not doctor_id or not nurse_id:
            raise ValueError("Please select a registered doctor and nurse.")
        return doctor_id, nurse_id

    # This method assigns a selected nurse to a selected doctor, ensuring that both selections are valid and that the nurse is associated with the doctor in the system.
    def assign_nurse(self):

        try:
            doctor_id, nurse_id = self.selected_nurse_assignment()

            # Aggregation:
            # Associate an existing Nurse with Doctor.
            self.doctors[doctor_id].assign_nurse(
                self.nurses[nurse_id]
            )

            self.show_page("Staff")
            self.show_success(
                f"Nurse {nurse_id} assigned "
                f"to doctor {doctor_id}."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    def unassign_nurse(self):
        try:
            doctor_id, nurse_id = self.selected_nurse_assignment()
            doctor = self.doctors[doctor_id]
            if not messagebox.askyesno(
                "Remove Nurse Assignment",
                f"Remove nurse {nurse_id} from doctor {doctor_id}?\n\n"
                "The nurse will remain registered in ClinicCare.",
                parent=self
            ):
                return

            doctor.remove_nurse(nurse_id)
            self.show_page("Staff")
            self.show_success(
                "Nurse assignment removed. Select Save Progress to keep it."
            )
        except (ValueError, TypeError, KeyError) as error:
            self.show_error(error)

    def reassign_nurse(self):
        try:
            doctor_id, nurse_id = self.selected_nurse_assignment()
            target = self.doctors[doctor_id]
            nurse = self.nurses[nurse_id]
            assigned = [
                doctor for doctor in self.doctors.values()
                if any(item.person_id == nurse_id for item in doctor.nurses)
            ]
            if len(assigned) == 1 and assigned[0] is target:
                raise ValueError(
                    "This nurse is already assigned to the selected doctor."
                )

            if assigned and not messagebox.askyesno(
                "Change Nurse Assignment",
                f"Move nurse {nurse_id} to doctor {doctor_id}?\n\n"
                "The nurse's other doctor assignments will be removed. "
                "The nurse record itself will not be deleted.",
                parent=self
            ):
                return

            for doctor in assigned:
                if doctor is not target:
                    doctor.remove_nurse(nurse_id)
            if not any(
                item.person_id == nurse_id for item in target.nurses
            ):
                target.assign_nurse(nurse)

            self.show_page("Staff")
            self.show_success(
                "Nurse assignment changed. Select Save Progress to keep it."
            )
        except (ValueError, TypeError, KeyError) as error:
            self.show_error(error)


   # This method builds the medical records page, allowing users to select a patient, add diagnoses and prescriptions, and view the patient's medical history in a structured format.
    def build_records(self):

        self.body.grid_columnconfigure(
            0, weight=0, minsize=350
        )
        self.body.grid_columnconfigure(
            1, weight=1
        )

        left = self.create_card(
            self.body,
            "Update Medical Record"
        )
        left.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 12),
            pady=4
        )

        form = ctk.CTkFrame(
            left,
            fg_color="transparent"
        )
        form.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        ctk.CTkLabel(
            form,
            text="Select a Patient",
            font=("Arial", 11, "bold"),
            text_color=TEXT
        ).pack(
            fill="x",
            pady=(5, 4)
        )

        self.record_choices = {
            f"{p.person_id} | {p.name}": p.person_id
            for p in self.patients.values()
        }

        choices = (
            list(self.record_choices)
            or ["No patients registered"]
        )

        self.record_menu = ctk.CTkOptionMenu(
            form,
            values=choices,
            height=39,
            corner_radius=9,
            fg_color=PALE_BLUE,
            button_color=BLUE,
            button_hover_color=BLUE_HOVER,
            text_color=TEXT,
            command=self.choose_record_patient
        )
        self.record_menu.pack(fill="x")

        if self.record_patient_id in self.patients:

            current = next(
                (
                    label
                    for label, patient_id
                    in self.record_choices.items()
                    if patient_id == self.record_patient_id
                ),
                choices[0]
            )
            self.record_menu.set(current)

        elif self.record_choices:
            self.record_patient_id = (
                self.record_choices[choices[0]]
            )

        else:
            self.record_patient_id = None

        self.diagnosis_input = self.create_input(
            form,
            "Diagnosis",
            "e.g., Seasonal allergies"
        )

        diagnosis_buttons = ctk.CTkFrame(
            form, fg_color="transparent"
        )
        diagnosis_buttons.pack(fill="x", pady=(10, 17))
        for column in (0, 1):
            diagnosis_buttons.grid_columnconfigure(column, weight=1)
        self.create_button(
            diagnosis_buttons, "Add Diagnosis", self.add_diagnosis,
            width=135
        ).grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.create_button(
            diagnosis_buttons, "Update Diagnosis", self.update_diagnosis,
            secondary=True, width=135
        ).grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")
        self.create_button(
            diagnosis_buttons, "Remove Diagnosis", self.remove_diagnosis,
            secondary=True, width=135
        ).grid(row=1, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.create_button(
            diagnosis_buttons, "Clear Diagnosis", self.clear_diagnosis,
            secondary=True, width=135
        ).grid(row=1, column=1, padx=(5, 0), pady=4, sticky="ew")

        ctk.CTkFrame(
            form,
            height=1,
            fg_color=BORDER
        ).pack(
            fill="x",
            pady=8
        )

        self.rx_med = self.create_input(
            form,
            "Medication",
            "e.g., Amoxicillin"
        )

        self.rx_dose = self.create_input(
            form,
            "Dosage",
            "e.g., 250 mg daily"
        )

        self.rx_refills = self.create_input(
            form,
            "Refills",
            "0 or more"
        )
        self.rx_refills.insert(0, "0")

        buttons = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        buttons.pack(
            fill="x",
            pady=(13, 0)
        )

        for column in (0, 1):
            buttons.grid_columnconfigure(column, weight=1)
        self.create_button(
            buttons, "Add Prescription", self.add_prescription,
            width=139
        ).grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.create_button(
            buttons, "Update Prescription", self.update_prescription,
            secondary=True, width=139
        ).grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")
        self.create_button(
            buttons, "Remove Prescription", self.remove_prescription,
            secondary=True, width=139
        ).grid(row=1, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.create_button(
            buttons, "Clear Prescription", self.clear_prescription,
            secondary=True, width=139
        ).grid(row=1, column=1, padx=(5, 0), pady=4, sticky="ew")

        self.editing_medication = None
        self.editing_diagnosis_index = None

        # Right side: patient history
        right = self.create_card(
            self.body,
            "Patient Medical History",
            "Select a row to edit or remove it."
        )
        right.grid(
            row=0,
            column=1,
            sticky="nsew",
            pady=4
        )

        ctk.CTkLabel(
            right,
            text="Diagnoses",
            text_color=TEXT,
            font=("Arial", 12, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        self.diagnosis_table = self.create_table(
            right,
            ("Diagnosis",),
            (330,),
            height=5
        )
        self.diagnosis_table.bind(
            "<<TreeviewSelect>>", self.select_diagnosis
        )

        ctk.CTkLabel(
            right,
            text="Prescriptions",
            text_color=TEXT,
            font=("Arial", 12, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 8)
        )

        self.rx_table = self.create_table(
            right,
            ("Medication", "Dosage", "Refills"),
            (170, 180, 80),
            height=9
        )

        self.rx_table.bind(
            "<<TreeviewSelect>>",
            self.select_prescription
        )

        clear_button = ctk.CTkButton(
            right,
            text="Clear Patient Medical History",
            command=self.clear_medical_history,
            height=42,
            width=260,
            corner_radius=9,
            fg_color=RED,
            hover_color="#962323",
            text_color=WHITE,
            font=("Arial", 11, "bold")
        )
        clear_button.pack(anchor="w", padx=20, pady=(0, 18))

        self.refresh_records()

    # This method handles the selection of a patient from the dropdown menu in the medical records page, updating the current patient context and refreshing the displayed diagnoses and prescriptions.
    def choose_record_patient(self, label):

        self.record_patient_id = (
            self.record_choices.get(label)
        )

        self.clear_prescription()
        self.clear_diagnosis()
        self.refresh_records()

    def current_patient(self):

        if (
            not self.record_patient_id
            or self.record_patient_id not in self.patients
        ):
            raise ValueError(
                "Register and select a patient first."
            )

        return self.patients[self.record_patient_id]

    # This method refreshes the diagnoses and prescriptions tables for the currently selected patient, clearing any existing entries and repopulating them with the latest data from the patient's medical record.
    def refresh_records(self):

        for table in (
            self.diagnosis_table,
            self.rx_table
        ):
            for item in table.get_children():
                table.delete(item)

        if self.record_patient_id not in self.patients:
            return

        record = self.patients[
            self.record_patient_id
        ].medical_record

        for index, diagnosis in enumerate(record.diagnoses):

            self.diagnosis_table.insert(
                "",
                "end",
                iid=f"diagnosis-{index}",
                values=(diagnosis,)
            )

        for prescription in record.prescriptions:

            self.rx_table.insert(
                "",
                "end",
                values=(
                    prescription["medication_name"],
                    prescription["dosage"],
                    prescription["refills"]
                )
            )

    # This method adds a new diagnosis to the currently selected patient's medical record after validating the input field, ensuring that a patient is selected and the diagnosis information is provided.
    def add_diagnosis(self):

        try:
            if self.editing_diagnosis_index is not None:
                raise ValueError(
                    "Select Update Diagnosis, or clear the selected "
                    "diagnosis before adding another one."
                )
            self.check_required({"diagnosis": self.diagnosis_input})
            patient = self.current_patient()

            patient.medical_record.add_diagnosis(
                self.diagnosis_input.get()
            )

            self.refresh_records()
            self.clear_diagnosis()

            self.show_success(
                f"Diagnosis added for {patient.name}. Select Save Progress to keep it."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    def select_diagnosis(self, _event=None):
        selected = self.diagnosis_table.selection()
        if not selected:
            return
        try:
            index = int(selected[0].split("-")[-1])
            diagnosis = self.current_patient().medical_record.diagnoses[index]
        except (ValueError, IndexError):
            return

        self.editing_diagnosis_index = index
        self.diagnosis_input.delete(0, "end")
        self.diagnosis_input.insert(0, diagnosis)

    def update_diagnosis(self):
        try:
            if self.editing_diagnosis_index is None:
                raise ValueError(
                    "Select a diagnosis from the table before updating it."
                )
            self.check_required({"diagnosis": self.diagnosis_input})
            patient = self.current_patient()
            diagnosis = patient._required_text(
                self.diagnosis_input.get(), "Diagnosis"
            )
            record = patient.medical_record
            if not 0 <= self.editing_diagnosis_index < len(record.diagnoses):
                raise ValueError("The selected diagnosis no longer exists.")

            record.diagnoses[self.editing_diagnosis_index] = diagnosis
            self.refresh_records()
            self.clear_diagnosis()
            self.show_success(
                "Diagnosis updated. Select Save Progress to keep it."
            )
        except (ValueError, TypeError) as error:
            self.show_error(error)

    def remove_diagnosis(self):
        try:
            if self.editing_diagnosis_index is None:
                raise ValueError(
                    "Select a diagnosis from the table before removing it."
                )
            patient = self.current_patient()
            record = patient.medical_record
            if not 0 <= self.editing_diagnosis_index < len(record.diagnoses):
                raise ValueError("The selected diagnosis no longer exists.")
            diagnosis = record.diagnoses[self.editing_diagnosis_index]
            if not messagebox.askyesno(
                "Remove Diagnosis",
                f"Remove '{diagnosis}' from {patient.name}'s medical record?",
                icon="warning", parent=self
            ):
                return
            record.diagnoses.pop(self.editing_diagnosis_index)
            self.refresh_records()
            self.clear_diagnosis()
            self.show_success(
                "Diagnosis removed. Select Save Progress to keep it."
            )
        except (ValueError, TypeError) as error:
            self.show_error(error)

    def clear_diagnosis(self):
        self.editing_diagnosis_index = None
        self.diagnosis_input.delete(0, "end")
        for item in self.diagnosis_table.selection():
            self.diagnosis_table.selection_remove(item)

    # This method retrieves the values for a new prescription, validating the input fields and ensuring that the refills are a whole number.
    def prescription_values(self):

        try:
            refills = int(self.rx_refills.get())

        except ValueError:
            raise ValueError(
                "Refills must be a whole number "
                "(0, 1, 2, ...)."
            ) from None

        return (
            self.rx_med.get(),
            self.rx_dose.get(),
            refills
        )

    # This method adds a new prescription to the currently selected patient's medical record after validating the input fields, ensuring that a patient is selected and the prescription information is provided. 
    # It also checks if the user is currently editing an existing prescription and prompts them to clear the fields before adding a new one.
    def add_prescription(self):

        try:
            if self.editing_medication is not None:
                raise ValueError(
                    "Click Clear fields before "
                    "adding a new medication."
                )

            self.check_required({
                "medication": self.rx_med,
                "dosage": self.rx_dose,
                "refills": self.rx_refills
            })
            patient = self.current_patient()

            patient.medical_record.add_prescription(
                *self.prescription_values()
            )

            self.refresh_records()
            self.clear_prescription()

            self.show_success(
                f"Prescription added for {patient.name}."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    # Selecting a prescription allows editing its name, dosage, and refills.
    def select_prescription(self, event=None):

        selected = self.rx_table.selection()

        if not selected:
            return

        medication, dose, refills = (
            self.rx_table.item(
                selected[0], "values"
            )
        )

        self.editing_medication = medication

        values = [
            (self.rx_med, medication),
            (self.rx_dose, dose),
            (self.rx_refills, str(refills))
        ]

        for widget, value in values:

            widget.configure(state="normal")
            widget.delete(0, "end")
            widget.insert(0, value)

        self.rx_med.configure(state="normal")

    # This method updates an existing prescription in the currently selected patient's medical record after validating the input fields, ensuring that a prescription is selected and the updated information is provided.
    def update_prescription(self):

        try:
            if self.editing_medication is None:
                raise ValueError(
                    "Select a prescription in the table "
                    "before updating."
                )

            self.check_required({
                "medication": self.rx_med,
                "dosage": self.rx_dose,
                "refills": self.rx_refills
            })
            patient = self.current_patient()

            medication, dose, refills = self.prescription_values()
            record = patient.medical_record
            current = next(
                (
                    item for item in record.prescriptions
                    if item["medication_name"].casefold()
                    == self.editing_medication.casefold()
                ),
                None
            )
            if current is None:
                raise ValueError("The selected prescription no longer exists.")

            # Use MedicalRecord's validation before changing the stored entry.
            validated = MedicalRecord()
            validated.add_prescription(medication, dose, refills)
            replacement = validated.prescriptions[0]
            if any(
                item is not current
                and item["medication_name"].casefold()
                == replacement["medication_name"].casefold()
                for item in record.prescriptions
            ):
                raise ValueError("This medication already exists in the record.")
            current.update(replacement)

            self.refresh_records()
            self.clear_prescription()

            self.show_success(
                f"Prescription updated for {patient.name}. Select Save Progress to keep it."
            )

        except (ValueError, TypeError) as error:
            self.show_error(error)

    def remove_prescription(self):
        try:
            if self.editing_medication is None:
                raise ValueError(
                    "Select a prescription from the table before removing it."
                )
            patient = self.current_patient()
            record = patient.medical_record
            current = next(
                (
                    item for item in record.prescriptions
                    if item["medication_name"].casefold()
                    == self.editing_medication.casefold()
                ),
                None
            )
            if current is None:
                raise ValueError("The selected prescription no longer exists.")

            if not messagebox.askyesno(
                "Remove Prescription",
                f"Remove '{current['medication_name']}' from "
                f"{patient.name}'s medical record?",
                icon="warning", parent=self
            ):
                return
            record.prescriptions.remove(current)
            self.refresh_records()
            self.clear_prescription()
            self.show_success(
                "Prescription removed. Select Save Progress to keep it."
            )
        except (ValueError, TypeError) as error:
            self.show_error(error)

    def clear_medical_history(self):
        try:
            patient = self.current_patient()
            if not messagebox.askyesno(
                "Clear Patient Medical History",
                f"Remove ALL diagnoses and prescriptions for {patient.name}?\n\n"
                "The patient and their medical record will remain registered. "
                "This cannot be undone after saving.",
                icon="warning", parent=self
            ):
                return
            patient.medical_record.diagnoses.clear()
            patient.medical_record.prescriptions.clear()
            self.refresh_records()
            self.clear_diagnosis()
            self.clear_prescription()
            self.show_success(
                "Patient medical history cleared. Select Save Progress to keep it."
            )
        except (ValueError, TypeError) as error:
            self.show_error(error)

    # This method clears the prescription input fields and resets the editing state, allowing the user to add a new prescription or select a different one from the table.
    def clear_prescription(self):

        self.editing_medication = None

        for widget in (
            self.rx_med,
            self.rx_dose,
            self.rx_refills
        ):
            widget.configure(state="normal")
            widget.delete(0, "end")

        self.rx_refills.insert(0, "0")

        for item in self.rx_table.selection():
            self.rx_table.selection_remove(item)

    
    # Appointment booking, editing, status updates, and appointment directory.
    def build_appointments(self):
        self.selected_appointment_id = None
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_columnconfigure(1, weight=2)

        form_card = self.create_card(
            self.body, "Manage Appointments",
            "Book or Update an appointment."
        )
        form_card.grid(
            row=0, column=0, sticky="nsew", padx=(0, 9), pady=(0, 12)
        )
        fields = ctk.CTkFrame(form_card, fg_color="transparent")
        fields.pack(fill="x", padx=20, pady=(0, 6))

        self.appt_id = self.create_input(
            fields, "Appointment ID", "e.g., A001"
        )

        self.appt_patient_choices = {
            f"{p.person_id} | {p.name}": p.person_id
            for p in self.patients.values()
        }
        self.appt_doctor_choices = {
            f"{d.person_id} | {d.name}": d.person_id
            for d in self.doctors.values()
        }
        self.appt_patient = self.appointment_menu(
            fields, "Patient", list(self.appt_patient_choices),
            "Choose a patient"
        )
        self.appt_doctor = self.appointment_menu(
            fields, "Doctor", list(self.appt_doctor_choices),
            "Choose a doctor"
        )
        self.appt_date = self.create_input(
            fields, "Appointment Date", "YYYY-MM-DD"
        )
        self.appt_time = self.create_input(
            fields, "Appointment Time", "HH:MM (24-hour)"
        )
        self.appt_status = self.appointment_menu(
            fields, "Status",
            ["Scheduled", "Completed", "Cancelled"], "Scheduled"
        )
        self.appt_status.set("Scheduled")

        ctk.CTkLabel(
            fields, text="Appointment Summary (Optional)",
            text_color=TEXT, font=("Arial", 11, "bold"),
            anchor="w", height=30
        ).pack(fill="x", pady=(10, 4))
        self.appt_summary = ctk.CTkTextbox(
            fields, height=94, corner_radius=9,
            border_width=1, border_color=BORDER,
            fg_color="#FAFCFF", text_color=TEXT,
            font=("Arial", 11), wrap="word"
        )
        self.appt_summary.pack(fill="x")

        button_area = ctk.CTkFrame(form_card, fg_color="transparent")
        button_area.pack(fill="x", padx=20, pady=(14, 22))
        for column in (0, 1):
            button_area.grid_columnconfigure(column, weight=1)

        self.create_button(
            button_area, "Book Appointment", self.add_appointment,
            width=145
        ).grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.create_button(
            button_area, "Update Appointment", self.update_appointment,
            secondary=True, width=145
        ).grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")
        self.create_button(
            button_area, "Clear Form", self.clear_appointment,
            secondary=True, width=145
        ).grid(row=1, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.create_button(
            button_area, "Delete Appointment", self.delete_appointment,
            secondary=True, width=145
        ).grid(row=1, column=1, padx=(5, 0), pady=4, sticky="ew")

        directory = self.create_card(
            self.body, "Appointment Directory",
            "Select a row to edit an appointment, its status, or its summary."
        )
        directory.grid(
            row=0, column=1, sticky="nsew", padx=(9, 0), pady=(0, 12)
        )
        self.appointment_table = self.create_table(
            directory,
            ("ID", "Patient", "Doctor", "Date", "Time", "Status", "Summary"),
            (90, 145, 145, 115, 75, 105, 225),
            height=15
        )
        self.appointment_table.bind(
            "<<TreeviewSelect>>", self.select_appointment
        )
        for appointment in sorted(
            self.appointments.values(),
            key=lambda item: (item.date_time, item.appointment_id)
        ):
            date_text, time_text = self.split_appointment_time(
                appointment.date_time
            )
            patient = self.patients.get(appointment.patient_id)
            doctor = self.doctors.get(appointment.doctor_id)
            self.appointment_table.insert(
                "", "end", values=(
                    appointment.appointment_id,
                    patient.name if patient else appointment.patient_id,
                    doctor.name if doctor else appointment.doctor_id,
                    date_text, time_text,
                    appointment.status, appointment.summary
                )
            )

    # This method creates a labeled dropdown menu for selecting patients or doctors in the appointment booking form, with a placeholder option if no choices are available.
    def appointment_menu(self, parent, label, options, placeholder):
        ctk.CTkLabel(
            parent, text=label + " *", text_color=TEXT,
            font=("Arial", 11, "bold"), anchor="w", height=30
        ).pack(fill="x", pady=(8, 4))
        menu = ctk.CTkOptionMenu(
            parent, values=options or [placeholder],
            height=42, corner_radius=9, fg_color=PALE_BLUE,
            button_color=BLUE, button_hover_color=BLUE_HOVER,
            text_color=TEXT, font=("Arial", 11)
        )
        menu.pack(fill="x")
        menu.set(placeholder)
        return menu

    @staticmethod
    def split_appointment_time(date_time):
        try:
            value = datetime.fromisoformat(date_time)
            return value.strftime("%Y-%m-%d"), value.strftime("%H:%M")
        except ValueError:
            return date_time, ""

    # Grabs the values from the appointment form, validates them, and constructs an Appointment object.
    # It checks for required fields, valid date and time formats, and ensures that the selected doctor does not have another appointment at the same time unless the status is "Cancelled".
    def appointment_values(self, editing_id=None):
        appointment_id = self.appt_id.get().strip()
        patient_id = self.appt_patient_choices.get(self.appt_patient.get())
        doctor_id = self.appt_doctor_choices.get(self.appt_doctor.get())
        status = self.appt_status.get()

        if not appointment_id:
            raise ValueError("Please enter an appointment ID.")
        if not patient_id or not doctor_id:
            raise ValueError("Select a registered patient and doctor.")
        if status not in ("Scheduled", "Completed", "Cancelled"):
            raise ValueError("Choose a valid appointment status.")

        date_text = self.appt_date.get().strip()
        time_text = self.appt_time.get().strip()
        try:
            when = datetime.strptime(
                f"{date_text} {time_text}", "%Y-%m-%d %H:%M"
            )
        except ValueError:
            raise ValueError(
                "Enter a valid date (YYYY-MM-DD) and time (HH:MM)."
            ) from None

        date_time = when.strftime("%Y-%m-%d %H:%M")
        if status != "Cancelled":
            for appointment in self.appointments.values():
                if appointment.appointment_id == editing_id:
                    continue
                existing_time = self.split_appointment_time(
                    appointment.date_time
                )
                if (
                    appointment.doctor_id == doctor_id
                    and existing_time == (
                        when.strftime("%Y-%m-%d"), when.strftime("%H:%M")
                    )
                    and appointment.status != "Cancelled"
                ):
                    raise ValueError(
                        "This doctor already has an appointment at that time."
                    )

        return Appointment(
            appointment_id, patient_id, doctor_id, date_time,
            status, self.appt_summary.get("1.0", "end").strip()
        )

    def add_appointment(self):
        try:
            appointment = self.appointment_values()
            if appointment.appointment_id in self.appointments:
                raise ValueError(
                    "This appointment ID already exists. Select it to edit."
                )
            self.appointments[appointment.appointment_id] = appointment
            self.show_page("Appointments")
            self.show_success(
                "Appointment booked. Select Save Progress to keep it."
            )
        except (ValueError, TypeError) as error:
            self.show_error(error)

    def select_appointment(self, _event=None):
        selection = self.appointment_table.selection()
        if not selection:
            return
        appointment_id = self.appointment_table.item(
            selection[0], "values"
        )[0]
        appointment = self.appointments.get(appointment_id)
        if appointment is None:
            return

        self.selected_appointment_id = appointment_id
        self.appt_id.configure(state="normal")
        self.appt_id.delete(0, "end")
        self.appt_id.insert(0, appointment_id)
        self.appt_id.configure(state="disabled")

        for choices, menu, identifier in (
            (self.appt_patient_choices, self.appt_patient, appointment.patient_id),
            (self.appt_doctor_choices, self.appt_doctor, appointment.doctor_id)
        ):
            label = next(
                (label for label, saved_id in choices.items()
                 if saved_id == identifier), None
            )
            if label:
                menu.set(label)

        date_text, time_text = self.split_appointment_time(
            appointment.date_time
        )
        for field, value in (
            (self.appt_date, date_text), (self.appt_time, time_text)
        ):
            field.delete(0, "end")
            field.insert(0, value)
        self.appt_status.set(appointment.status)
        self.appt_summary.delete("1.0", "end")
        self.appt_summary.insert("1.0", appointment.summary)

    def update_appointment(self):
        try:
            if self.selected_appointment_id is None:
                raise ValueError(
                    "Select an appointment from the directory to edit."
                )
            appointment = self.appointment_values(
                editing_id=self.selected_appointment_id
            )
            if appointment.appointment_id != self.selected_appointment_id:
                raise ValueError("The appointment ID cannot be changed.")
            self.appointments[appointment.appointment_id] = appointment
            self.show_page("Appointments")
            self.show_success(
                "Appointment updated. Select Save Progress to keep it."
            )
        except (ValueError, TypeError) as error:
            self.show_error(error)

    def clear_appointment(self):
        self.selected_appointment_id = None
        self.appt_id.configure(state="normal")
        for field in (self.appt_id, self.appt_date, self.appt_time):
            field.delete(0, "end")
        self.appt_patient.set("Choose a patient")
        self.appt_doctor.set("Choose a doctor")
        self.appt_status.set("Scheduled")
        self.appt_summary.delete("1.0", "end")
        for row in self.appointment_table.selection():
            self.appointment_table.selection_remove(row)

    def delete_appointment(self):
        if self.selected_appointment_id is None:
            self.show_error(ValueError(
                "Select an appointment from the directory to delete."
            ))
            return
        if not messagebox.askyesno(
            "Delete Appointment",
            "Delete the selected appointment? This cannot be undone after saving.",
            parent=self
        ):
            return
        del self.appointments[self.selected_appointment_id]
        self.show_page("Appointments")
        self.show_success("Appointment deleted from this session.")

 
    # Reconstruct real model objects from the data returned by storage.py.
    def restore_saved_data(self):
        for raw in self.saved_data.get("nurses", []):
            nurse = Nurse(
                raw["person_id"], raw["name"], raw["phone"],
                raw["email"], raw["department"]
            )
            self.nurses[nurse.person_id] = nurse

        for raw in self.saved_data.get("doctors", []):
            doctor = Doctor(
                raw["person_id"], raw["name"], raw["phone"],
                raw["email"], raw["specialty"], raw.get("schedule", [])
            )
            self.doctors[doctor.person_id] = doctor

        for raw in self.saved_data.get("doctors", []):
            doctor = self.doctors[raw["person_id"]]
            for nurse_id in raw.get("nurse_ids", []):
                nurse = self.nurses.get(nurse_id)
                if nurse is not None:
                    doctor.assign_nurse(nurse)

        for raw in self.saved_data.get("patients", []):
            record = MedicalRecord()
            medical = raw.get("medical_record") or {}
            for diagnosis in medical.get("diagnoses", []):
                record.add_diagnosis(diagnosis)
            for prescription in medical.get("prescriptions", []):
                record.add_prescription(
                    prescription["medication_name"],
                    prescription["dosage"],
                    int(prescription["refills"])
                )
            patient = Patient(
                raw["person_id"], raw["name"], raw["phone"],
                raw["email"], raw["dob"], record
            )
            self.patients[patient.person_id] = patient

        for raw in self.saved_data.get("appointments", []):
            appointment = Appointment(
                raw["appointment_id"], raw["patient_id"],
                raw["doctor_id"], raw["date_time"],
                raw.get("status", "Scheduled"), raw.get("summary", "")
            )
            self.appointments[appointment.appointment_id] = appointment

    def save_progress(self):
        """Save all clinic data and verify the JSON file was written."""
        if self.storage_error:
            messagebox.showerror(
                "Unable to Save",
                "Saved information could not be loaded when ClinicCare "
                "started. Please repair or back up the JSON file before "
                "saving.\n\n" + self.storage_error,
                parent=self
            )
            return False

        try:
            # Preserve administrator records owned by other modules.
            data = dict(self.saved_data)
            data.update({
                "patients": [
                    patient.to_dict() for patient in self.patients.values()
                ],
                "doctors": [
                    doctor.to_dict() for doctor in self.doctors.values()
                ],
                "nurses": [
                    nurse.to_dict() for nurse in self.nurses.values()
                ],
                "appointments": [
                    appointment.to_dict()
                    for appointment in self.appointments.values()
                ]
            })

            save_data(data)

            # Older storage.py versions only print errors. Verify the file
            # so the GUI never claims a failed save was successful.
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                saved = json.load(file)
            if saved != data:
                raise OSError("The JSON file does not match the current data.")

            self.saved_data = data
            self.show_success("Your clinic information has been saved.")
            return True
        except (OSError, ValueError, TypeError, KeyError) as error:
            messagebox.showerror(
                "Unable to Save",
                f"Your information could not be saved.\n\n{error}",
                parent=self
            )
            return False

    def on_close(self):
        """Ask whether to save before exiting the application."""
        choice = messagebox.askyesnocancel(
            "Exit ClinicCare",
            "Would you like to save your changes before exiting?\n\n"
            "Yes - Save and exit\n"
            "No - Exit without saving\n"
            "Cancel - Continue using ClinicCare",
            parent=self
        )
        if choice is None:
            return
        if choice and not self.save_progress():
            return
        self.destroy()


