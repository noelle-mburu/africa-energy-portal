"""
Configuration file for Africa Energy Portal Scraper
Updated with increased timeouts for better reliability
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# PROJECT PATHS
# ============================================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DOWNLOADS_DIR = BASE_DIR / "downloads"
LOGS_DIR = BASE_DIR / "logs"

DOWNLOADS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


# ============================================================================
# MONGODB CONFIGURATION
# ============================================================================

MONGODB_URI = os.getenv('MONGO_URI')

if not MONGODB_URI:
    raise ValueError(
        "MONGO_URI not found in .env file!\n"
        "Please create a .env file with:\n"
        "MONGO_URI=your_connection_string_here"
    )

DB_NAME = 'africa_energy_db'
COLLECTION_NAME = 'energy_metrics'


# ============================================================================
# SCRAPER CONFIGURATION
# ============================================================================

BASE_URL = "https://africa-energy-portal.org/database"

START_YEAR = 2000
END_YEAR = 2022
YEARS = list(range(START_YEAR, END_YEAR + 1))

MAIN_CATEGORIES = [
    'Electricity',
    'Energy',
    'Social and Economic'
]

# Browser settings - INCREASED TIMEOUTS
HEADLESS_MODE = False
BROWSER_TIMEOUT = 30  # Increased from 20
DOWNLOAD_TIMEOUT = 60

# Delays (in seconds) - INCREASED FOR RELIABILITY
DELAY_BETWEEN_DOWNLOADS = 2
DELAY_AFTER_PAGE_LOAD = 5  # Increased from 3
DELAY_AFTER_SELECTION = 1.5  # Increased from 1


# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOG_FILE = LOGS_DIR / 'scraper.log'
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'


# ============================================================================
# DATA SCHEMA
# ============================================================================

AFRICAN_COUNTRIES = [
    {"name": "Algeria", "serial": 1, "code": "DZA"},
    {"name": "Angola", "serial": 2, "code": "AGO"},
    {"name": "Benin", "serial": 3, "code": "BEN"},
    {"name": "Botswana", "serial": 4, "code": "BWA"},
    {"name": "Burkina Faso", "serial": 5, "code": "BFA"},
    {"name": "Burundi", "serial": 6, "code": "BDI"},
    {"name": "Cameroon", "serial": 7, "code": "CMR"},
    {"name": "Cape Verde", "serial": 8, "code": "CPV"},
    {"name": "Central African Republic", "serial": 9, "code": "CAF"},
    {"name": "Chad", "serial": 10, "code": "TCD"},
    {"name": "Comoros", "serial": 11, "code": "COM"},
    {"name": "Congo", "serial": 12, "code": "COG"},
    {"name": "Democratic Republic of the Congo", "serial": 13, "code": "COD"},
    {"name": "Djibouti", "serial": 14, "code": "DJI"},
    {"name": "Egypt", "serial": 15, "code": "EGY"},
    {"name": "Equatorial Guinea", "serial": 16, "code": "GNQ"},
    {"name": "Eritrea", "serial": 17, "code": "ERI"},
    {"name": "Eswatini", "serial": 18, "code": "SWZ"},
    {"name": "Ethiopia", "serial": 19, "code": "ETH"},
    {"name": "Gabon", "serial": 20, "code": "GAB"},
    {"name": "Gambia", "serial": 21, "code": "GMB"},
    {"name": "Ghana", "serial": 22, "code": "GHA"},
    {"name": "Guinea", "serial": 23, "code": "GIN"},
    {"name": "Guinea-Bissau", "serial": 24, "code": "GNB"},
    {"name": "Ivory Coast", "serial": 25, "code": "CIV"},
    {"name": "Kenya", "serial": 26, "code": "KEN"},
    {"name": "Lesotho", "serial": 27, "code": "LSO"},
    {"name": "Liberia", "serial": 28, "code": "LBR"},
    {"name": "Libya", "serial": 29, "code": "LBY"},
    {"name": "Madagascar", "serial": 30, "code": "MDG"},
    {"name": "Malawi", "serial": 31, "code": "MWI"},
    {"name": "Mali", "serial": 32, "code": "MLI"},
    {"name": "Mauritania", "serial": 33, "code": "MRT"},
    {"name": "Mauritius", "serial": 34, "code": "MUS"},
    {"name": "Morocco", "serial": 35, "code": "MAR"},
    {"name": "Mozambique", "serial": 36, "code": "MOZ"},
    {"name": "Namibia", "serial": 37, "code": "NAM"},
    {"name": "Niger", "serial": 38, "code": "NER"},
    {"name": "Nigeria", "serial": 39, "code": "NGA"},
    {"name": "Rwanda", "serial": 40, "code": "RWA"},
    {"name": "Sao Tome and Principe", "serial": 41, "code": "STP"},
    {"name": "Senegal", "serial": 42, "code": "SEN"},
    {"name": "Seychelles", "serial": 43, "code": "SYC"},
    {"name": "Sierra Leone", "serial": 44, "code": "SLE"},
    {"name": "Somalia", "serial": 45, "code": "SOM"},
    {"name": "South Africa", "serial": 46, "code": "ZAF"},
    {"name": "South Sudan", "serial": 47, "code": "SSD"},
    {"name": "Sudan", "serial": 48, "code": "SDN"},
    {"name": "Tanzania", "serial": 49, "code": "TZA"},
    {"name": "Togo", "serial": 50, "code": "TGO"},
    {"name": "Tunisia", "serial": 51, "code": "TUN"},
    {"name": "Uganda", "serial": 52, "code": "UGA"},
    {"name": "Zambia", "serial": 53, "code": "ZMB"},
    {"name": "Zimbabwe", "serial": 54, "code": "ZWE"}
]


# ============================================================================
# VALIDATION
# ============================================================================

def validate_config():
    """Validate that all required configuration is present"""
    errors = []
    
    if not MONGODB_URI:
        errors.append("MONGO_URI is not set in .env file")
    
    if MONGODB_URI and not MONGODB_URI.startswith('mongodb'):
        errors.append("MONGO_URI should start with 'mongodb://' or 'mongodb+srv://'")
    
    if not DOWNLOADS_DIR.exists():
        errors.append(f"Downloads directory does not exist: {DOWNLOADS_DIR}")
    
    if not LOGS_DIR.exists():
        errors.append(f"Logs directory does not exist: {LOGS_DIR}")
    
    if START_YEAR >= END_YEAR:
        errors.append(f"START_YEAR ({START_YEAR}) must be less than END_YEAR ({END_YEAR})")
    
    if errors:
        error_msg = "Configuration Errors:\n" + "\n".join(f"  - {e}" for e in errors)
        raise ValueError(error_msg)
    
    return True


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_country_by_name(name: str):
    """Get country info by name"""
    return next((c for c in AFRICAN_COUNTRIES if c['name'] == name), None)


def get_country_by_serial(serial: int):
    """Get country info by serial number"""
    return next((c for c in AFRICAN_COUNTRIES if c['serial'] == serial), None)


def print_config_summary():
    """Print a summary of current configuration"""
    print("="*60)
    print("CONFIGURATION SUMMARY")
    print("="*60)
    print(f"MongoDB: {'✓ Connected' if MONGODB_URI else '✗ Not configured'}")
    print(f"Database: {DB_NAME}")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Year Range: {START_YEAR} to {END_YEAR} ({len(YEARS)} years)")
    print(f"Categories: {len(MAIN_CATEGORIES)} ({', '.join(MAIN_CATEGORIES)})")
    print(f"Countries: {len(AFRICAN_COUNTRIES)}")
    print(f"Total Downloads: {len(MAIN_CATEGORIES)} × {len(YEARS)} = {len(MAIN_CATEGORIES) * len(YEARS)}")
    print(f"Downloads Dir: {DOWNLOADS_DIR}")
    print(f"Logs Dir: {LOGS_DIR}")
    print(f"Headless Mode: {'Yes' if HEADLESS_MODE else 'No (browser visible)'}")
    print(f"Browser Timeout: {BROWSER_TIMEOUT}s")
    print(f"Page Load Delay: {DELAY_AFTER_PAGE_LOAD}s")
    print("="*60)


# ============================================================================
# RUN VALIDATION ON IMPORT
# ============================================================================

try:
    validate_config()
except ValueError as e:
    print(f"\n❌ Configuration Error!\n{e}\n")
    raise


if __name__ == "__main__":
    print_config_summary()