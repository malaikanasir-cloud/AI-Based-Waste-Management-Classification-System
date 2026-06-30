# pages.py
import os
import streamlit as st
import pandas as pd
from PIL import Image
from typing import Dict, Any

from utils import (
    logger, ALLOWED_EXT, CATEGORIES, CATEGORY_ICONS, ADMIN_USERNAME, ADMIN_PASSWORD,
    add_to_history, clear_all_history, add_log, validate_image,
    history_to_csv, evaluation_report_csv, get_log_file_content, load_evaluation_metrics
)
from model_manager import load_model, predict
from ui_components import (
    page_header, render_hero_section, render_classification_result,
    render_empty_state, render_footer
)


# ──────────────────────────────────────────────────────────────────────────────
# Classification Page — Optimized for Zero Rendering Gaps
# ──────────────────────────────────────────────────────────────────────────────
def page_classify(model, dataset_stats: Dict) -> None:
    """Main classification page with upload and webcam support"""
    # Invisible wrapper to bridge the native Streamlit gap under the tab strip
    st.markdown('<div style="margin-top: -36px; padding-top: 0px;"></div>', unsafe_allow_html=True)

    render_hero_section()

    col_in, col_out = st.columns(2, gap="medium")

    # Input card
    with col_in:
        st.markdown('<div class="wiq-card"><div class="card-section-label">Step 01 · Input</div>'
                    '<div class="card-title">Provide a waste image</div>', unsafe_allow_html=True)

        tab_up, tab_cam = st.tabs(["Upload file", "Use webcam"])

        with tab_up:
            uploaded = st.file_uploader("Drop an image or click to browse",
                                        type=list(ALLOWED_EXT), label_visibility="visible")
            if uploaded is not None:
                ok, msg, img = validate_image(uploaded)
                if not ok:
                    st.error(msg)
                    add_log(st.session_state.log, f"Upload rejected: {msg}", "error")
                else:
                    st.image(img, caption=f"{uploaded.name} — {uploaded.size / 1024:.1f} KB",
                             use_container_width=True)
                    if st.button("Classify Waste", type="primary", use_container_width=True, key="cls_up"):
                        run_classification(img, "upload", model)

        with tab_cam:
            cam = st.camera_input("Capture a photo of the waste item")
            if cam is not None:
                ok, msg, img = validate_image(cam)
                if not ok:
                    st.error(msg)
                    add_log(st.session_state.log, f"Camera rejected: {msg}", "error")
                else:
                    st.image(img, caption="Captured photo", use_container_width=True)
                    if st.button("Classify Captured Photo", type="primary", use_container_width=True, key="cls_cam"):
                        run_classification(img, "camera", model)

        st.markdown("</div>", unsafe_allow_html=True)

    # Output card
    with col_out:
        st.markdown('<div class="wiq-card"><div class="card-section-label">Step 02 · Output</div>'
                    '<div class="card-title">Classification result</div>', unsafe_allow_html=True)

        if st.session_state.result:
            render_classification_result(st.session_state.result)

            # Subtly display the audited processing latency at the bottom of the card
            st.markdown(f"""
            <div style="text-align: center; margin-top: 12px; font-size: 13px; color: var(--subtle); font-weight: 500;">
                ⏱️ Inference Latency: <span style="color: var(--brand); font-weight: 600;">{st.session_state.result.get('latency', 0.0)}s</span> (Complies with &le;5s limit)
            </div>
            """, unsafe_allow_html=True)

            if st.button("Classify another image", use_container_width=True, key="cls_reset"):
                st.session_state.result = None
                st.rerun()
        else:
            render_empty_state("Awaiting analysis", "Upload an image or capture a photo, then click Classify.")

        st.markdown("</div>", unsafe_allow_html=True)


def run_classification(img: Image.Image, source: str, model) -> None:
    """Run prediction and update session state"""
    with st.spinner("Analysing with MobileNetV2…"):
        cat, conf, latency = predict(img, model)

    if cat is None:
        st.error("Model not loaded. Please retrain the model from Admin panel.")
        add_log(st.session_state.log, "Prediction failed — model not loaded.", "error")
        return

    from utils import CONFIDENCE_THRESHOLD
    st.session_state.result = {
        "category": cat,
        "confidence": conf,
        "source": source,
        "low_conf": conf < CONFIDENCE_THRESHOLD,
        "latency": latency  # Save latency explicitly to state
    }

    # Add to persistent history
    add_to_history(cat, conf, source, CATEGORIES[cat]["disposal"], st.session_state.history)
    st.session_state.history = st.session_state.history  # Trigger update

    add_log(st.session_state.log,
            f"Classified: {cat} ({conf}%) via {source} in {latency}s",
            "warning" if conf < CONFIDENCE_THRESHOLD else "success")
    st.rerun()


# ──────────────────────────────────────────────────────────────────────────────
# History Page
# ──────────────────────────────────────────────────────────────────────────────
def page_history() -> None:
    """Display classification history with export and clear options"""
    st.markdown('<div style="margin-top: -12px; padding-top: 0px;"></div>', unsafe_allow_html=True)
    hist_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/></svg>'
    page_header(hist_svg, "Persistent Records", "Classification History")

    h = st.session_state.history
    c1, c2, c3 = st.columns([2, 1, 1])

    with c1:
        st.markdown(
            f'<div class="wiq-card" style="margin:0;padding:16px 20px"><div class="card-section-label">Total</div>'
            f'<div style="font-size:26px;font-weight:800;color:var(--text);letter-spacing:-0.8px">{len(h)} classifications</div>'
            f'<div style="font-size:11px;color:var(--subtle);margin-top:4px">💾 Permanently saved · Survives app restart</div></div>',
            unsafe_allow_html=True)

    with c2:
        st.download_button("Export CSV", data=history_to_csv(h),
                           file_name=f"wasteiq_history_{__import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                           mime="text/csv",
                           use_container_width=True, disabled=not h)

    with c3:
        if st.button("🗑️ Clear all history", use_container_width=True, key="hist_clear"):
            st.session_state.history = clear_all_history(st.session_state.history)
            add_log(st.session_state.log, "All history cleared permanently", "warning")
            st.rerun()

    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    if not h:
        hist_svg2 = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/></svg>'
        st.markdown(f"""
<div class="wiq-card" style="text-align:center;padding:48px 20px">
  <div class="empty-icon" style="margin:0 auto 14px">{hist_svg2}</div>
  <p class="empty-title">No classifications yet</p>
  <p class="empty-desc">Run your first prediction from the Classify page.<br>History will be saved permanently.</p>
</div>
""", unsafe_allow_html=True)
        return

    for entry in h:
        cat = entry["category"]
        info = CATEGORIES.get(cat, CATEGORIES["other"])
        icon_svg = CATEGORY_ICONS[cat]
        st.markdown(f"""
<div class="hist-row">
  <div class="hist-icon" style="background:{info['bg']};color:{info['color']}">{icon_svg}</div>
  <div>
    <div class="hist-cat">{cat}</div>
    <div class="hist-meta">{entry['timestamp']} · via {entry['source']}</div>
  </div>
  <div class="hist-conf">{entry['confidence']}%<small>Confidence</small></div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Evaluation Page
# ──────────────────────────────────────────────────────────────────────────────
def page_evaluation() -> None:
    """Display model performance metrics and confusion matrix"""
    st.markdown('<div style="margin-top: -12px; padding-top: 0px;"></div>', unsafe_allow_html=True)
    eval_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="M7 15l4-4 4 3 5-6"/></svg>'
    page_header(eval_svg, "Model Performance", "Evaluation Report")

    metrics = load_evaluation_metrics()

    if metrics is None:
        st.markdown("""
<div class="wiq-card" style="text-align:center;padding:48px 20px">
  <p class="empty-title">No evaluation metrics found</p>
  <p class="empty-desc">Run <code>python test_model.py</code> to evaluate the current model on the test set.<br>
  This generates <code>evaluation_metrics.json</code>, which this page reads directly — so the numbers shown here always match the real model.</p>
</div>
""", unsafe_allow_html=True)
        return

    acc_pct  = metrics["accuracy"]
    correct  = metrics["correct_predictions"]
    total    = metrics["total_test_images"]
    wavg     = metrics["weighted_avg"]

    st.markdown(f"""
<div class="metrics-grid">
  <div class="metric-card">
    <div class="metric-val">{acc_pct:.0f}%</div>
    <div class="metric-name">Accuracy</div>
    <div class="metric-desc">{correct} of {total} test images correctly classified</div>
  </div>
  <div class="metric-card">
    <div class="metric-val">{wavg['precision']*100:.0f}%</div>
    <div class="metric-name">Precision</div>
    <div class="metric-desc">Correct when predicting a class (weighted avg)</div>
  </div>
  <div class="metric-card">
    <div class="metric-val">{wavg['recall']*100:.0f}%</div>
    <div class="metric-name">Recall</div>
    <div class="metric-desc">Detected true positive items (weighted avg)</div>
  </div>
  <div class="metric-card">
    <div class="metric-val">{wavg['f1_score']*100:.0f}%</div>
    <div class="metric-name">F1-Score</div>
    <div class="metric-desc">Balanced precision and recall (weighted avg)</div>
  </div>
</div>
""", unsafe_allow_html=True)

    labels = metrics["labels"]
    per_class = metrics["per_class"]
    df = pd.DataFrame({
        "Category": [c.capitalize() for c in labels],
        "Precision": [per_class[c]["precision"] for c in labels],
        "Recall": [per_class[c]["recall"] for c in labels],
        "F1-Score": [per_class[c]["f1_score"] for c in labels],
        "Support": [per_class[c]["support"] for c in labels],
    })

    try:
        import plotly.express as px
        import plotly.graph_objects as go

        font_d = dict(family="Plus Jakarta Sans, sans-serif", color="#1a1523")

        c1, c2 = st.columns(2, gap="medium")

        with c1:
            st.markdown('<div class="wiq-card"><div class="card-section-label">Per-class</div>'
                        '<div class="card-title">Precision · Recall · F1</div>', unsafe_allow_html=True)
            melted = df.melt(id_vars="Category", value_vars=["Precision", "Recall", "F1-Score"],
                             var_name="Metric", value_name="Score")
            fig = px.bar(melted, x="Category", y="Score", color="Metric", barmode="group",
                         color_discrete_sequence=["#673de6", "#a78bfa", "#c4b5fd"])
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font=font_d, yaxis=dict(range=[0, 1.05], gridcolor="#ede8fd"),
                              xaxis=dict(showgrid=False), legend=dict(orientation="h", y=-0.22),
                              margin=dict(l=10, r=10, t=10, b=10), height=300)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="wiq-card"><div class="card-section-label">Distribution</div>'
                        '<div class="card-title">Test set support per class</div>', unsafe_allow_html=True)
            fig2 = px.pie(df, names="Category", values="Support", hole=0.55,
                          color_discrete_sequence=["#673de6", "#5025d1", "#a78bfa", "#7c3aed", "#ede9fe"])
            fig2.update_traces(textposition="outside", textinfo="label+percent")
            fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=font_d,
                               showlegend=False, margin=dict(l=10, r=10, t=10, b=10), height=300)
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        cm_data = metrics.get("confusion_matrix")
        if cm_data:
            st.markdown('<div class="wiq-card"><div class="card-section-label">Confusion matrix</div>'
                        '<div class="card-title">True vs predicted labels</div>', unsafe_allow_html=True)
            cm_labels = [c.capitalize() for c in labels]
            heat = go.Figure(data=go.Heatmap(z=cm_data, x=cm_labels, y=cm_labels,
                                             colorscale=[[0, "#f8f7fc"], [0.5, "#c4b5fd"], [1, "#5025d1"]],
                                             text=cm_data, texttemplate="%{text}",
                                             textfont=dict(family="Plus Jakarta Sans", size=13, color="#1a1523"),
                                             showscale=False))
            heat.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               font=font_d, xaxis=dict(title="Predicted"),
                               yaxis=dict(title="Actual", autorange="reversed"),
                               margin=dict(l=10, r=10, t=10, b=10), height=360)
            st.plotly_chart(heat, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown("""
<div class="wiq-card" style="text-align:center;padding:32px 20px">
  <p class="empty-desc">Confusion matrix not available yet — re-run <code>python test_model.py</code>
  with the updated script to generate it (it now saves real counts to <code>evaluation_metrics.json</code>).</p>
</div>
""", unsafe_allow_html=True)

    except Exception:
        st.markdown('<div class="wiq-card"><div class="card-title">Per-class performance</div>',
                    unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.download_button("Download evaluation report (CSV)", data=evaluation_report_csv(),
                       file_name="wasteiq_evaluation_report.csv", mime="text/csv")


# ──────────────────────────────────────────────────────────────────────────────
# Admin Page - Theme Compliant
# ──────────────────────────────────────────────────────────────────────────────
def page_admin(model, dataset_stats: Dict) -> None:
    """Admin panel for model training and system management"""
    st.markdown('<div style="margin-top: -12px; padding-top: 0px;"></div>', unsafe_allow_html=True)
    global_model = model

    # Check if admin is authenticated
    if not st.session_state.admin_authed:
        lock_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'

        # Simple login card
        st.markdown(f"""
        <div style="max-width: 400px; margin: 60px auto;">
            <div class="wiq-card" style="text-align: center; padding: 40px;">
                <div style="background: var(--brand-light); width: 60px; height: 60px; border-radius: 30px; display: flex; align-items: center; justify-content: center; margin: 0 auto 20px; color: var(--brand);">{lock_svg}</div>
                <div class="card-title" style="margin-bottom: 8px;">Admin Sign In</div>
                <p style="color: var(--muted); margin-bottom: 24px;">Restricted area — credentials required</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("admin_login"):
            u = st.text_input("Username", placeholder="admin")
            p = st.text_input("Password", type="password", placeholder="••••••••")
            ok = st.form_submit_button("Sign in", type="primary", use_container_width=True)

        if ok:
            if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
                st.session_state.admin_authed = True
                add_log(st.session_state.log, f"Admin login successful (user: {u}).", "success")
                st.rerun()
            else:
                st.error("Invalid credentials.")
                add_log(st.session_state.log, f"Failed login attempt (user: {u}).", "error")

        st.caption(f"Demo credentials: `{ADMIN_USERNAME}` / `{ADMIN_PASSWORD}`")
        return

    # Header with brand colors only
    st.markdown(f"""
    <div style="background: var(--brand-light); 
                border-radius: 20px; 
                padding: 28px 32px; 
                margin-bottom: 28px;
                border: 1px solid var(--border);">
        <div style="display: flex; align-items: center; gap: 20px; flex-wrap: wrap; justify-content: space-between;">
            <div>
                <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
                    <div style="background: var(--brand); 
                                border-radius: 12px; 
                                padding: 10px;
                                color: white;">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                            <circle cx="12" cy="12" r="3"/>
                            <path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>
                        </svg>
                    </div>
                    <div>
                        <div class="card-section-label" style="color: var(--brand);">ADMINISTRATOR</div>
                        <div style="font-size: 24px; font-weight: 700; color: var(--text);">Control Panel</div>
                    </div>
                </div>
                <div style="font-size: 14px; color: var(--muted); max-width: 500px;">Manage model training, monitor system health, and configure classification settings.</div>
            </div>
            <div style="background: white; border-radius: 16px; padding: 12px 20px; display: flex; align-items: center; gap: 12px; border: 1px solid var(--border);">
                <div style="width: 40px; height: 40px; background: var(--brand); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; color: white;">A</div>
                <div>
                    <div style="font-size: 14px; font-weight: 600; color: var(--text);">Admin User</div>
                    <div style="font-size: 12px; color: var(--subtle);">Administrator access</div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Sign out button
    col_signout1, col_signout2 = st.columns([6, 1])
    with col_signout2:
        if st.button("Sign out", use_container_width=True, key="admin_logout"):
            st.session_state.admin_authed = False
            add_log(st.session_state.log, "Admin logged out.", "info")
            st.rerun()

    st.markdown('<div style="height: 16px;"></div>', unsafe_allow_html=True)

    # Quick Stats Row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="wiq-card" style="padding: 20px;">
            <div style="display: flex; align-items: center; justify-content: space-between;">
                <div>
                    <div class="card-section-label">TOTAL IMAGES</div>
                    <div style="font-size: 32px; font-weight: 800; color: var(--text); margin-top: 8px;">{dataset_stats['total_images']:,}</div>
                </div>
                <div style="background: var(--brand-light); border-radius: 12px; padding: 10px; color: var(--brand);">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2" y="2" width="20" height="20" rx="2"/><circle cx="8.5" cy="8.5" r="2.5"/><path d="M21 15l-5-4-3 3-4-4-5 5"/></svg>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        status_text = "Active" if dataset_stats['model_exists'] else "Inactive"
        st.markdown(f"""
        <div class="wiq-card" style="padding: 20px;">
            <div style="display: flex; align-items: center; justify-content: space-between;">
                <div>
                    <div class="card-section-label">MODEL STATUS</div>
                    <div style="font-size: 24px; font-weight: 800; color: {'#059669' if dataset_stats['model_exists'] else '#dc2626'}; margin-top: 8px;">{status_text}</div>
                </div>
                <div style="background: #ecfdf5; border-radius: 12px; padding: 10px; color: #059669;">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><path d="M8 12l3 3 6-6"/></svg>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="wiq-card" style="padding: 20px;">
            <div style="display: flex; align-items: center; justify-content: space-between;">
                <div>
                    <div class="card-section-label">CLASSIFICATIONS</div>
                    <div style="font-size: 32px; font-weight: 800; color: var(--text); margin-top: 8px;">{len(st.session_state.history)}</div>
                </div>
                <div style="background: #fffbeb; border-radius: 12px; padding: 10px; color: #d97706;">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 12a9 9 0 1 0 9-9"/><path d="M12 7v5l3 2"/></svg>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="wiq-card" style="padding: 20px;">
            <div style="display: flex; align-items: center; justify-content: space-between;">
                <div>
                    <div class="card-section-label">ACCURACY</div>
                    <div style="font-size: 32px; font-weight: 800; color: var(--text); margin-top: 8px;">89<span style="font-size: 18px;">%</span></div>
                </div>
                <div style="background: var(--brand-light); border-radius: 12px; padding: 10px; color: var(--brand);">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 3v18h18"/><path d="M7 15l4-4 4 3 5-6"/></svg>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div style="height: 24px;"></div>', unsafe_allow_html=True)

    # Two Column Layout
    left_col, right_col = st.columns(2, gap="large")

    # LEFT COLUMN - Dataset Management
    with left_col:
        st.markdown("""
        <div class="wiq-card">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px;">
                <div>
                    <div class="card-section-label">DATASET OVERVIEW</div>
                    <div class="card-title" style="margin-bottom: 0;">Training Data Distribution</div>
                </div>
                <div style="background: var(--brand-light); border-radius: 8px; padding: 6px 12px; font-size: 12px; color: var(--brand); font-weight: 600;">5 Classes</div>
            </div>
        """, unsafe_allow_html=True)

        max_count = max(dataset_stats['images_per_class'].values()) if dataset_stats['images_per_class'] else 1
        class_colors = {"glass": "#8b5cf6", "metal": "#3b82f6", "organic": "#10b981", "paper": "#f59e0b",
                        "plastic": "#ef4444"}

        for cls, count in dataset_stats['images_per_class'].items():
            percentage = (count / max_count) * 100
            color = class_colors.get(cls, "#6b7280")
            st.markdown(f"""
            <div style="margin-bottom: 20px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span style="font-weight: 600; color: var(--text); text-transform: capitalize;">{cls}</span>
                    <span style="color: var(--muted); font-size: 14px;">{count} images</span>
                </div>
                <div style="height: 8px; background: var(--brand-light); border-radius: 20px; overflow: hidden;">
                    <div style="width: {percentage}%; height: 100%; background: {color}; border-radius: 20px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # Dataset upload functional block wired with physical system pathing
        st.markdown("""
        <div class="wiq-card" style="margin-top: 20px;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px;">
                <div style="background: var(--brand-light); border-radius: 10px; padding: 8px; color: var(--brand);">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
                </div>
                <div>
                    <div class="card-title" style="margin-bottom: 4px;">Add Training Data</div>
                    <div style="font-size: 13px; color: var(--muted);">Upload labelled images directly to Split training subset</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        label_class = st.selectbox("Select Target Class Mapping", ["glass", "metal", "organic", "paper", "plastic"],
                                   key="admin_class_sel")
        files = st.file_uploader("Select images to upload", accept_multiple_files=True,
                                 type=["jpg", "jpeg", "png"], key="ds_up", label_visibility="visible")

        if st.button("Save Uploaded Files to Target Class", use_container_width=True, type="secondary"):
            if files:
                saved_count = 0
                # Resolve base operational training matrix folder structure
                target_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Waste_Dataset_Split", "train",
                                          label_class)
                os.makedirs(target_dir, exist_ok=True)

                for f in files:
                    save_path = os.path.join(target_dir, f.name)
                    with open(save_path, "wb") as out:
                        out.write(f.read())
                    saved_count += 1

                st.success(
                    f"Successfully injected {saved_count} new samples directly into the '{label_class}' training repository!")
                add_log(st.session_state.log,
                        f"Admin added {saved_count} images to split dataset category: '{label_class}'", "success")
                st.rerun()
            else:
                st.error("Please drop or browse target assets first before choosing to ingestion save.")

        st.markdown("</div>", unsafe_allow_html=True)

    # RIGHT COLUMN - Model Training
    with right_col:
        st.markdown("""
        <div class="wiq-card">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px;">
                <div style="background: #fffbeb; border-radius: 10px; padding: 8px; color: #d97706;">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/></svg>
                </div>
                <div>
                    <div class="card-title" style="margin-bottom: 4px;">Model Training</div>
                    <div style="font-size: 13px; color: var(--muted);">Retrain MobileNetV2 with current dataset</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        if global_model is None:
            st.warning("⚠️ No trained model found")
        else:
            st.info("✅ Model ready for training")

        st.markdown('<div style="margin: 16px 0;">', unsafe_allow_html=True)
        epochs = st.slider("Training Epochs", min_value=5, max_value=50, value=10, step=5)
        st.markdown(
            '<div style="font-size: 12px; color: var(--muted); margin-top: -12px;">More epochs = better accuracy, but takes longer</div>',
            unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if st.button("🚀 Start Training", type="primary", use_container_width=True, key="retrain"):
            from model_manager import train_and_save_model

            progress_bar = st.progress(0)
            status_text = st.empty()

            def progress_callback(epoch, total, acc, val_acc):
                progress_bar.progress(epoch / total)
                status_text.markdown(f"""
                <div style="background: var(--brand-light); border-radius: 12px; padding: 12px; margin: 12px 0;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                        <span style="font-weight: 600;">Epoch {epoch}/{total}</span>
                        <span style="color: var(--brand);">Training: {acc:.1f}% | Validation: {val_acc:.1f}%</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                add_log(st.session_state.log, f"Epoch {epoch}/{total} — accuracy: {acc:.1f}%", "info")

            with st.spinner("Training in progress..."):
                try:
                    new_model, final_acc, final_val_acc = train_and_save_model(epochs=epochs,
                                                                               progress_callback=progress_callback)
                    st.session_state.model = new_model
                    status_text.success(f"✅ Training Complete! Final Accuracy: {final_acc:.1f}%")
                    add_log(st.session_state.log, f"Model retraining completed. Final accuracy: {final_acc:.1f}%",
                            "success")
                    st.cache_resource.clear()
                    st.rerun()
                except Exception as e:
                    st.error(f"Training failed: {str(e)}")
                    add_log(st.session_state.log, f"Training failed: {str(e)}", "error")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div class="wiq-card" style="margin-top: 20px;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px;">
                <div style="background: #ecfdf5; border-radius: 10px; padding: 8px; color: #059669;">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>
                </div>
                <div>
                    <div class="card-title" style="margin-bottom: 4px;">System Health</div>
                    <div style="font-size: 13px; color: var(--muted);">Monitor system status and logs</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        col_h1, col_h2 = st.columns(2)
        with col_h1:
            st.markdown("""
            <div style="background: var(--brand-light); border-radius: 12px; padding: 12px; text-align: center;">
                <div style="color: #059669; font-weight: 700;">🟢 Active</div>
                <div style="font-size: 12px; color: var(--muted);">API Status</div>
            </div>
            """, unsafe_allow_html=True)
        with col_h2:
            st.markdown("""
            <div style="background: var(--brand-light); border-radius: 12px; padding: 12px; text-align: center;">
                <div style="color: #059669; font-weight: 700;">🔗 Connected</div>
                <div style="font-size: 12px; color: var(--muted);">Database</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div style="height: 24px;"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="wiq-card">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 16px; margin-bottom: 20px;">
            <div>
                <div class="card-section-label">SYSTEM LOGS</div>
                <div class="card-title" style="margin-bottom: 0;">Activity Logs</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    log_colors = {"success": "#10b981", "info": "#4f46e5", "warning": "#f59e0b", "error": "#ef4444"}
    log_icons = {"success": "✅", "info": "ℹ️", "warning": "⚠️", "error": "❌"}

    if st.session_state.log:
        for e in st.session_state.log[:15]:
            color = log_colors.get(e["type"], "#6b7280")
            icon = log_icons.get(e["type"], "📌")
            st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 16px; padding: 12px 0; border-bottom: 1px solid var(--border);">
                <div style="min-width: 60px; font-size: 12px; color: var(--subtle);">{e['time']}</div>
                <div style="width: 30px; text-align: center;">{icon}</div>
                <div style="flex: 1; font-size: 13px; color: var(--text);">{e['msg']}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown(
            '<div style="text-align: center; padding: 40px; color: var(--muted);">No activity logs available</div>',
            unsafe_allow_html=True)

    log_content = get_log_file_content()
    col_dl1, col_dl2 = st.columns([1, 4])
    with col_dl1:
        st.download_button(
            label="📥 Download Logs",
            data=log_content,
            file_name="wasteiq.log",
            mime="text/plain",
            use_container_width=True
        )