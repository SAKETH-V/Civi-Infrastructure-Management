import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="Admin Dashboard — Civic Echo",
    page_icon="🔧",
    layout="wide",
)

st.title("🔧 Admin Dashboard")
st.markdown(
    "Review all submitted reports, update their status, and manage the issue queue."
)

st.warning(
    "⚠️ Admin authentication will be enforced in a future phase.",
    icon="🔐",
)

st.markdown("---")

st.subheader("🔎 Filter Reports")

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    search_query = st.text_input("Search by address or description", placeholder="Search...")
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

if st.button("🔄 Refresh", type="secondary"):
    st.rerun()

st.markdown("---")

try:
    from db import get_all_reports, update_report_status, delete_report

    reports = get_all_reports(
        issue_type=filter_type if filter_type != "All" else None,
        status=filter_status if filter_status != "All" else None,
        search=search_query if search_query else None,
    )

    if reports:
        st.caption(f"Showing **{len(reports)}** report(s)")

        status_icon = {"Pending": "🟡", "In Progress": "🔵", "Resolved": "🟢"}

        for report in reports:
            icon = status_icon.get(report.get("status", "Pending"), "⚪")
            report_id = report["_id"]

            with st.expander(
                f"{icon} [{report.get('issue_type', '?')}] "
                f"{report.get('address', 'No address')} "
                f"— {report.get('created_at', '')}"
            ):
                col_left, col_right = st.columns([2, 1])

                with col_left:
                    st.markdown(f"**Description:** {report.get('description', '—')}")
                    st.markdown(f"**Reporter:** {report.get('reporter_name', 'Anonymous')}")
                    st.markdown(f"**Current Status:** {report.get('status', '—')}")

                    if report.get("latitude") or report.get("longitude"):
                        st.markdown(
                            f"**Coordinates:** {report.get('latitude')}, {report.get('longitude')}"
                        )

                    if report.get("image_filename"):
                        st.markdown(f"**Image:** `{report.get('image_filename')}`")

                with col_right:
                    st.markdown("**Update Status:**")
                    status_options = ["Pending", "In Progress", "Resolved"]
                    current_index = (
                        status_options.index(report.get("status", "Pending"))
                        if report.get("status") in status_options
                        else 0
                    )

                    new_status = st.selectbox(
                        "Status",
                        options=status_options,
                        index=current_index,
                        key=f"status_{report_id}",
                        label_visibility="collapsed",
                    )

                    if st.button("💾 Save Status", key=f"save_{report_id}"):
                        if update_report_status(report_id, new_status):
                            st.success(f"Status updated to '{new_status}'")
                            st.rerun()
                        else:
                            st.error("Failed to update status.")

                    st.markdown("---")

                    if st.button("🗑️ Delete Report", key=f"delete_{report_id}", type="secondary"):
                        if delete_report(report_id):
                            st.success("Report deleted.")
                            st.rerun()
                        else:
                            st.error("Failed to delete report.")
    else:
        st.info("No reports match your current filters.")

except Exception as e:
    st.error(f"❌ Could not connect to database: {e}")
    st.caption("Make sure MongoDB is running locally.")

st.markdown("---")
st.subheader("🤖 AI Classification (Phase 3 Preview)")
st.markdown(
    "In the next phase, a **CNN model (MobileNetV2)** will automatically classify "
    "uploaded images into one of three categories: **Pothole**, **Streetlight**, or "
    "**Trash/Illegal Dump**. Confidence scores will appear alongside each report."
)
