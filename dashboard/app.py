import sys
import os

# Fix import path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from database.mongo_client import get_database

# -------------------------------
# DB CONNECTION
# -------------------------------
db = get_database()
logs_collection = db["logs"]
users_collection = db["users"]

# -------------------------------
# DASHBOARD TITLE
# -------------------------------
st.title("🛡️ Cyber Risk Monitoring Dashboard")

# -------------------------------
# BASIC METRICS
# -------------------------------
total_users = users_collection.count_documents({})
total_logs = logs_collection.count_documents({})
total_attacks = logs_collection.count_documents({"attack_label": 1})

st.subheader("📊 Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Users", total_users)
col2.metric("Total Login Logs", total_logs)
col3.metric("Detected Attacks", total_attacks)

# -------------------------------
# ATTACK DISTRIBUTION
# -------------------------------
st.subheader("📉 Attack Types Distribution")

pipeline = [
    {"$match": {"attack_type": {"$exists": True}}},
    {"$group": {"_id": "$attack_type", "count": {"$sum": 1}}}
]

attack_data = list(logs_collection.aggregate(pipeline))
attack_df = pd.DataFrame(attack_data)

if not attack_df.empty:
    attack_df.columns = ["Attack Type", "Count"]
    st.bar_chart(attack_df.set_index("Attack Type"))

# -------------------------------
# USER RISK LOOKUP 🔥
# -------------------------------
st.header("🔍 User Risk Lookup")

user_id = st.text_input("Enter User ID (e.g., U00001)")

if user_id:
    user_logs = logs_collection.find({"user_id": user_id}).sort("timestamp", -1).limit(50)
    logs_df = pd.DataFrame(list(user_logs))

    if not logs_df.empty:
        st.subheader("Recent Activity")
        st.dataframe(logs_df)

        # -------------------------------
        # RISK CALCULATION
        # -------------------------------
        failed = logs_df["login_success"].value_counts().get(False, 0)
        total = len(logs_df)

        risk_score = (failed / total) * 100 if total > 0 else 0

        if risk_score < 20:
            level = "LOW"
        elif risk_score < 50:
            level = "MEDIUM"
        elif risk_score < 80:
            level = "HIGH"
        else:
            level = "CRITICAL"

        # -------------------------------
        # DISPLAY RESULTS
        # -------------------------------
        st.metric("Risk Score", f"{risk_score:.2f}")
        st.metric("Risk Level", level)

        # -------------------------------
        # ALERT SYSTEM 🚨
        # -------------------------------
        if level in ["HIGH", "CRITICAL"]:
            st.error("🚨 High Risk User Detected! Immediate action required.")
        elif level == "MEDIUM":
            st.warning("⚠️ Medium Risk User - Monitor closely")
        else:
            st.success("✅ Low Risk User")

    else:
        st.warning("No data found for this user")