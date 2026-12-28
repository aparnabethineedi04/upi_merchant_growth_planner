"""Paths and settings shared by every step."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw" / "pulse" / "data"
REFERENCE = DATA / "reference"
OUTPUTS = ROOT / "outputs"
IMAGES = ROOT / "images"
POWERBI_DATA = ROOT / "powerbi" / "data"
for folder in (OUTPUTS, IMAGES, POWERBI_DATA):
    folder.mkdir(parents=True, exist_ok=True)

# a district takes part in lists and tests when it has at least this many users and merchants
MIN_USERS, MIN_MERCHANTS = 200_000, 5_000
LIST_SIZE = 100

# groups of districts by payments per merchant and day, round numbers chosen by hand
HIGH_FROM, LOW_BELOW = 10, 5
SIGN_UP, LATER, WHY = "Sign up now", "Sign up later", "Find out why first"

# the plan never adds more than this share of today's merchants to a district in one year
MOST_NEW = 0.10

# From the company filing and the press, see data/reference/sources.csv
SALES_STAFF = 25_657  # September 2025
NEW_MERCHANTS_PER_PERSON_MONTH = 14  # 4.4 million new merchants in the year after that
ACTIVE_SHARE = 0.21  # 10.9 of 51.6 million, September 2026
REVENUE_PER_ACTIVE_MONTH = 330  # rupees: 2,161.1 crore in six months from 10.9 million merchants
ALL_BUSINESSES = (56, 58)  # million trade and services merchants in India, March 2025

# Assumptions of this project, not published numbers
COST_PER_PERSON_MONTH = 25_000  # rupees: pay, travel and material
SMALL_SHOP_REVENUE = 100  # rupees a month

SEED = 11

# colours: teal = many payments or this project, pale = in between, rose = few or the usual rule
DEEP = "#0C4A50"
TEAL = "#008F95"
PALE = "#8FC6C8"
ROSE = "#B04A5A"
INK = "#26292B"
GREY = "#6A7174"
MID = "#B3BBBD"
LIGHT = "#E5EAEA"
