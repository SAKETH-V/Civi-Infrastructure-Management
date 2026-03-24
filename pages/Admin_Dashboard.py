import streamlit as st

st.set_page_config(
    page_title="Admin Dashboard — Civic Echo",
    page_icon="🔧",
    layout="wide",
)

st.title("🔧 Admin Dashboard")
st.markdown(
    "This panel allows administrators to review all submitted reports, update their "
    "status, and manage the infrastructure issue queue."
)

st.warning(
    "⚠️ Admin authentication will be enforced in a future phase. "
    "This view is currently open for development purposes.",
    icon="🔐",
)

st.markdown("---")

st.subheader("📂 All Submitted Reports")

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    search_query = st.text_input("🔍 Search by address or description", placeholder="Search...")
with col2:
    filter_type = st.selectbox(
        "Filter by Type",
        options=["All", "Pothole", "Streetlight", "Trash / Illegal Dump"],
    )
with col3:
    filter_status = st.selectbox(
        "Filter by Status",
        options=["All", "Pending", "In Progress", "Resolved"],
    )

st.markdown("---")

SAMPLE_REPORTS = [
    {
        "ID": "001",
        "Type": "Pothole",
        "Address": "12 Oak Ave",
        "Description": "Large pothole near school entrance.",
        "Status": "Pending",
        "Date": "2026-03-20",
    },
    {
        "ID": "002",
        "Type": "Streetlight",
        "Address": "45 Pine Rd",
        "Description": "Streetlight flickering for 3 days.",
        "Status": "In Progress",
        "Date": "2026-03-21",
    },
    {
        "ID": "003",
        "Type": "Trash / Illegal Dump",
        "Address": "7 River Lane",
        "Description": "Pile of construction debris dumped overnight.",
        "Status": "Resolved",
        "Date": "2026-03-22",
    },
]

filtered_reports = SAMPLE_REPORTS

if search_query:
    filtered_reports = [
        r
        for r in filtered_reports
        if search_query.lower() in r["Address"].lower()
        or search_query.lower() in r["Description"].lower()
    ]

if filter_type != "All":
    filtered_reports = [r for r in filtered_reports if r["Type"] == filter_type]

if filter_status != "All":
    filtered_reports = [r for r in filtered_reports if r["Status"] == filter_status]

if filtered_reports:
    st.caption(f"Showing {len(filtered_reports)} report(s) — sample data (live data requires DB connection)")

    status_color = {
        "Pending": "🟡",
        "In Progress": "🔵",
        "Resolved": "🟢",
    }

    for report in filtered_reports:
        with st.expander(
            f"{status_color.get(report['Status'], '⚪')} [{report['ID']}] "
            f"{report['Type']} — {report['Address']} ({report['Date']})"
        ):
            st.markdown(f"**Description:** {report['Description']}")
            st.markdown(f"**Status:** {report['Status']}")

            new_status = st.selectbox(
                "Update Status",
                options=["Pending", "In Progress", "Resolved"],
                index=["Pending", "In Progress", "Resolved"].index(report["Status"]),
                key=f"status_{report['ID']}",
            )

            if st.button("Save Status", key=f"save_{report['ID']}"):
                st.success(
                    f"Status updated to '{new_status}' "
                    "(DB integration required to persist — coming in a future phase.)"
                )
else:
    st.info("No reports match your current filters.")

st.markdown("---")
st.subheader("🤖 AI Classification (Phase 2 Preview)")
st.markdown(
    "In the next phase, a **CNN model (MobileNetV2)** will automatically classify "
    "uploaded images into one of three categories: **Pothole**, **Streetlight**, or "
    "**Trash/Illegal Dump**. Classification results will appear here alongside each report."
)
