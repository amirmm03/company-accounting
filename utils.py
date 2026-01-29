# --- Helper for Persian Dates ---
import json
import os
import sys

import jdatetime

from model import Company

DATA_FILE = "companies_data.json"
APP_NAME = "Companies"


def get_current_persian_period(period_months):
    """
    Returns the current Persian **bimonthly cycle** in 'YYYY/MM' format.
    The month (MM) will be 01, 03, 05, 07, 09, or 11, representing the start of the two-month period.
    For 1 or 3 months cycles it is different
    """
    today = jdatetime.date.today()

    year = today.year
    month = today.month

    month += 1

    start_month = ((month - 1) // period_months) * period_months + 1
    start_month = min(start_month, 12)

    return f"{year}/{start_month:02d}"


def get_config_path(filename=DATA_FILE):
    """
    Returns the path to a user-writable application data directory.
    Creates the directory if it doesn't exist.
    """
    # Get the user's application data directory based on the OS
    if sys.platform == "win32":
        # Windows
        app_data_dir = os.getenv('APPDATA')
        if app_data_dir is None:
            # Fallback for older systems or unusual setups
            app_data_dir = os.path.expanduser('~')
    else:
        # Linux, macOS, etc.
        app_data_dir = os.path.expanduser('~')
        # On Linux/macOS, a hidden directory in the home folder is common.
        app_data_dir = os.path.join(app_data_dir, f".{APP_NAME.lower()}")

    app_dir = os.path.join(app_data_dir, APP_NAME)

    # Create the directory if it doesn't exist
    if not os.path.exists(app_dir):
        os.makedirs(app_dir)

    return os.path.join(app_dir, filename)


# --- Data Persistence ---
def save_companies(companies):
    """Saves the list of Company objects to a JSON file."""

    with open(get_config_path(), 'w') as f:
        json.dump([c.to_dict() for c in companies], f, indent=4)


def load_companies():
    """Loads Company objects from a JSON file."""
    if not os.path.exists(get_config_path()):
        return []
    with open(get_config_path(), 'r', encoding='utf-8') as f:
        data = json.load(f)
        return [Company.from_dict(d) for d in data]


def save_settings_file(cost_per_unit_area, profit):
    """Saves configuration settings to a JSON file."""
    with open(get_config_path("settings.json"), 'w') as f:
        json.dump({'COST_PER_UNIT_AREA': cost_per_unit_area, 'PROFIT': profit}, f)


def load_settings():
    """Loads configuration settings from a JSON file or uses defaults."""
    try:
        with open(get_config_path("settings.json"), 'r') as f:
            settings = json.load(f)
            cost_per_unit_area = settings.get('COST_PER_UNIT_AREA', 10.0)
            profit = settings.get('PROFIT', 0.025)
    except (FileNotFoundError, json.JSONDecodeError):
        cost_per_unit_area = 1000
        profit = 0.025

    return cost_per_unit_area, profit
