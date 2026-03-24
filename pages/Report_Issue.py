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

if "ai_prediction" not in st.session_state:
    st.session_state.ai_prediction = None
if "ai_scores" not in st.session_state:
    st.session_state.ai_scores = {}
if "ai_confidence" not in st.session_state:
    st.session_state.ai_confidence = None

uploaded_file = st.file_uploader(
    "📷 Upload a photo of the issue (optional — AI will auto-classify it)",
    type=["jpg", "jpeg", "png"],
)

if uploaded_file is not None:
    col_img, col_ai = st.columns([1, 1])

    with col_img:
        st.image(uploaded_file, caption="Uploaded photo", use_column_width=True)

    with col_ai:
        st.subheader("🤖 AI Classification")
        with st.spinner("Analysing image with MobileNetV2 CNN..."):
            try:
                from model import predict_image

                image_bytes = uploaded_file.read()
                uploaded_file.seek(0)

                ai_result = predict_image(image_bytes)

                if ai_result.get("error"):
                    st.warning(
                        f"AI classifier note: {ai_result['error']}  \n"
                        "You can still submit the report manually."
                    )
                else:
                    st.session_state.ai_prediction = ai_result["predicted_class"]
                    st.session_state.ai_confidence = ai_result["confidence"]
                    st.session_state.ai_scores = ai_result["all_scores"]

                    st.success(
                        f"**Predicted:** {ai_result['predicted_class']}  \n"
                        f"**Confidence:** {ai_result['confidence']:.1f}%"
                    )

                    if not ai_result.get("is_trained"):
                        st.info(
                            "ℹ️ Model is using initial weights. "
                            "Run `train.py` with your labelled dataset to improve accuracy.",
                            icon="📚",
                        )

                    st.markdown("**Confidence Breakdown:**")
                    for label, score in sorted(ai_result["all_scores"].items(), key=lambda x: -x[1]):
                        st.progress(int(score), text=f"{label}: {score:.1f}%")

            except Exception as e:
                st.warning(f"AI classifier unavailable: {e}")

st.markdown("---")

with st.form(key="report_form", clear_on_submit=True):
    st.subheader("Issue Details")

    type_options = ["Select...", "Pothole", "Streetlight", "Trash / Illegal Dump"]
    ai_suggested = st.session_state.ai_prediction
    default_index = (
        type_options.index(ai_suggested)
        if ai_suggested and ai_suggested in type_options
        else 0
    )

    issue_type = st.selectbox(
        "Issue Type *",
        options=type_options,
        index=default_index,
        help="Auto-filled from AI classifier if a photo was uploaded.",
    )

    if ai_suggested and default_index > 0:
        st.caption(
            f"🤖 AI suggested: **{ai_suggested}** "
            f"({st.session_state.ai_confidence:.1f}% confidence). "
            "You can change this if needed."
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
        latitude = st.number_input("Latitude (optional)", value=0.0, format="%.6f", step=0.000001)
    with col2:
        longitude = st.number_input("Longitude (optional)", value=0.0, format="%.6f", step=0.000001)

    st.subheader("Reporter Info")
    reporter_name = st.text_input("Your Name (optional)", placeholder="Anonymous")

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
                    "ai_prediction": st.session_state.ai_prediction,
                    "ai_confidence": st.session_state.ai_confidence,
                    "ai_all_scores": st.session_state.ai_scores,
                }

                report_id = insert_report(report)

                st.success(f"✅ Report submitted! Your report ID: `{report_id}`")
                st.balloons()

                st.session_state.ai_prediction = None
                st.session_state.ai_confidence = None
                st.session_state.ai_scores = {}

            except Exception as e:
                st.error(f"❌ Failed to save report: {e}")
