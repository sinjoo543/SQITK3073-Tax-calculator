import os
import pandas as pd

USERS_FILE = "users.csv"
RECORDS_FILE = "tax_records.csv"


def verify_user(ic_number, password):
    """
    Validate that the IC number is 12 digits and the password matches
    the last 4 digits of the IC number.
    """
    ic_clean = str(ic_number).strip()
    pass_clean = str(password).strip()

    if len(ic_clean) != 12 or not ic_clean.isdigit():
        return False
    if len(pass_clean) != 4 or not pass_clean.isdigit():
        return False

    return ic_clean[-4:] == pass_clean


def register_user(user_id, ic_number):
    """
    Register a new user and store User ID and IC Number in users.csv.
    """
    user_id = str(user_id).strip()
    ic_number = str(ic_number).strip()

    if not user_id:
        return False, "User ID cannot be empty."
    if len(ic_number) != 12 or not ic_number.isdigit():
        return False, "Invalid IC Number. Must be exactly 12 numeric digits."

    if os.path.exists(USERS_FILE):
        try:
            df = pd.read_csv(USERS_FILE, dtype=str)
            if user_id in df["User ID"].values:
                return False, "User ID already exists. Please log in."
        except pd.errors.EmptyDataError:
            df = pd.DataFrame(columns=["User ID", "IC Number"])
    else:
        df = pd.DataFrame(columns=["User ID", "IC Number"])

    # List -> Dictionary -> DataFrame conversion
    user_list = [user_id, ic_number]
    user_dict = {"User ID": user_list[0], "IC Number": user_list[1]}
    new_df = pd.DataFrame([user_dict])

    df = pd.concat([df, new_df], ignore_index=True)
    df.to_csv(USERS_FILE, index=False)
    return True, f"Registration successful! Password is last 4 digits: {ic_number[-4:]}"


def authenticate_user(user_id, password):
    """
    Check User ID and password against stored records in users.csv.
    """
    if not os.path.exists(USERS_FILE):
        return False, "No registered users found. Please register first."

    try:
        df = pd.read_csv(USERS_FILE, dtype=str)
    except pd.errors.EmptyDataError:
        return False, "User file is empty. Please register first."

    user_row = df[df["User ID"] == str(user_id).strip()]
    if user_row.empty:
        return False, "User ID not found."

    stored_ic = str(user_row.iloc[0]["IC Number"]).strip()
    if verify_user(stored_ic, password):
        return True, "Login successful!"
    else:
        return False, "Incorrect password (must be the last 4 digits of your IC)."


def calculate_tax(income, tax_relief):
    """
    Calculate Malaysian resident individual income tax (YA 2026)
    and return a dictionary of results.
    """
    chargeable_income = max(0.0, float(income) - float(tax_relief))

    brackets = [
        (5000, 0.00),
        (20000, 0.01),
        (35000, 0.03),
        (50000, 0.06),
        (70000, 0.11),
        (100000, 0.19),
        (400000, 0.25),
        (600000, 0.26),
        (2000000, 0.28),
        (float("inf"), 0.30),
    ]

    tax_before_rebate = 0.0
    previous_limit = 0.0

    for upper_limit, rate in brackets:
        if chargeable_income > previous_limit:
            taxable_portion = min(chargeable_income, upper_limit) - previous_limit
            tax_before_rebate += taxable_portion * rate
            previous_limit = upper_limit
        else:
            break

    # RM400 rebate applies if chargeable income <= RM35,000
    tax_rebate = 400.0 if chargeable_income <= 35000 else 0.0
    final_tax_payable = max(0.0, tax_before_rebate - tax_rebate)

    results = {
        "Annual Income": round(float(income), 2),
        "Total Tax Relief": round(float(tax_relief), 2),
        "Chargeable Income": round(chargeable_income, 2),
        "Tax Before Rebate": round(tax_before_rebate, 2),
        "Tax Rebate": round(tax_rebate, 2),
        "Final Tax Payable": round(final_tax_payable, 2),
    }
    return results


def create_record_dict(user_id, test_case_id, year, calc_results):
    """
    Store data in a Python list first, then convert into a dictionary
    using meaningful keys.
    """
    data_list = [
        user_id,
        test_case_id,
        year,
        calc_results["Annual Income"],
        calc_results["Total Tax Relief"],
        calc_results["Chargeable Income"],
        calc_results["Tax Before Rebate"],
        calc_results["Tax Rebate"],
        calc_results["Final Tax Payable"],
    ]

    keys = [
        "User ID",
        "Test Case ID",
        "Year of Assessment",
        "Annual Income",
        "Total Tax Relief",
        "Chargeable Income",
        "Tax Before Rebate",
        "Tax Rebate",
        "Final Tax Payable",
    ]

    record_dict = dict(zip(keys, data_list))
    return record_dict


def save_to_csv(records_list):
    """
    Convert a list of dictionaries into a pandas DataFrame and save to CSV
    while preserving existing records.
    """
    new_df = pd.DataFrame(records_list)

    if os.path.exists(RECORDS_FILE):
        try:
            existing_df = pd.read_csv(RECORDS_FILE)
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        except pd.errors.EmptyDataError:
            combined_df = new_df
    else:
        combined_df = new_df

    combined_df.to_csv(RECORDS_FILE, index=False)
    return combined_df


def read_from_csv():
    """
    Retrieve stored tax records from CSV as a pandas DataFrame and format
    monetary columns using a lambda function.
    """
    if not os.path.exists(RECORDS_FILE):
        return None

    try:
        df = pd.read_csv(RECORDS_FILE)
        if df.empty:
            return None

        # Using lambda function with pandas (as covered in Chapter 7)
        money_cols = [
            "Annual Income",
            "Total Tax Relief",
            "Chargeable Income",
            "Tax Before Rebate",
            "Tax Rebate",
            "Final Tax Payable",
        ]
        for col in money_cols:
            df[col] = df[col].apply(lambda x: f"{float(x):.2f}")

        return df
    except pd.errors.EmptyDataError:
        return None
