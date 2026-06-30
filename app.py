# app.py
import streamlit as st
import datetime
from typing import Dict, Any

from utils import (
    logger, load_persistent_history, save_persistent_history,
    add_log, CLASS_NAMES
)
from model_manager import load_model, verify_dataset_and_log
from ui_components import (
    inject_custom_css, render_navbar, render_tab_strip, render_footer
)
from pages import page_classify, page_history, page_evaluation, page_admin


# ──────────────────────────────────────────────────────────────────────────────
# Session State Initialization
# ──────────────────────────────────────────────────────────────────────────────
def init_session_state() -> None:
    """Initialize all session state variables"""

    # Load dataset stats
    dataset_stats = verify_dataset_and_log()

    # Load persistent history
    persistent_history = load_persistent_history()

    defaults = {
        "page": "classify",
        "history": persistent_history,
        "result": None,
        "admin_authed": False,
        "dataset_stats": dataset_stats,
        "model": None,  # Will be loaded separately
        "log": [
            {"time": "System", "msg": "WasteIQ platform initialized.", "type": "success"},
            {"time": "System",
             "msg": f"Dataset verified: {dataset_stats['total_images']} total images across {len(CLASS_NAMES)} classes",
             "type": "info"},
            {"time": "System",
             "msg": f"Model file check: {'Found' if dataset_stats['model_exists'] else 'Not found'} - waste_classifier_mobilenetv2.keras",
             "type": "warning" if not dataset_stats['model_exists'] else "success"},
        ],
    }

    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # Load model if not already loaded
    if st.session_state.model is None:
        st.session_state.model = load_model()
        if st.session_state.model is not None:
            add_log(st.session_state.log, "Model loaded successfully", "success")
        else:
            add_log(st.session_state.log, "Model not found. Please retrain from Admin panel.", "warning")

    # Log history loading status
    if len(st.session_state.history) > 0:
        add_log(st.session_state.log, f"Loaded {len(st.session_state.history)} previous classifications from storage",
                "info")


# ──────────────────────────────────────────────────────────────────────────────
# Main App
# ──────────────────────────────────────────────────────────────────────────────
def main() -> None:
    """Main application entry point"""

    # Page config must be first Streamlit command
    st.set_page_config(
        page_title="WasteIQ — AI Waste Classification",
        page_icon="🗑️",
        layout="wide",
        initial_sidebar_state="collapsed",
        menu_items=None
    )

    # Initialize session state
    init_session_state()

    # Inject custom CSS
    inject_custom_css()

    # 🛠️ FIXED: Wrapped Navbar and Tab Strip into a tight zero-gap container
    with st.container():
        render_navbar()
        new_page = render_tab_strip(st.session_state.page)

    if new_page != st.session_state.page:
        st.session_state.page = new_page
        if new_page == "classify":
            st.session_state.result = None
        st.rerun()

    # Main content area with layout shift fix
    st.markdown('<div class="wiq-shell" style="margin-top: 0px; padding-top: 0px;">', unsafe_allow_html=True)

    # Route to appropriate page based on session state
    current_page = st.session_state.page

    if current_page == "classify":
        page_classify(st.session_state.model, st.session_state.dataset_stats)

    elif current_page == "history":
        page_history()

    elif current_page == "evaluation":
        page_evaluation()

    elif current_page == "admin":
        page_admin(st.session_state.model, st.session_state.dataset_stats)

    else:
        page_classify(st.session_state.model, st.session_state.dataset_stats)

    st.markdown("</div>", unsafe_allow_html=True)

    # Render footer
    render_footer()


# ──────────────────────────────────────────────────────────────────────────────
# Run the app
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()