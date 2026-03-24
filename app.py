import streamlit as st
from model import classify_image
from db import save_report, get_all_reports
import pandas as pd

st.set_page_config(page_title="Civic Echo", layout="wide")
st.title("🏙️ Civic Echo: Urban Monitoring")

tab1, tab2 = st.tabs(["Report Issue", "Public Tracker"])

with tab1:
    st.header("Report a New Issue")
    uploaded_file = st.file_uploader("Upload a photo of the issue...", type=["jpg", "png", "jpeg"])

    # Simulate Geospatial Reporting (Auto-extraction of GPS)
    lat = st.number_input("Latitude", value=17.3850, format="%.4f")
    lon = st.number_input("Longitude", value=78.4867, format="%.4f")

    if st.button("Submit Report") and uploaded_file:
        with st.spinner('AI analyzing infrastructure damage...'):
            category, priority = classify_image(uploaded_file)
            report_id = save_report(category, priority, lat, lon)
            st.success(f"Reported as: {category} | Priority: {priority}")
            st.info(f"Database ID: {report_id}")

with tab2:
    st.header("Real-time Status Tracker")
    data = get_all_reports()
    if data:
        df = pd.DataFrame(data)
        st.dataframe(df[['category', 'priority', 'status', 'timestamp']])
    else:
        st.write("No reports yet.")





# import streamlit as st
#
# st.set_page_config(
#     page_title="Civic Echo",
#     page_icon="🏙️",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )
#
# st.sidebar.title("🏙️ Civic Echo")
# st.sidebar.markdown("---")
# st.sidebar.markdown(
#     "A
#
#     -powered road and infrastructure reporting system."
# )
#
# st.title("Welcome to Civic Echo")
# st.markdown(
#     """
#     Use the **sidebar** to navigate between pages:
#
#     - 🏠 **Home** — Overview and recent reports
#     - 📋 **Report Issue** — Submit a new infrastructure issue
#     - 🔧 **Admin Dashboard** — Review and manage all reports
#     """
# )
#
# st.info(
#     "Select a page from the left sidebar to get started.",
#     icon="👈",
# )
