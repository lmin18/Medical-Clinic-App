
# Purpose: This script serves as the entry point for the Medical Clinic Application, initializing and running the graphical user interface (GUI) for managing clinic data such as patients, prescriptions, and appointments.
from gui import ClinicGUI
if __name__ == "__main__":
    app = ClinicGUI()
    app.mainloop()
