from datetime import datetime

# --------------------------------------------------------------------------
# CONFIGURATION
# --------------------------------------------------------------------------
TOTAL_SLOTS = 10   # Change this number to configure total parking capacity


parking_slots = {slot: None for slot in range(1, TOTAL_SLOTS + 1)}

# waiting_queue: list of dicts, in FIFO order
#   {"vehicle_number": str, "waiting_since": datetime}
waiting_queue = []

# statistics counters
total_entered = 0     # total vehicles that ever entered a slot
total_exited = 0      # total vehicles that ever exited


# --------------------------------------------------------------------------
# UTILITY / HELPER FUNCTIONS
# --------------------------------------------------------------------------
def print_header(title):
    """Print a professional-looking section header."""
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def print_separator():
    print("-" * 60)


def format_time(dt):
    """Format a datetime object as a readable string."""
    return dt.strftime("%Y-%m-%d %I:%M:%S %p")


def get_duration_string(start_time, end_time):
    """Return a human-readable duration string (H, M, S) between two datetimes."""
    delta = end_time - start_time
    total_seconds = int(delta.total_seconds())

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return f"{hours} Hours {minutes} Minutes {seconds} Seconds"


def is_vehicle_number_valid(vehicle_number):
    """Basic validation: non-empty after stripping whitespace."""
    return bool(vehicle_number and vehicle_number.strip())


def find_vehicle_slot(vehicle_number):
    """Search occupied slots for a vehicle number. Return slot number or None."""
    for slot, info in parking_slots.items():
        if info is not None and info["vehicle_number"].upper() == vehicle_number.upper():
            return slot
    return None


def is_vehicle_in_queue(vehicle_number):
    """Check if a vehicle number already exists in the waiting queue."""
    for entry in waiting_queue:
        if entry["vehicle_number"].upper() == vehicle_number.upper():
            return True
    return False


def vehicle_already_exists(vehicle_number):
    """Check duplicates across both parked vehicles and waiting queue."""
    return find_vehicle_slot(vehicle_number) is not None or is_vehicle_in_queue(vehicle_number)


def get_lowest_available_slot():
    """Return the lowest-numbered empty slot, or None if parking is full."""
    for slot in sorted(parking_slots.keys()):
        if parking_slots[slot] is None:
            return slot
    return None


def get_occupied_count():
    return sum(1 for info in parking_slots.values() if info is not None)


def get_available_count():
    return TOTAL_SLOTS - get_occupied_count()


# --------------------------------------------------------------------------
# CORE FEATURE FUNCTIONS
# --------------------------------------------------------------------------
def vehicle_entry():
    """Handle a new vehicle entering the parking lot."""
    global total_entered

    print_header("VEHICLE ENTRY")
    vehicle_number = input("Enter Vehicle Number (e.g. BA 12 PA 1234): ").strip().upper()

    if not is_vehicle_number_valid(vehicle_number):
        print("\n[ERROR] Vehicle number cannot be empty. Please try again.")
        return

    if vehicle_already_exists(vehicle_number):
        print(f"\n[ERROR] Vehicle '{vehicle_number}' is already parked or waiting.")
        print("Duplicate entries are not allowed.")
        return

    slot = get_lowest_available_slot()

    if slot is not None:
        # Assign the slot immediately
        entry_time = datetime.now()
        parking_slots[slot] = {
            "vehicle_number": vehicle_number,
            "entry_time": entry_time
        }
        total_entered += 1

        print("\n[SUCCESS] Vehicle Entered Successfully")
        print_separator()
        print(f"{'Vehicle Number':<20}: {vehicle_number}")
        print(f"{'Assigned Slot':<20}: {slot}")
        print(f"{'Entry Time':<20}: {format_time(entry_time)}")
        print(f"{'Remaining Slots':<20}: {get_available_count()}")
        print_separator()
    else:
        # Parking is full
        print("\n[NOTICE] Parking Full!")
        choice = input("Would you like to wait?\n  1. Yes\n  2. No\nEnter choice (1/2): ").strip()

        if choice == "1":
            waiting_queue.append({
                "vehicle_number": vehicle_number,
                "waiting_since": datetime.now()
            })
            position = len(waiting_queue)
            print(f"\n[SUCCESS] Vehicle '{vehicle_number}' added to waiting queue.")
            print(f"Queue Position: {position}")
        elif choice == "2":
            print("\n[CANCELLED] Entry cancelled. Thank you!")
        else:
            print("\n[ERROR] Invalid choice. Entry cancelled.")


def move_from_queue_to_slot(slot):
    """Move the first waiting vehicle (if any) into a newly freed slot."""
    if waiting_queue:
        next_vehicle = waiting_queue.pop(0)
        entry_time = datetime.now()
        parking_slots[slot] = {
            "vehicle_number": next_vehicle["vehicle_number"],
            "entry_time": entry_time
        }
        global total_entered
        total_entered += 1

        print("\n[INFO] Vehicle moved from waiting queue to parking.")
        print_separator()
        print(f"{'Vehicle Number':<20}: {next_vehicle['vehicle_number']}")
        print(f"{'Assigned Slot':<20}: {slot}")
        print(f"{'Entry Time':<20}: {format_time(entry_time)}")
        print_separator()


def vehicle_exit():
    """Handle a vehicle exiting the parking lot."""
    global total_exited

    print_header("VEHICLE EXIT")
    vehicle_number = input("Enter Vehicle Number: ").strip().upper()

    if not is_vehicle_number_valid(vehicle_number):
        print("\n[ERROR] Vehicle number cannot be empty. Please try again.")
        return

    slot = find_vehicle_slot(vehicle_number)

    if slot is None:
        print(f"\n[ERROR] Vehicle '{vehicle_number}' not found in the parking lot.")
        return

    info = parking_slots[slot]
    entry_time = info["entry_time"]
    exit_time = datetime.now()
    duration_str = get_duration_string(entry_time, exit_time)

    # Free the slot
    parking_slots[slot] = None
    total_exited += 1

    print("\n[SUCCESS] Vehicle Exited Successfully")
    print_separator()
    print(f"{'Vehicle Number':<20}: {vehicle_number}")
    print(f"{'Assigned Slot':<20}: {slot}")
    print(f"{'Entry Time':<20}: {format_time(entry_time)}")
    print(f"{'Exit Time':<20}: {format_time(exit_time)}")
    print(f"{'Total Parking Time':<20}: {duration_str}")
    print_separator()

    # Automatically move next waiting vehicle into the freed slot
    move_from_queue_to_slot(slot)


def parking_status():
    """Display a table of all parking slots and their current status."""
    print_header("PARKING STATUS")
    header = f"{'Slot':<6}{'Vehicle Number':<20}{'Entry Time':<24}{'Current Duration':<32}{'Status':<10}"
    print(header)
    print("-" * len(header))

    now = datetime.now()
    for slot in sorted(parking_slots.keys()):
        info = parking_slots[slot]
        if info is None:
            print(f"{slot:<6}{'---':<20}{'---':<24}{'---':<32}{'EMPTY':<10}")
        else:
            duration = get_duration_string(info["entry_time"], now)
            print(f"{slot:<6}{info['vehicle_number']:<20}{format_time(info['entry_time']):<24}{duration:<32}{'OCCUPIED':<10}")

    print("-" * len(header))
    print(f"Occupied: {get_occupied_count()} / {TOTAL_SLOTS}   Available: {get_available_count()}")


def waiting_queue_status():
    """Display the current waiting queue."""
    print_header("WAITING QUEUE STATUS")

    if not waiting_queue:
        print("No vehicles are currently waiting.")
        return

    print(f"{'Position':<10}{'Vehicle Number':<20}{'Waiting Since':<24}")
    print_separator()

    now = datetime.now()
    for index, entry in enumerate(waiting_queue, start=1):
        waited = get_duration_string(entry["waiting_since"], now)
        print(f"{index:<10}{entry['vehicle_number']:<20}{format_time(entry['waiting_since']):<24}")
        print(f"{'':<10}{'Waited so far: ' + waited:<44}")

    print_separator()
    print(f"Total Vehicles Waiting: {len(waiting_queue)}")


def show_statistics():
    """Display overall statistics of the parking system."""
    print_header("PARKING STATISTICS")

    occupied = get_occupied_count()
    available = get_available_count()
    utilization = (occupied / TOTAL_SLOTS) * 100 if TOTAL_SLOTS > 0 else 0

    print(f"{'Total Slots':<30}: {TOTAL_SLOTS}")
    print(f"{'Occupied Slots':<30}: {occupied}")
    print(f"{'Available Slots':<30}: {available}")
    print(f"{'Vehicles Waiting':<30}: {len(waiting_queue)}")
    print(f"{'Total Vehicles Entered':<30}: {total_entered}")
    print(f"{'Total Vehicles Exited':<30}: {total_exited}")
    print(f"{'Current Parking Utilization':<30}: {utilization:.2f}%")
    print_separator()


def exit_program():
    """Display final statistics and exit the program."""
    print_header("FINAL REPORT - THANK YOU FOR USING SMART PARKING SYSTEM")
    show_statistics()
    print("\nExiting Smart Parking Management System... Goodbye!\n")


# --------------------------------------------------------------------------
# MENU / MAIN PROGRAM LOOP
# --------------------------------------------------------------------------
def print_menu():
    print("\n" + "=" * 35)
    print("SMART PARKING MANAGEMENT SYSTEM")
    print("=" * 35)
    print("1. Vehicle Entry")
    print("2. Vehicle Exit")
    print("3. Parking Status")
    print("4. Waiting Queue")
    print("5. Statistics")
    print("6. Exit")
    print("=" * 35)


def main():
    """Main program loop."""
    print_header("WELCOME TO SMART PARKING MANAGEMENT SYSTEM")
    print(f"Total Parking Capacity: {TOTAL_SLOTS} slots")

    while True:
        print_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            vehicle_entry()
        elif choice == "2":
            vehicle_exit()
        elif choice == "3":
            parking_status()
        elif choice == "4":
            waiting_queue_status()
        elif choice == "5":
            show_statistics()
        elif choice == "6":
            exit_program()
            break
        else:
            print("\n[ERROR] Invalid choice. Please enter a number between 1 and 6.")


# --------------------------------------------------------------------------
# PROGRAM ENTRY POINT
# --------------------------------------------------------------------------
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Program interrupted by user (Ctrl+C).")
        exit_program()
    except Exception as error:
        print(f"\n[FATAL ERROR] An unexpected error occurred: {error}")
        print("The program will now close.")
#!/usr/bin/env python3
"""
Smart Parking Management System Simulation
--------------------------------------------
A console-based simulation of a smart parking lot.
Uses only the Python Standard Library (no GUI, no database, no external packages).

Run with:
    python3 smart_parking.py
"""

from datetime import datetime

# --------------------------------------------------------------------------
# CONFIGURATION
# --------------------------------------------------------------------------
TOTAL_SLOTS = 10   # Change this number to configure total parking capacity


# --------------------------------------------------------------------------
# GLOBAL DATA STRUCTURES
# --------------------------------------------------------------------------
# parking_slots: maps slot_number -> vehicle info dict, or None if empty
#   vehicle info dict = {"vehicle_number": str, "entry_time": datetime}
parking_slots = {slot: None for slot in range(1, TOTAL_SLOTS + 1)}

# waiting_queue: list of dicts, in FIFO order
#   {"vehicle_number": str, "waiting_since": datetime}
waiting_queue = []

# statistics counters
total_entered = 0     # total vehicles that ever entered a slot
total_exited = 0      # total vehicles that ever exited


# --------------------------------------------------------------------------
# UTILITY / HELPER FUNCTIONS
# --------------------------------------------------------------------------
def print_header(title):
    """Print a professional-looking section header."""
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def print_separator():
    print("-" * 60)


def format_time(dt):
    """Format a datetime object as a readable string."""
    return dt.strftime("%Y-%m-%d %I:%M:%S %p")


def get_duration_string(start_time, end_time):
    """Return a human-readable duration string (H, M, S) between two datetimes."""
    delta = end_time - start_time
    total_seconds = int(delta.total_seconds())

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return f"{hours} Hours {minutes} Minutes {seconds} Seconds"


def is_vehicle_number_valid(vehicle_number):
    """Basic validation: non-empty after stripping whitespace."""
    return bool(vehicle_number and vehicle_number.strip())


def find_vehicle_slot(vehicle_number):
    """Search occupied slots for a vehicle number. Return slot number or None."""
    for slot, info in parking_slots.items():
        if info is not None and info["vehicle_number"].upper() == vehicle_number.upper():
            return slot
    return None


def is_vehicle_in_queue(vehicle_number):
    """Check if a vehicle number already exists in the waiting queue."""
    for entry in waiting_queue:
        if entry["vehicle_number"].upper() == vehicle_number.upper():
            return True
    return False


def vehicle_already_exists(vehicle_number):
    """Check duplicates across both parked vehicles and waiting queue."""
    return find_vehicle_slot(vehicle_number) is not None or is_vehicle_in_queue(vehicle_number)


def get_lowest_available_slot():
    """Return the lowest-numbered empty slot, or None if parking is full."""
    for slot in sorted(parking_slots.keys()):
        if parking_slots[slot] is None:
            return slot
    return None


def get_occupied_count():
    return sum(1 for info in parking_slots.values() if info is not None)


def get_available_count():
    return TOTAL_SLOTS - get_occupied_count()


# --------------------------------------------------------------------------
# CORE FEATURE FUNCTIONS
# --------------------------------------------------------------------------
def vehicle_entry():
    """Handle a new vehicle entering the parking lot."""
    global total_entered

    print_header("VEHICLE ENTRY")
    vehicle_number = input("Enter Vehicle Number (e.g. BA 12 PA 1234): ").strip().upper()

    if not is_vehicle_number_valid(vehicle_number):
        print("\n[ERROR] Vehicle number cannot be empty. Please try again.")
        return

    if vehicle_already_exists(vehicle_number):
        print(f"\n[ERROR] Vehicle '{vehicle_number}' is already parked or waiting.")
        print("Duplicate entries are not allowed.")
        return

    slot = get_lowest_available_slot()

    if slot is not None:
        # Assign the slot immediately
        entry_time = datetime.now()
        parking_slots[slot] = {
            "vehicle_number": vehicle_number,
            "entry_time": entry_time
        }
        total_entered += 1

        print("\n[SUCCESS] Vehicle Entered Successfully")
        print_separator()
        print(f"{'Vehicle Number':<20}: {vehicle_number}")
        print(f"{'Assigned Slot':<20}: {slot}")
        print(f"{'Entry Time':<20}: {format_time(entry_time)}")
        print(f"{'Remaining Slots':<20}: {get_available_count()}")
        print_separator()
    else:
        # Parking is full
        print("\n[NOTICE] Parking Full!")
        choice = input("Would you like to wait?\n  1. Yes\n  2. No\nEnter choice (1/2): ").strip()

        if choice == "1":
            waiting_queue.append({
                "vehicle_number": vehicle_number,
                "waiting_since": datetime.now()
            })
            position = len(waiting_queue)
            print(f"\n[SUCCESS] Vehicle '{vehicle_number}' added to waiting queue.")
            print(f"Queue Position: {position}")
        elif choice == "2":
            print("\n[CANCELLED] Entry cancelled. Thank you!")
        else:
            print("\n[ERROR] Invalid choice. Entry cancelled.")


def move_from_queue_to_slot(slot):
    """Move the first waiting vehicle (if any) into a newly freed slot."""
    if waiting_queue:
        next_vehicle = waiting_queue.pop(0)
        entry_time = datetime.now()
        parking_slots[slot] = {
            "vehicle_number": next_vehicle["vehicle_number"],
            "entry_time": entry_time
        }
        global total_entered
        total_entered += 1

        print("\n[INFO] Vehicle moved from waiting queue to parking.")
        print_separator()
        print(f"{'Vehicle Number':<20}: {next_vehicle['vehicle_number']}")
        print(f"{'Assigned Slot':<20}: {slot}")
        print(f"{'Entry Time':<20}: {format_time(entry_time)}")
        print_separator()


def vehicle_exit():
    """Handle a vehicle exiting the parking lot."""
    global total_exited

    print_header("VEHICLE EXIT")
    vehicle_number = input("Enter Vehicle Number: ").strip().upper()

    if not is_vehicle_number_valid(vehicle_number):
        print("\n[ERROR] Vehicle number cannot be empty. Please try again.")
        return

    slot = find_vehicle_slot(vehicle_number)

    if slot is None:
        print(f"\n[ERROR] Vehicle '{vehicle_number}' not found in the parking lot.")
        return

    info = parking_slots[slot]
    entry_time = info["entry_time"]
    exit_time = datetime.now()
    duration_str = get_duration_string(entry_time, exit_time)

    # Free the slot
    parking_slots[slot] = None
    total_exited += 1

    print("\n[SUCCESS] Vehicle Exited Successfully")
    print_separator()
    print(f"{'Vehicle Number':<20}: {vehicle_number}")
    print(f"{'Assigned Slot':<20}: {slot}")
    print(f"{'Entry Time':<20}: {format_time(entry_time)}")
    print(f"{'Exit Time':<20}: {format_time(exit_time)}")
    print(f"{'Total Parking Time':<20}: {duration_str}")
    print_separator()

    # Automatically move next waiting vehicle into the freed slot
    move_from_queue_to_slot(slot)


def parking_status():
    """Display a table of all parking slots and their current status."""
    print_header("PARKING STATUS")
    header = f"{'Slot':<6}{'Vehicle Number':<20}{'Entry Time':<24}{'Current Duration':<32}{'Status':<10}"
    print(header)
    print("-" * len(header))

    now = datetime.now()
    for slot in sorted(parking_slots.keys()):
        info = parking_slots[slot]
        if info is None:
            print(f"{slot:<6}{'---':<20}{'---':<24}{'---':<32}{'EMPTY':<10}")
        else:
            duration = get_duration_string(info["entry_time"], now)
            print(f"{slot:<6}{info['vehicle_number']:<20}{format_time(info['entry_time']):<24}{duration:<32}{'OCCUPIED':<10}")

    print("-" * len(header))
    print(f"Occupied: {get_occupied_count()} / {TOTAL_SLOTS}   Available: {get_available_count()}")


def waiting_queue_status():
    """Display the current waiting queue."""
    print_header("WAITING QUEUE STATUS")

    if not waiting_queue:
        print("No vehicles are currently waiting.")
        return

    print(f"{'Position':<10}{'Vehicle Number':<20}{'Waiting Since':<24}")
    print_separator()

    now = datetime.now()
    for index, entry in enumerate(waiting_queue, start=1):
        waited = get_duration_string(entry["waiting_since"], now)
        print(f"{index:<10}{entry['vehicle_number']:<20}{format_time(entry['waiting_since']):<24}")
        print(f"{'':<10}{'Waited so far: ' + waited:<44}")

    print_separator()
    print(f"Total Vehicles Waiting: {len(waiting_queue)}")


def show_statistics():
    """Display overall statistics of the parking system."""
    print_header("PARKING STATISTICS")

    occupied = get_occupied_count()
    available = get_available_count()
    utilization = (occupied / TOTAL_SLOTS) * 100 if TOTAL_SLOTS > 0 else 0

    print(f"{'Total Slots':<30}: {TOTAL_SLOTS}")
    print(f"{'Occupied Slots':<30}: {occupied}")
    print(f"{'Available Slots':<30}: {available}")
    print(f"{'Vehicles Waiting':<30}: {len(waiting_queue)}")
    print(f"{'Total Vehicles Entered':<30}: {total_entered}")
    print(f"{'Total Vehicles Exited':<30}: {total_exited}")
    print(f"{'Current Parking Utilization':<30}: {utilization:.2f}%")
    print_separator()


def exit_program():
    """Display final statistics and exit the program."""
    print_header("FINAL REPORT - THANK YOU FOR USING SMART PARKING SYSTEM")
    show_statistics()
    print("\nExiting Smart Parking Management System... Goodbye!\n")


# --------------------------------------------------------------------------
# MENU / MAIN PROGRAM LOOP
# --------------------------------------------------------------------------
def print_menu():
    print("\n" + "=" * 35)
    print("SMART PARKING MANAGEMENT SYSTEM")
    print("=" * 35)
    print("1. Vehicle Entry")
    print("2. Vehicle Exit")
    print("3. Parking Status")
    print("4. Waiting Queue")
    print("5. Statistics")
    print("6. Exit")
    print("=" * 35)


def main():
    """Main program loop."""
    print_header("WELCOME TO SMART PARKING MANAGEMENT SYSTEM")
    print(f"Total Parking Capacity: {TOTAL_SLOTS} slots")

    while True:
        print_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            vehicle_entry()
        elif choice == "2":
            vehicle_exit()
        elif choice == "3":
            parking_status()
        elif choice == "4":
            waiting_queue_status()
        elif choice == "5":
            show_statistics()
        elif choice == "6":
            exit_program()
            break
        else:
            print("\n[ERROR] Invalid choice. Please enter a number between 1 and 6.")


# --------------------------------------------------------------------------
# PROGRAM ENTRY POINT
# --------------------------------------------------------------------------
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Program interrupted by user (Ctrl+C).")
        exit_program()
    except Exception as error:
        print(f"\n[FATAL ERROR] An unexpected error occurred: {error}")
        print("The program will now close.")
