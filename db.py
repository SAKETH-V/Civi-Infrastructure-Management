import pymongo
import datetime
import streamlit as st

# Load URI from Streamlit secrets
MONGO_URI = st.secrets["MONGO_URI"]
client = pymongo.MongoClient(MONGO_URI)
db = client["CivicEchoDB"]
reports_col = db["reports"]

def save_report(category, priority, lat, lon):
    report = {
        "category": category,
        "priority": priority,
        "coordinates": {"lat": lat, "lon": lon},
        "status": "Pending",
        "timestamp": datetime.datetime.utcnow()
    }
    result = reports_col.insert_one(report)
    return result.inserted_id

def get_all_reports():
    return list(reports_col.find().sort("timestamp", -1))