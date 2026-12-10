import json
import os
# Purpose: Handle the storage of clinic data in a JSON file, providing functions to load and save data while managing potential errors such as file not found or corrupted data.
DATA_FILE = "clinicData.json"

# Load data from the JSON file or create a new one if it doesn't exist
def load_data():
    default_data = {
        "patients": [],
        "doctors": [],
        "nurses": [],
        "administrators": [],
        "nurse_administrators": [],
        "appointments": []
    }

    # Check if the data file exists; if not, create it with default data
    if not os.path.exists(DATA_FILE):
        print(f"{DATA_FILE} not found. Making new storage file.")
        save_data(default_data)
        return default_data

    # Attempt to load data from the existing JSON file
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
            print(f"Successfully loaded data from {DATA_FILE}")
            return data

    # Handle exceptions for file not found or JSON decoding errors
    except FileNotFoundError:
        print(f"Error: The file {DATA_FILE} was not found. Creating empty data structure.")
        return default_data

    # Handle JSON decoding errors, which may indicate a corrupted file
    except json.JSONDecodeError:
        print(f"Error: {DATA_FILE} is corrupted. Resetting data.")
        return default_data

# Save data to the JSON file
def save_data(data_dict):
    # Attempt to write the provided data dictionary to the JSON file, handling any I/O errors that may occur
    try:
        with open(DATA_FILE, "w") as file:
            json.dump(data_dict, file, indent=4)
        print (f"Data saved to {DATA_FILE}")
    # Handle I/O errors that may occur during the file writing process
    except IOError as e:
        print(f"Error: Failed to write data to file due to {e}")

load_data()
