"""
Daily Fish Tank Checklist Manager
---------------------------------
This program helps a user perform and save daily checks for one or more fish tanks.

Main features:
- Supports multiple fish tanks
- Uses a menu
- Validates user input
- Checks temperature ranges
- Flags tanks that may need attention
- Saves tank information and checklist history to files
- Allows the user to review previous checklist records

Created with assistance from OpenAI ChatGPT.
"""

from datetime import datetime
import csv
import os


# File used to save the names and temperature ranges for each tank.
TANK_FILE = "fish_tanks.csv"

# File used to save completed daily checklist records.
HISTORY_FILE = "fish_tank_history.csv"


def print_header(title):
    """Display a formatted heading to make the program easier to read."""
    print("\n" + "=" * 55)
    print(title.center(55))
    print("=" * 55)


def get_valid_integer(prompt, minimum, maximum):
    """
    Ask the user for a whole number within a required range.

    The function keeps asking until the user enters a valid integer.
    """
    while True:
        try:
            value = int(input(prompt))

            if value < minimum or value > maximum:
                print(f"Please enter a number from {minimum} to {maximum}.")
            else:
                return value

        except ValueError:
            print("Invalid entry. Please enter a whole number.")


def get_valid_float(prompt, minimum, maximum):
    """
    Ask the user for a decimal or whole number within a required range.

    This is used for aquarium temperatures.
    """
    while True:
        try:
            value = float(input(prompt))

            if value < minimum or value > maximum:
                print(f"Please enter a value from {minimum} to {maximum}.")
            else:
                return value

        except ValueError:
            print("Invalid entry. Please enter a number.")


def get_yes_no(prompt):
    """
    Ask a yes-or-no question.

    Accepted answers include:
    y, yes, n, and no
    """
    while True:
        answer = input(prompt).strip().lower()

        if answer in ("y", "yes"):
            return "Yes"

        if answer in ("n", "no"):
            return "No"

        print("Invalid entry. Please type yes or no.")


def get_nonempty_text(prompt):
    """Require the user to enter text instead of leaving an answer blank."""
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("This entry cannot be blank.")


def load_tanks():
    """
    Load saved fish tank information from the tank file.

    Each tank is stored as a dictionary containing:
    - name
    - minimum temperature
    - maximum temperature
    """
    tanks = []

    if not os.path.exists(TANK_FILE):
        return tanks

    try:
        with open(TANK_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                tanks.append(
                    {
                        "name": row["Tank Name"],
                        "minimum_temperature": float(row["Minimum Temperature"]),
                        "maximum_temperature": float(row["Maximum Temperature"]),
                    }
                )

    except (OSError, ValueError, KeyError) as error:
        print(f"Warning: The tank file could not be read correctly: {error}")

    return tanks


def save_tanks(tanks):
    """Save all fish tank names and temperature ranges to a CSV file."""
    try:
        with open(TANK_FILE, "w", newline="", encoding="utf-8") as file:
            fieldnames = [
                "Tank Name",
                "Minimum Temperature",
                "Maximum Temperature",
            ]

            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()

            for tank in tanks:
                writer.writerow(
                    {
                        "Tank Name": tank["name"],
                        "Minimum Temperature": tank["minimum_temperature"],
                        "Maximum Temperature": tank["maximum_temperature"],
                    }
                )

    except OSError as error:
        print(f"Error: Tank information could not be saved: {error}")


def create_tank(tanks):
    """
    Ask the user for a new tank's information and add it to the tank list.

    The temperature range is customized for each tank because different
    aquarium types may require different temperatures.
    """
    print_header("ADD A FISH TANK")

    tank_name = get_nonempty_text("Enter the tank name: ")

    # Prevent duplicate tank names.
    for tank in tanks:
        if tank["name"].lower() == tank_name.lower():
            print("A tank with that name already exists.")
            return

    minimum_temperature = get_valid_float(
        "Enter the minimum safe temperature (50-95°F): ",
        50,
        95,
    )

    maximum_temperature = get_valid_float(
        f"Enter the maximum safe temperature ({minimum_temperature}-100°F): ",
        minimum_temperature,
        100,
    )

    tanks.append(
        {
            "name": tank_name,
            "minimum_temperature": minimum_temperature,
            "maximum_temperature": maximum_temperature,
        }
    )

    save_tanks(tanks)
    print(f"\n{tank_name} was added successfully.")


def first_time_setup(tanks):
    """
    Run when no saved tanks exist.

    The user chooses how many tanks they have and enters information for each.
    """
    print_header("FIRST-TIME FISH TANK SETUP")

    print("No saved fish tanks were found.")
    number_of_tanks = get_valid_integer(
        "How many fish tanks would you like to add? (1-20): ",
        1,
        20,
    )

    for tank_number in range(1, number_of_tanks + 1):
        print(f"\nSetting up tank {tank_number} of {number_of_tanks}")
        create_tank(tanks)


def select_tank(tanks):
    """
    Display all tanks and allow the user to select one.

    Returns the selected tank dictionary.
    """
    if not tanks:
        print("No tanks are currently saved.")
        return None

    print_header("SELECT A FISH TANK")

    for index, tank in enumerate(tanks, start=1):
        print(
            f"{index}. {tank['name']} "
            f"({tank['minimum_temperature']:.1f}°F - "
            f"{tank['maximum_temperature']:.1f}°F)"
        )

    choice = get_valid_integer(
        f"Choose a tank (1-{len(tanks)}): ",
        1,
        len(tanks),
    )

    return tanks[choice - 1]


def determine_attention_items(answers, temperature, tank):
    """
    Review checklist answers and create a list of possible problems.

    An empty list means no problems were found.
    """
    attention_items = []

    # Each check below identifies an answer that may require action.
    if answers["Fish Fed"] == "No":
        attention_items.append("Fish have not been fed")

    if answers["All Fish Accounted For"] == "No":
        attention_items.append("One or more fish may be missing")

    if answers["Fish Healthy"] == "No":
        attention_items.append("Fish may appear unhealthy")

    if answers["Coral Healthy"] == "No":
        attention_items.append("Coral may appear unhealthy")

    if answers["Water Clear"] == "No":
        attention_items.append("Water is not clear")

    if answers["Filter Running"] == "No":
        attention_items.append("Filter may not be running")

    if answers["Heater Working"] == "No":
        attention_items.append("Heater may not be working")

    if answers["Glass Scraped"] == "No":
        attention_items.append("Glass has not been scraped or cleaned")

    if answers["Water Change Needed"] == "Yes":
        attention_items.append("A water change may be needed")

    if temperature < tank["minimum_temperature"]:
        attention_items.append("Water temperature is below the safe range")

    if temperature > tank["maximum_temperature"]:
        attention_items.append("Water temperature is above the safe range")

    return attention_items


def save_checklist_record(record):
    """
    Add one completed checklist record to the history CSV file.

    The program writes the header only when the file is new or empty.
    """
    file_exists = os.path.exists(HISTORY_FILE)
    file_is_empty = not file_exists or os.path.getsize(HISTORY_FILE) == 0

    fieldnames = [
        "Date and Time",
        "Tank Name",
        "Fish Fed",
        "All Fish Accounted For",
        "Fish Healthy",
        "Coral Healthy",
        "Water Clear",
        "Filter Running",
        "Heater Working",
        "Temperature",
        "Safe Temperature Range",
        "Glass Scraped",
        "Water Change Needed",
        "Observations",
        "Overall Status",
        "Attention Items",
    ]

    try:
        with open(HISTORY_FILE, "a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)

            if file_is_empty:
                writer.writeheader()

            writer.writerow(record)

        print("\nChecklist saved successfully.")

    except OSError as error:
        print(f"Error: The checklist could not be saved: {error}")


def complete_checklist_for_tank(tank):
    """Ask all daily checklist questions for one selected fish tank."""
    print_header(f"DAILY CHECKLIST: {tank['name'].upper()}")

    answers = {}

    # Store each yes-or-no response in a dictionary.
    answers["Fish Fed"] = get_yes_no("Were the fish fed? (yes/no): ")
    answers["All Fish Accounted For"] = get_yes_no(
        "Are all fish accounted for? (yes/no): "
    )
    answers["Fish Healthy"] = get_yes_no(
        "Do the fish appear healthy? (yes/no): "
    )
    answers["Coral Healthy"] = get_yes_no(
        "Do the corals appear healthy? (yes/no): "
    )
    answers["Water Clear"] = get_yes_no(
        "Is the water clear? (yes/no): "
    )
    answers["Filter Running"] = get_yes_no(
        "Is the filter running properly? (yes/no): "
    )
    answers["Heater Working"] = get_yes_no(
        "Is the heater working? (yes/no): "
    )

    # Aquarium temperatures are limited to a broad realistic range.
    temperature = get_valid_float(
        "Enter the current water temperature (40-110°F): ",
        40,
        110,
    )

    answers["Glass Scraped"] = get_yes_no(
        "Was the glass scraped or cleaned? (yes/no): "
    )
    answers["Water Change Needed"] = get_yes_no(
        "Is a water change needed? (yes/no): "
    )

    observations = input(
        "Enter any additional problems or observations, or press Enter for none: "
    ).strip()

    if not observations:
        observations = "None"

    attention_items = determine_attention_items(
        answers,
        temperature,
        tank,
    )

    if attention_items:
        overall_status = "Needs Attention"
        attention_text = "; ".join(attention_items)
    else:
        overall_status = "All Checks Good"
        attention_text = "None"

    # Build one complete record to save to the history file.
    record = {
        "Date and Time": datetime.now().strftime("%Y-%m-%d %I:%M %p"),
        "Tank Name": tank["name"],
        "Fish Fed": answers["Fish Fed"],
        "All Fish Accounted For": answers["All Fish Accounted For"],
        "Fish Healthy": answers["Fish Healthy"],
        "Coral Healthy": answers["Coral Healthy"],
        "Water Clear": answers["Water Clear"],
        "Filter Running": answers["Filter Running"],
        "Heater Working": answers["Heater Working"],
        "Temperature": f"{temperature:.1f}",
        "Safe Temperature Range": (
            f"{tank['minimum_temperature']:.1f}-"
            f"{tank['maximum_temperature']:.1f}°F"
        ),
        "Glass Scraped": answers["Glass Scraped"],
        "Water Change Needed": answers["Water Change Needed"],
        "Observations": observations,
        "Overall Status": overall_status,
        "Attention Items": attention_text,
    }

    save_checklist_record(record)

    print_header("CHECKLIST RESULTS")
    print(f"Tank: {tank['name']}")
    print(f"Status: {overall_status}")

    if attention_items:
        print("\nItems that may need attention:")

        for item in attention_items:
            print(f"- {item}")
    else:
        print("No problems were found during this checklist.")


def complete_daily_checklist(tanks):
    """
    Allow the user to check one tank or every saved tank.

    This makes the program useful for users with multiple aquariums.
    """
    if not tanks:
        print("Please add a tank before completing a checklist.")
        return

    print_header("COMPLETE DAILY CHECKLIST")
    print("1. Check one tank")
    print("2. Check all tanks")
    print("3. Return to main menu")

    choice = get_valid_integer("Enter your choice: ", 1, 3)

    if choice == 1:
        tank = select_tank(tanks)

        if tank is not None:
            complete_checklist_for_tank(tank)

    elif choice == 2:
        for tank in tanks:
            complete_checklist_for_tank(tank)

    else:
        return


def view_history():
    """Display all previously saved checklist records."""
    print_header("CHECKLIST HISTORY")

    if not os.path.exists(HISTORY_FILE):
        print("No checklist history has been saved yet.")
        return

    try:
        with open(HISTORY_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            records_found = False

            for record in reader:
                records_found = True
                print(f"\nDate: {record['Date and Time']}")
                print(f"Tank: {record['Tank Name']}")
                print(f"Temperature: {record['Temperature']}°F")
                print(f"Status: {record['Overall Status']}")
                print(f"Attention Items: {record['Attention Items']}")
                print(f"Observations: {record['Observations']}")
                print("-" * 55)

            if not records_found:
                print("The checklist history file is empty.")

    except (OSError, KeyError) as error:
        print(f"Error: Checklist history could not be read: {error}")


def view_tanks_needing_attention():
    """
    Display saved checklist records that were marked as needing attention.
    """
    print_header("TANKS NEEDING ATTENTION")

    if not os.path.exists(HISTORY_FILE):
        print("No checklist history has been saved yet.")
        return

    try:
        with open(HISTORY_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            problem_records = []

            for record in reader:
                if record["Overall Status"] == "Needs Attention":
                    problem_records.append(record)

            if not problem_records:
                print("No saved checklist records currently show problems.")
                return

            for record in problem_records:
                print(f"\nDate: {record['Date and Time']}")
                print(f"Tank: {record['Tank Name']}")
                print(f"Problems: {record['Attention Items']}")
                print(f"Observations: {record['Observations']}")
                print("-" * 55)

    except (OSError, KeyError) as error:
        print(f"Error: Attention records could not be read: {error}")


def view_saved_tanks(tanks):
    """Display every saved tank and its acceptable temperature range."""
    print_header("SAVED FISH TANKS")

    if not tanks:
        print("No tanks are currently saved.")
        return

    for index, tank in enumerate(tanks, start=1):
        print(
            f"{index}. {tank['name']} | Safe temperature: "
            f"{tank['minimum_temperature']:.1f}°F to "
            f"{tank['maximum_temperature']:.1f}°F"
        )


def delete_tank(tanks):
    """Allow the user to remove a saved tank."""
    if not tanks:
        print("No tanks are currently saved.")
        return

    tank = select_tank(tanks)

    if tank is None:
        return

    confirmation = get_yes_no(
        f"Are you sure you want to delete {tank['name']}? (yes/no): "
    )

    if confirmation == "Yes":
        tanks.remove(tank)
        save_tanks(tanks)
        print(f"{tank['name']} was deleted.")
    else:
        print("The tank was not deleted.")


def display_menu():
    """Display the main program menu."""
    print_header("DAILY FISH TANK CHECKLIST")
    print("1. Complete today's checklist")
    print("2. View checklist history")
    print("3. View tanks needing attention")
    print("4. Add another fish tank")
    print("5. View saved fish tanks")
    print("6. Delete a fish tank")
    print("7. Exit")


def main():
    """
    Control the overall flow of the application.

    The program continues showing the menu until the user chooses Exit.
    """
    tanks = load_tanks()

    # If there are no saved tanks, perform the first-time setup.
    if not tanks:
        first_time_setup(tanks)

    while True:
        display_menu()
        menu_choice = get_valid_integer("Enter your menu choice (1-7): ", 1, 7)

        if menu_choice == 1:
            complete_daily_checklist(tanks)

        elif menu_choice == 2:
            view_history()

        elif menu_choice == 3:
            view_tanks_needing_attention()

        elif menu_choice == 4:
            create_tank(tanks)

        elif menu_choice == 5:
            view_saved_tanks(tanks)

        elif menu_choice == 6:
            delete_tank(tanks)

        elif menu_choice == 7:
            print("\nThank you for using the Fish Tank Checklist Manager.")
            print("Your saved information will be available next time.")
            break


# This check starts the program only when this file is run directly.
if __name__ == "__main__":
    main()
