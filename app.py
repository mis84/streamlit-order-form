import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

# ---------------------------
# GOOGLE CONNECTION
# ---------------------------

scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_file(
    "credentials.json",
    scopes=scope
)

client = gspread.authorize(creds)

spreadsheet = client.open("order responses")

response_sheet = spreadsheet.worksheet("Sheet1")
master_sheet = spreadsheet.worksheet("Master sheet")
special_marking_sheet = spreadsheet.worksheet("Special Marking")

# ---------------------------
# LOAD DATA
# ---------------------------

master_df = pd.DataFrame(master_sheet.get_all_records())
special_df = pd.DataFrame(special_marking_sheet.get_all_records())

# ---------------------------
# OPTIONS
# ---------------------------

language_options = ["English", "English/Arabic", "N.A."]
item_type_options = ["C.I", "D.I"]

# ---------------------------
# UI
# ---------------------------

st.title("📦 Order Entry Form")

# ⭐ COUNTRY OUTSIDE FORM
country = st.selectbox(
    "Select Country",
    sorted(master_df["CUSTOMER"].unique())
)

# ⭐ FILTER ITEMS BASED ON COUNTRY
filtered_items = master_df[
    master_df["CUSTOMER"] == country
]["ITEM DESCRIPTION"].dropna().unique()

# ---------------------------
# FORM
# ---------------------------

with st.form("order_form"):

    order_no = st.text_input("Order Number")

    order_date = st.date_input("Order Date")

    item_description = st.selectbox(
        "Item Description",
        filtered_items
    )

    qty = st.number_input(
        "Quantity",
        min_value=1,
        step=1
    )

    special_marking = st.selectbox(
        "Special Marking",
        special_df["MARKING NAME"].dropna().unique()
    )

    language = st.selectbox("Language", language_options)

    item_type = st.selectbox("Item Type", item_type_options)

    submit = st.form_submit_button("Submit Order")

# ---------------------------
# SAVE DATA
# ---------------------------

if submit:

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    response_sheet.append_row([
        timestamp,
        country,
        order_no,
        str(order_date),
        item_description,
        qty,
        special_marking,
        language,
        item_type
    ])

    st.success("✅ Order Submitted Successfully!")
