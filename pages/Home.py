import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Home — Civic Echo",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 Home")
st.markdown("### Community Infrastructure Reports")
st.markdown(
    "Civic Echo helps residents report and track road and infrastructure issues "
    "in their community. Use this platform to flag problems like potholes, broken "
    "streetlights, and illegal dumping so authorities can address them quickly."
)

st.markdown("---")

st.subheader("📊 Platform Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Total Reports", value="—", delta=None)

with col2:
    st.metric(label="Resolved Issues", value="—", delta=None)

with col3:
    st.metric(label="Pending Review", value="—", delta=None)

st.caption(
    "Metrics will populate once the database is connected and reports are submitted."
)

st.markdown("---")

st.subheader("📌 Issue Categories")

categories = {
    "🕳️ Pothole": "Road surface damage that poses a risk to vehicles and pedestrians.",
    "💡 Streetlight": "Malfunctioning, broken, or missing streetlights.",
    "🗑️ Trash / Illegal Dump": "Unauthorized waste or debris in public areas.",
}

for icon_label, description in categories.items():
    with st.expander(icon_label):
        st.write(description)

st.markdown("---")
st.caption(f"Civic Echo — Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
