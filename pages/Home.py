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

st.subheader("📊 Live Platform Statistics")

try:
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from db import get_counts

    counts = get_counts()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="📋 Total Reports", value=counts["total"])
    with col2:
        st.metric(label="🟢 Resolved", value=counts["resolved"])
    with col3:
        st.metric(label="🔵 In Progress", value=counts["in_progress"])
    with col4:
        st.metric(label="🟡 Pending", value=counts["pending"])

except Exception as e:
    st.warning(f"Could not load live statistics: {e}")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Reports", value="—")
    with col2:
        st.metric(label="Resolved Issues", value="—")
    with col3:
        st.metric(label="Pending Review", value="—")

st.markdown("---")

st.subheader("🕒 Recent Reports")

try:
    from db import get_all_reports

    recent = get_all_reports()[:5]

    if recent:
        status_icon = {"Pending": "🟡", "In Progress": "🔵", "Resolved": "🟢"}
        for r in recent:
            icon = status_icon.get(r.get("status", "Pending"), "⚪")
            st.markdown(
                f"{icon} **{r.get('issue_type', 'Unknown')}** — "
                f"{r.get('address', 'No address')} "
                f"*(submitted {r.get('created_at', '')})*"
            )
    else:
        st.info("No reports yet. Be the first to submit one using the **Report Issue** page!")

except Exception as e:
    st.info("No reports yet. Be the first to submit one using the **Report Issue** page!")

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
