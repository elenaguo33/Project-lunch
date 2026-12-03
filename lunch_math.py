import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import json
st.set_page_config("Student lunch card 🦅")
st.title("")


if "show_login_page" not in st.session_state:
    st.session_state.show_login_page = False


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


if "page" not in st.session_state:
    st.session_state.page = "login_screen"

if "settings" not in st.session_state:
    st.session_state.settings = False

if "show_history" not in st.session_state:
    st.session_state.show_history = False


    

if "EPS_student_database" not in st.session_state:
        st.session_state.EPS_student_database = {
        # "student1@eastsideprep.org": {"name": "John", "balance": 50.50},
        # "student2@eastsideprep.org": {"name": "Alex", "balance": 50.50},
        # "eguo33@eastsideprep.org": {"name": "Elena", "balance": 750.35},
        }

with open("balance.json") as f:
        balance = json.load(f)

        for student in balance:
            email = student.get("email")
            if email:
                st.session_state.EPS_student_database[email] = {
                    "name": student.get("name"),
                    "balance": float(student.get("balance", 0))
                }



if "transaction_database" not in st.session_state:
    st.session_state.transaction_database = {
        # "student1@eastsideprep.org": {"name": "John", "balance": 50.50},
        # "student2@eastsideprep.org": {"name": "Alex", "balance": 50.50},
        # "eguo33@eastsideprep.org": {"name": "Elena", "balance": 750.35},
    }

    with open("food.json") as f:
        transaction = json.load(f)

        for student in transaction:
            email = student.get("email")
            if email:
                st.session_state.transaction_database[email] = {
                    "name": student.get("name"),
                    "total price": float(student.get("total price", 0)),
                    "food": student.get("food")
                }

            with open("meal_budget.json", "r", encoding="utf-8") as f:
                elena_transactions = json.load(f)

                st.session_state.transaction_database["eguo33@eastsideprep.org"] = {
                    "name": "Elena",
                    "total price": sum(item.get("Amount", 0) for item in elena_transactions),
                    "food": elena_transactions
                }
#food_list = {["Chips", "4"]["Cookies", "3"]["Lunch", "10"]["Bagels", "5"]["Tea", "2"]}

if st.session_state.logged_in and st.session_state.page != "transactions":
    if st.button("Log out"):
        st.session_state.clear()
        st.rerun()

# ------------IF NOT logged in state--------------------------------------
if not st.session_state.logged_in and not st.session_state.show_login_page:
    st.title("Welcome to the Student Lunch Card App")
    st.title("Please click the button to log in to your student account")

    if st.button(label="Log in", type="primary"):
        st.session_state.show_login_page = True
        st.rerun()
elif not st.session_state.logged_in and st.session_state.show_login_page:
    st.title("Log in with your EPS Account")

    with st.form("login_form", clear_on_submit=False):
        current_name = st.text_input("Enter your name :D")
        current_email = st.text_input("Enter your EPS email Address :]")
        submit_button = st.form_submit_button(label="Submit", type="primary")

    if submit_button:
        if (
            current_email in st.session_state.EPS_student_database 
            and st.session_state.EPS_student_database [current_email]["name"].lower()
            == current_name.strip().lower()
        ):
            st.session_state.logged_in = True
            st.session_state.student_name = st.session_state.EPS_student_database [current_email]["name"]
            st.session_state.lunch_balance = st.session_state.EPS_student_database [current_email][
                "balance"
            ]
            st.session_state.email = current_email
            st.rerun()
        else:
            st.error("Wrong password or username")
# -----------------------When logged in------------------------------------------
elif st.session_state.logged_in and st.session_state.page == "login_screen":
    st.success("Hello there Admin! Login successful.")
    st.session_state.show_login_page = False
    st.session_state.page = "blank_page"
    st.rerun()




elif st.session_state.logged_in and st.session_state.page == "blank_page":
    st.title("Main Dashboard")

    st.subheader(f"Welcome, {st.session_state.student_name}!")

    st.metric(
        label="Current Lunch Balance", value=f"${st.session_state.lunch_balance:.2f}"
    )
    if st.session_state.email:
        st.text(st.session_state.email)
    if st.button("Add Food (-$16.00)"):
        if st.session_state.lunch_balance >= 16:
            st.session_state.lunch_balance -= 16
            st.session_state.EPS_student_database[st.session_state.email]["balance"] = st.session_state.lunch_balance
            st.rerun()
        else:
            st.error("Not enough money!")
    if st.button("Add money ($16.00)"):
            if st.session_state.lunch_balance >= 16:
                st.session_state.lunch_balance -= 16
                st.session_state.EPS_student_database[st.session_state.email]["balance"] = st.session_state.lunch_balance
                st.rerun()
            else:
                st.error("Not enough money!")


elif st.session_state.logged_in and st.session_state.page == "transactions":
    if st.button("Back to Dashboard"):
        st.session_state.page = "blank_page"
        st.rerun()
    st.title("Transaction History")


    if st.session_state.email:
        if st.session_state.email in st.session_state.transaction_database:
            student_record = st.session_state.transaction_database[st.session_state.email]
            
            st.subheader(f"Transactions for {student_record['name']}")
            st.metric(label="Total Price Summary", value=f"${student_record['total price']:.2f}")

            
            food_data = student_record.get("food")
            
            if isinstance(food_data, list):
                df = pd.DataFrame(food_data)
            else:
                df = pd.DataFrame([{"Food Item": food_data, "Total Cost": student_record['total price']}])

            st.dataframe(df, use_container_width=True)
        else:
            st.error("No transaction history found for this email address.")


elif st.session_state.logged_in and st.session_state.page == "settings":
    st.title("Settings Layout")
    if st.button("Back to Dashboard", key="settings_back"):
        st.session_state.page = "blank_page"
        st.rerun()
    st.write("Settings and configuration go here.")

if st.session_state.logged_in and st.session_state.page == "blank_page":
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("View Transaction History", use_container_width=True):
            st.session_state.show_login_page = False
            st.session_state.page = "transactions" 
            st.rerun()
            
    