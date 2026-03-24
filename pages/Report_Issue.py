import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="Report Issue — Civic Echo",
    page_icon="📋",
    layout="wide",
)

st.title("📋 Report an Issue")
st.markdown(
    "Use the form below to report a road or infrastructure problem in your area. "
    "All fields marked with **\\*** are required."
)

st.markdown("---")

with st.form(key="report_form", clear_on_submit=True):
    st.subheader("Issue Details")

    issue_type = st.selectbox(
        "Issue Type *",
        options=["Select...", "Pothole", "Streetlight", "Trash / Illegal Dump"],
        help="Choose the category that best describes the problem.",
    )

    description = st.text_area(
        "Description *",
        placeholder="Describe the issue in as much detail as possible...",
        height=150,
    )

    st.subheader("Location")

    address = st.text_input(
        "Street Address / Location *",
        placeholder="e.g. 123 Main St, near the intersection of Oak Ave",
    )

    col1, col2 = st.columns(2)
    with col1:
        latitude = st.number_input(
            "Latitude (optional)",
            value=0.0,
            format="%.6f",
            step=0.000001,
        )
    with col2:
        longitude = st.number_input(
            "Longitude (optional)",
            value=0.0,
            format="%.6f",
            step=0.000001,
        )

    st.subheader("Photo Evidence")

    uploaded_file = st.file_uploader(
        "Upload an image (optional)",
        type=["jpg", "jpeg", "png"],
        help="A clear photo helps authorities assess the issue faster.",
    )

    if uploaded_file is not None:
        st.image(uploaded_file, caption="Preview of uploaded image", use_column_width=True)

    st.subheader("Reporter Info")

    reporter_name = st.text_input(
        "Your Name (optional)",
        placeholder="Anonymous",
    )

    st.markdown("---")

    submitted = st.form_submit_button(label="Submit Report", type="primary")

    if submitted:
        errors = []

        if issue_type == "Select...":
            errors.append("Please select an issue type.")
        if not description.strip():
            errors.append("Please provide a description.")
        if not address.strip():
            errors.append("Please enter a location.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            try:
                from db import insert_report

                report = {
                    "issue_type": issue_type,
                    "description": description.strip(),
                    "address": address.strip(),
                    "latitude": latitude if latitude != 0.0 else None,
                    "longitude": longitude if longitude != 0.0 else None,
                    "reporter_name": reporter_name.strip() if reporter_name.strip() else "Anonymous",
                    "image_filename": uploaded_file.name if uploaded_file else None,
                }

                report_id = insert_report(report)

                st.success(
                    f"✅ Report submitted successfully! Your report ID is: `{report_id}`"
                )
                st.balloons()

            except Exception as e:
                st.error(f"❌ Failed to save report: {e}")
