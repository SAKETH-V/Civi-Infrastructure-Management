import streamlit as st

st.set_page_config(
    page_title="Civic Echo",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.sidebar.title("🏙️ Civic Echo")
st.sidebar.markdown("---")
st.sidebar.markdown(
    "A community-powered road and infrastructure reporting system."
)

st.title("Welcome to Civic Echo")
st.markdown(
    """
    Use the **sidebar** to navigate between pages:

    - 🏠 **Home** — Overview and recent reports
    - 📋 **Report Issue** — Submit a new infrastructure issue
    - 🔧 **Admin Dashboard** — Review and manage all reports
    """
)

st.info(
    "Select a page from the left sidebar to get started.",
    icon="👈",
)
