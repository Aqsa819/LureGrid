"""
Streamlit Dashboard — live visualization of honeypot attack data.
Run with: streamlit run dashboard/app.py
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import pandas as pd
from core import db

st.set_page_config(page_title="IoT Honeypot Dashboard", page_icon="🛡️", layout="wide")

db.init_db()

st.title("🛡️ IoT Telnet Honeypot — Threat Intel Dashboard")
st.caption("Live monitoring of attack attempts against a simulated IoT device")

if st.button("🔄 Refresh Data"):
    st.rerun()

stats = db.get_stats()

col1, col2, col3 = st.columns(3)
col1.metric("Total Attack Events", stats["total"])
col2.metric("Unique Attacker IPs", stats["unique_ips"])
col3.metric("Services Targeted", len(stats["by_service"]))

st.divider()

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Top Attacker IPs")
    if stats["top_ips"]:
        df_ips = pd.DataFrame(stats["top_ips"], columns=["IP Address", "Attempts"])
        st.bar_chart(df_ips.set_index("IP Address"))
        st.dataframe(df_ips, use_container_width=True, hide_index=True)
    else:
        st.info("No attack data yet. Run `python main.py --demo` to generate sample data.")

with col_b:
    st.subheader("Top Countries")
    if stats["top_countries"]:
        df_countries = pd.DataFrame(stats["top_countries"], columns=["Country", "Attempts"])
        st.bar_chart(df_countries.set_index("Country"))
        st.dataframe(df_countries, use_container_width=True, hide_index=True)
    else:
        st.info("No geo data yet.")

st.divider()

st.subheader("Most Tried Username / Password Combinations")
if stats["top_creds"]:
    df_creds = pd.DataFrame(stats["top_creds"], columns=["Username", "Password", "Attempts"])
    st.dataframe(df_creds, use_container_width=True, hide_index=True)
else:
    st.info("No credential data yet.")

st.divider()

st.subheader("Recent Activity Log")
all_attacks = db.get_all_attacks()
if all_attacks:
    df_log = pd.DataFrame(all_attacks)
    df_log = df_log[["timestamp", "ip_address", "country", "city",
                      "username", "password", "command"]]
    st.dataframe(df_log.head(50), use_container_width=True, hide_index=True)
else:
    st.info("No activity logged yet.")
