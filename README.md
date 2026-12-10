# Medical Clinic Appointment System (ClinicCare)

ClinicCare is a desktop application developed as part of a group project for MIS 6382 at the University of Texas at Dallas, using Python, CustomTkinter, object-oriented programming (OOP), and JSON data storage to manage patients, clinic staff, medical records, and appointments.

## Requirements

- Python 3.10 or newer (recommended)
- CustomTkinter
- Tkinter

## Installation and Setup

### 1. Download the Project

Download or clone this GitHub repository.

Make sure all the following files are located in the same folder:

```text
Medical-Clinic-App/
├── gui.py
├── models.py
├── storage.py
├── testGUI.py
├── clinicData.json
└── README.md
```

### 2. Install CustomTkinter

Open Terminal or Command Prompt, navigate to the project folder, and run:

```bash
pip install customtkinter
```

For macOS users, if necessary, run:

```bash
python3 -m pip install customtkinter
```

### 3. Launch the Application

Run the following command:

```bash
python testGUI.py
```

For macOS users, if necessary, run:

```bash
python3 testGUI.py
```

The ClinicCare application window should open.

## How to Use

- **Dashboard:** View an overview of registered patients, doctors, and nurses.
- **Patients:** Register, update, and delete patient information.
- **Doctors & Nurses:** Register and update healthcare staff and manage nurse assignments.
- **Medical Records:** Add, update, and remove diagnoses and prescriptions.
- **Appointments:** Book, update, and delete patient appointments.
- **Save Progress:** Save all changes to the JSON file before closing the application.

## Technologies Used

- Python
- CustomTkinter
- Tkinter
- JSON
- Object-Oriented Programming (OOP)
- Unified Modeling Language (UML)

## Object-Oriented Programming Concepts

The application demonstrates the practical use of:

- Classes and Objects
- Inheritance
- Multiple Inheritance
- Encapsulation
- Aggregation
- Composition
- Association
- Exception Handling
- Data Validation
- File Handling

## Project File Structure

| File | Description |
| --- | --- |
| `gui.py` | Contains the graphical user interface and user interactions. |
| `models.py` | Defines the system classes, attributes, methods, and validation logic. |
| `storage.py` | Handles loading and saving data using JSON. |
| `testGUI.py` | Serves as the main entry point for launching the application. |
| `clinicData.json` | Stores patients, clinic staff, medical records, and appointments. |

## Project Outcome

The final outcome of this group project was a functional desktop application that brings several clinic management activities together in one interface. The project demonstrates how object-oriented programming, graphical user interface design, exception handling, and persistent data storage can be combined to develop a practical software application.

## Notes

- This application was developed for educational purposes as part of a university group project.
- The JSON file contains sample data for demonstration and testing purposes.
- If the JSON file is missing, the application attempts to create a new one automatically.
- Remember to save your progress before closing the application.
- This application is not intended for use in real healthcare environments.

## Academic Information

- **University:** The University of Texas at Dallas
- **Course:** MIS 6382
- **Semester:** Fall 2026
- **Project Type:** Academic Group Project
