import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

# ---------------------------
# PAGE CONFIG
# ---------------------------

st.set_page_config(page_title="Order Entry System", layout="wide")

st.title("📦 Order Entry Form")

# ---------------------------
# GOOGLE CONNECTION
# ---------------------------

@st.cache_resource
def connect_gsheet():

    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=scope)


    client = gspread.authorize(creds)

    spreadsheet = client.open("order responses")

    return spreadsheet


spreadsheet = connect_gsheet()

response_sheet = spreadsheet.worksheet("Sheet1")
master_sheet = spreadsheet.worksheet("Master sheet")
special_marking_sheet = spreadsheet.worksheet("Special Marking")

# ---------------------------
# LOAD DATA
# ---------------------------

@st.cache_data
def load_data():

    master_df = pd.DataFrame(master_sheet.get_all_records())
    special_df = pd.DataFrame(special_marking_sheet.get_all_records())

    return master_df, special_df


master_df, special_df = load_data()

# ---------------------------
# OPTIONS
# ---------------------------

language_options = ["English", "English/Arabic", "N.A."]
item_type_options = ["C.I", "D.I"]

# ---------------------------
# SESSION STATE FOR ITEMS
# ---------------------------

if "order_items" not in st.session_state:
    st.session_state.order_items = []

# ---------------------------
# COUNTRY SELECTION
# ---------------------------

country = st.selectbox(
    "🌍 Select Country",
    sorted(master_df["CUSTOMER"].dropna().unique())
)

# ---------------------------
# FILTER ITEMS BASED ON COUNTRY
# ---------------------------

filtered_items = master_df[
    master_df["CUSTOMER"] == country
]["ITEM DESCRIPTION"].dropna().unique()

# ---------------------------
# ITEM ADD SECTION
# ---------------------------

st.subheader("➕ Add Items to Order")

col1, col2, col3 = st.columns(3)

with col1:

    item_description = st.selectbox(
        "🔍 Search Item",
        filtered_items,
        index=None,
        placeholder="Type to search item..."
    )

with col2:

    qty = st.number_input(
        "Quantity",
        min_value=1,
        step=1
    )

with col3:

    add_item = st.button("Add Item")

# ---------------------------
# ADD ITEM TO ORDER
# ---------------------------

if add_item and item_description:

    st.session_state.order_items.append({
        "Item Description": item_description,
        "Quantity": qty
    })

# ---------------------------
# SHOW CURRENT ORDER ITEMS
# ---------------------------

if st.session_state.order_items:

    st.subheader("🧾 Current Order Items")

    order_df = pd.DataFrame(st.session_state.order_items)

    st.dataframe(order_df, use_container_width=True)

# ---------------------------
# ORDER FORM
# ---------------------------

st.subheader("📄 Order Details")

with st.form("order_form"):

    col1, col2 = st.columns(2)

    with col1:
        order_no = st.text_input("Order Number")

    with col2:
        order_date = st.date_input("Order Date")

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

    if len(st.session_state.order_items) == 0:

        st.error("⚠️ Please add at least one item")

    else:

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for item in st.session_state.order_items:

            response_sheet.append_row([
                timestamp,
                country,
                order_no,
                str(order_date),
                item["Item Description"],
                item["Quantity"],
                special_marking,
                language,
                item_type
            ])

        st.success("✅ Order Submitted Successfully!")

        # Clear items after submission
        st.session_state.order_items = []
