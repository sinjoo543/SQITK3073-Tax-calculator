import pandas as pd
import functions
import os

def get_valid_number(prompt):
    """
    Validate user numerical input to ensure it is a non-negative number.
    """
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("Error: Value cannot be negative. Try again.")
            else:
                return value
        except ValueError:
            print("Error: Invalid input. Please enter numbers only.")


def print_tax_summary(record):
    """
    Display calculated tax breakdown formatted to 2 decimal places.
    """
    print("\n" + "=" * 45)
    print(f" MALAYSIAN INCOME TAX SUMMARY (YA {record['Year of Assessment']})")
    print("=" * 45)
    print(f"User ID            : {record['User ID']}")
    print(f"Record Type        : {record['Test Case ID']}")
    print(f"Annual Income      : RM {record['Annual Income']:.2f}")
    print(f"Total Tax Relief   : RM {record['Total Tax Relief']:.2f}")
    print(f"Chargeable Income  : RM {record['Chargeable Income']:.2f}")
    print(f"Tax Before Rebate  : RM {record['Tax Before Rebate']:.2f}")
    print(f"Tax Rebate         : RM {record['Tax Rebate']:.2f}")
    print("-" * 45)
    print(f"FINAL TAX PAYABLE  : RM {record['Final Tax Payable']:.2f}")
    print("=" * 45 + "\n")


def process_test_cases(current_user):
    """
    Run all 5 assignment test cases using functions module and save to CSV.
    """
    test_cases = [
        ("T01", 9000, 9000),
        ("T02", 40000, 9000),
        ("T03", 65000, 14000),
        ("T04", 120000, 18000),
        ("T05", 83000, 12000),
    ]

    dict_list = []
    for tc_id, income, relief in test_cases:
        calc_results = functions.calculate_tax(income, relief)
        rec_dict = functions.create_record_dict(current_user, tc_id, 2026, calc_results)
        dict_list.append(rec_dict)

    functions.save_to_csv(dict_list)
    print("\nAll 5 test cases calculated and saved to 'tax_records.csv'!")

    df_preview = pd.DataFrame(dict_list)
    print("\n--- Test Cases Results ---")
    print(df_preview.to_string(index=False))


def user_menu(current_user):
    """
    Authenticated menu allowing tax calculation, test case execution, and viewing CSV.
    """
    while True:
        print(f"\n--- Welcome, {current_user} ---")
        print("1. Calculate Personal Income Tax (YA 2026)")
        print("2. Run & Save 5 Assignment Test Cases (T01 - T05)")
        print("3. Retrieve & View Saved Tax Records")
        print("4. Clear all saved records")
        print("4. Logout")

        choice = input("Enter choice (1-5): ").strip()

        if choice == "1":
            print("\nNote: Include RM9,000 individual relief in your total relief.")
            income = get_valid_number("Enter Annual Income (RM): ")
            relief = get_valid_number("Enter Total Eligible Tax Relief (RM): ")

            calc_results = functions.calculate_tax(income, relief)
            record = functions.create_record_dict(current_user, "Individual", 2026, calc_results)
            print_tax_summary(record)

            save_ans = input("Save this record to tax_records.csv? (y/n): ").strip().lower()
            if save_ans == "y":
                functions.save_to_csv([record])
                print("Record saved to 'tax_records.csv'.")

        elif choice == "2":
            process_test_cases(current_user)

        elif choice == "3":
            df = functions.read_from_csv()
            if df is None:
                print("\nNo saved records found ('tax_records.csv' is missing or empty).")
            else:
                print("\n--- Stored Tax Records ---")
                print(df.to_string(index=False))

        elif choice == "4":
            confirm = input("Are you sure you want to clear all records? (y/n): ").strip().lower()
            if confirm == "y":
                if os.path.exists("tax_records.csv"):
                    os.remove("tax_records.csv")
                print("All previous tax records have been cleared.")

        elif choice == "5":
            print("Logged out successfully.")
            break
        else:
            print("Invalid option. Please select 1 to 5.")


def main():
    """
    Main loop for user registration and login.
    """
    while True:
        print("\n==============================================")
        print("  MALAYSIAN PERSONAL INCOME TAX SYSTEM (2026) ")
        print("==============================================")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Select an option (1-3): ").strip()

        if choice == "1":
            user_id = input("Create User ID: ")
            ic_number = input("Enter 12-digit IC Number: ")
            success, msg = functions.register_user(user_id, ic_number)
            print(msg)

        elif choice == "2":
            user_id = input("Enter User ID: ")
            password = input("Enter Password (last 4 digits of IC): ")
            success, msg = functions.authenticate_user(user_id, password)
            print(msg)
            if success:
                user_menu(user_id.strip())

        elif choice == "3":
            print("Exiting program. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
