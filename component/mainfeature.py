import streamlit as st
from llm.scamanalyzer import analyze_text_for_scam
from llm.textgenerator import generate_quiz_from_text
import json

def initialize_session_state():
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'view_mode' not in st.session_state:
        st.session_state.view_mode = 'summary'
    # New state for the generated quiz
    if 'show_quiz' not in st.session_state:
        st.session_state.show_quiz = False
    if 'generated_quiz' not in st.session_state:
        st.session_state.generated_quiz = None
    if 'quiz_form_count' not in st.session_state:
        st.session_state.quiz_form_count = 0
    # New state for side-by-side view
    if 'layout_mode' not in st.session_state:
        st.session_state.layout_mode = 'single'  # 'single' or 'side-by-side'
    if 'input_text' not in st.session_state:
        st.session_state.input_text = ""


def display_input_panel():
    """Display the input text panel with synchronized content"""
    st.markdown("### 📝 Input Text")
    
    # Display the input text in a styled container
    if st.session_state.input_text:
        # Show text statistics
        word_count = len(st.session_state.input_text.split())
        char_count = len(st.session_state.input_text)
        st.info(f"📊 Text Statistics: {word_count} words, {char_count} characters")
        
        # Display the text in a proper text area (read-only)
        st.text_area(
            "Input Text Content",
            value=st.session_state.input_text,
            height=300,
            disabled=True,
            help="This is the text you entered for analysis"
        )
        
        # Add edit button
        if st.button("✏️ Edit Text", use_container_width=True):
            st.session_state.layout_mode = 'single'
            st.rerun()
    else:
        st.info("Enter text in the input area to see it displayed here.")


def display_analysis_panel():
    """Display the analysis results panel"""
    st.markdown("### 🔍 Analysis Results")
    
    if st.session_state.analysis_result:
        if st.session_state.show_quiz:
            display_generated_quiz()
        elif st.session_state.view_mode == 'details':
            display_detailed_view()
        else:
            display_summary_view()
    else:
        st.info("Analysis results will appear here after you analyze the text.")


def get_risk_details(likelihood):
    """Returns icon, title, and style class based on the likelihood."""
    likelihood_lower = likelihood.lower()
    if "high" in likelihood_lower:
        return "❗", "High Risk Detected", "high-risk"
    elif "moderate" in likelihood_lower:
        return "☂️", "Moderate Risk Detected", "moderate-risk"
    elif "low" in likelihood_lower:
        return "🍃", "Low Risk Detected", "low-risk"
    else:
        return "ℹ️", f"{likelihood} Detected", "info-risk"

def is_correct_ans(user_choice, correct_answer):
    return user_choice.lower() in correct_answer.lower()

def display_generated_quiz():
    quiz_data = st.session_state.generated_quiz
    if not quiz_data:
        st.warning("Could not generate a quiz for this text.")
        if st.button("⬅️ Back to Analysis"):
            st.session_state.show_quiz = False
            st.rerun()
        return

    # Adjust header size for side-by-side view
    header_size = "#### 🎓 Scenario-Based Quiz" if st.session_state.layout_mode == 'side-by-side' else "### 🎓 Scenario-Based Quiz"
    st.markdown(header_size)
    
    if st.session_state.layout_mode != 'side-by-side':
        st.markdown("Based on the text you provided, here's a new scenario. Test your skills!")
        st.markdown("---")

    ans = quiz_data.get("risk", "N/A")
    qn = quiz_data.get("generated_text", "No scenario was generated.")
    explanation = quiz_data.get("explanation", "No explanation was provided.")

    with st.container(border=True):
        st.markdown("##### Scenario:")
        indented_qn = qn.replace('\\n', '\\n> ')
        st.markdown(f"> {indented_qn}")
        
        if st.session_state.layout_mode != 'side-by-side':
            st.markdown("---")

        form = st.form(key=f"quiz_form_{st.session_state.quiz_form_count}")
        user_choice = form.radio(
            "**Based on the scenario, what is the risk level?**",
            ("High", "Moderate", "Low"),
            horizontal=True
        )
        submitted = form.form_submit_button("✅ Submit Answer")
        
        if submitted:
            if is_correct_ans(user_choice, ans):
                st.success("Correct! Well done.")
                st.balloons()
            else:
                st.error(f"Incorrect. The correct answer is: **{ans.capitalize()}**")
            
            with st.expander("**View Detailed Explanation**", expanded=False):
                st.info(explanation)

    if st.button("⬅️ Back to Analysis", key="back_to_analysis"):
        st.session_state.show_quiz = False
        st.rerun()


def display_summary_view():
    result = st.session_state.analysis_result
    if not result:
        return

    scam_likelihood, risk_type, confidence_score, recommended_actions, _, response_time = result
    
    st.success(f"Analysis completed in {response_time:.2f} seconds.")
    
    # Final CSS adjustments for centering header and styling label
    st.markdown("""
        <style>
            .summary-card {
                border: 1px solid #e0e0e0; 
                border-radius: 8px; 
                padding: 0.75rem 1rem; 
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                margin: 0.5rem 0;
                width: 100%;
                box-sizing: border-box;
            }
            .risk-header { 
                display: flex; 
                align-items: center; 
                justify-content: center; 
                margin: 0.5rem 0; 
                padding: 0;
                width: 100%;
                box-sizing: border-box;
            }
            .risk-icon { font-size: 1.7rem; margin-right: 0.75rem; }
            .risk-header-title { 
                font-size: 1.5rem; 
                font-weight: bold;
                text-align: center;
                margin: 0;
            }
            .high-risk { color: #D32F2F; }
            .moderate-risk { color: #9370DB; } /* Purple */
            .low-risk { color: #388E3C; }
            .info-risk { color: #546E7A; }
            .confidence-section { margin: 0.75rem 0; }
            .confidence-label { font-size: 1.1rem; color: #1976D2; font-weight: bold; margin-bottom: 0.5rem; }
            .confidence-score { font-size: 4rem; font-weight: bold; margin: 0; }
            .actions-title { font-size: 1.2rem; font-weight: bold; margin: 0.75rem 0 0.5rem 0; }
            .action-item { display: flex; align-items: flex-start; margin-bottom: 0.5rem; }
            .action-icon { font-size: 1.2rem; margin-right: 0.75rem; color: #1976D2; }
            .action-text-title { font-weight: bold; margin-bottom: 0.25rem; }
            .action-text-desc { color: #616161; margin: 0; }
            .details-button-container { text-align: right; margin-top: 0.75rem; }
        </style>
    """, unsafe_allow_html=True)
    
    icon, title, risk_style = get_risk_details(scam_likelihood)
    
    with st.container():
        # Start the summary card and immediately include the risk header inside it
        st.markdown(f'''
        <div class="summary-card">
            <div class="risk-header">
                <span class="risk-icon {risk_style}">{icon}</span>
                <span class="risk-header-title {risk_style}">{title}</span>
            </div>
        ''', unsafe_allow_html=True)

        # --- Confidence Score Section ---
        st.markdown('<div class="confidence-section">', unsafe_allow_html=True)
        st.markdown('<div class="confidence-label">Confidence Score</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="confidence-score {risk_style}">{confidence_score}%</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # --- Recommended Actions ---
        st.markdown('<div class="actions-title">Recommended Actions</div>', unsafe_allow_html=True)
        for action in recommended_actions:
            st.markdown(f'''
            <div class="action-item">
                <span class="action-icon">🛡️</span>
                <div>
                    <div class="action-text-title">{action["title"]}</div>
                    <div class="action-text-desc">{action["description"]}</div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
        
        # --- Details Button ---
        st.markdown('<div class="details-button-container">', unsafe_allow_html=True)
        if st.button("Details ↘️", key="details"):
            st.session_state.view_mode = 'details'
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        # Close the summary card
        st.markdown('</div>', unsafe_allow_html=True)


def display_detailed_view():
    result = st.session_state.analysis_result
    if not result:
        return

    _, _, _, _, scam_report, _ = result
    
    st.markdown("""
        <style>
            .detail-section { margin-bottom: 20px; }
            .detail-title { font-size: 1.1rem; font-weight: bold; border-bottom: 2px solid #1976D2; padding-bottom: 5px; margin-bottom: 10px; color: #1976D2; }
            .detail-list { list-style-type: disc; padding-left: 20px; margin-bottom: 10px; }
            .evidence-item { font-family: monospace; background-color: #f5f5f5; padding: 8px; border-radius: 5px; margin-bottom: 8px; font-size: 0.9em; }
        </style>
    """, unsafe_allow_html=True)

    # Adjust header size for side-by-side view
    if st.session_state.layout_mode == 'side-by-side':
        st.markdown("#### Detailed Analysis Report")
    else:
        st.header("Detailed Analysis Report")
        st.markdown("---")

    # Reasons
    st.markdown('<div class="detail-section"><div class="detail-title">Reasons for Analysis</div>', unsafe_allow_html=True)
    reasons_html = "".join([f'<li>{reason}</li>' for reason in scam_report.get("reasons", [])])
    st.markdown(f'<ul class="detail-list">{reasons_html}</ul></div>', unsafe_allow_html=True)

    # Evidence
    st.markdown('<div class="detail-section"><div class="detail-title">Evidence From Text</div>', unsafe_allow_html=True)
    evidence_html = "".join([f'<div class="evidence-item">{item}</div>' for item in scam_report.get("evidence", [])])
    st.markdown(f'{evidence_html}</div>', unsafe_allow_html=True)
    
    # Expanded Next Steps
    st.markdown('<div class="detail-section"><div class="detail-title">Expanded Next Steps</div>', unsafe_allow_html=True)
    steps_html = "".join([f'<li>{step}</li>' for step in scam_report.get("expanded_next_steps", [])])
    st.markdown(f'<ul class="detail-list">{steps_html}</ul></div>', unsafe_allow_html=True)

    if st.button("⬅️ Back", key="back"):
        st.session_state.view_mode = 'summary'
        st.rerun()

def main_feature():
    st.title('🛡️ Scam Detector')
    st.markdown("Paste the text you suspect into the box below and click 'Analyze Text' to check it.")
    
    initialize_session_state()

    st.warning("🚨 **Important Note:** Do not enter any sensitive information.")
    
    # Layout toggle controls
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown("### Layout Options")
    with col2:
        if st.button("📱 Single View", 
                    use_container_width=True,
                    type="primary" if st.session_state.layout_mode == 'single' else "secondary"):
            st.session_state.layout_mode = 'single'
            st.rerun()
    with col3:
        if st.button("🔀 Side-by-Side", 
                    use_container_width=True,
                    type="primary" if st.session_state.layout_mode == 'side-by-side' else "secondary"):
            st.session_state.layout_mode = 'side-by-side'
            st.rerun()
    
    st.markdown("---")
    
    # Input section - show in single mode or when no analysis yet
    if st.session_state.layout_mode == 'single' or not st.session_state.analysis_result:
        st.markdown("### 📝 Enter Text to Analyze")
        user_input = st.text_area(
            "Enter the text to analyze here", 
            height=200, 
            key="user_input",
            value=st.session_state.input_text,
            help="Paste suspicious text here for analysis"
        )
        
        # Update session state when input changes
        if user_input != st.session_state.input_text:
            st.session_state.input_text = user_input
    
    # Action buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔍 Analyze Text", use_container_width=True, type="primary"):
            if st.session_state.input_text:
                with st.spinner("Analyzing... Please wait..."):
                    st.session_state.analysis_result = analyze_text_for_scam(st.session_state.input_text)
                st.session_state.view_mode = 'summary'
                st.session_state.show_quiz = False # Reset quiz view
                st.rerun() # Rerun to show analysis
            else:
                st.error("Please enter some text to analyze.")
    
    with col2:
        if st.session_state.analysis_result:
            if st.session_state.show_quiz:
                if st.button("🔄 New Question", use_container_width=True):
                    with st.spinner("Generating a new scenario..."):
                        st.session_state.generated_quiz = generate_quiz_from_text(st.session_state.input_text)
                        st.session_state.quiz_form_count += 1
                    st.rerun()
            else:
                if st.button("🎓 Learn More", use_container_width=True):
                    st.session_state.show_quiz = True
                    with st.spinner("Generating a new scenario..."):
                        st.session_state.generated_quiz = generate_quiz_from_text(st.session_state.input_text)
                        st.session_state.quiz_form_count += 1
                    st.rerun()

    # Content display based on layout mode
    if st.session_state.analysis_result:
        st.markdown("---")
        
        if st.session_state.layout_mode == 'side-by-side':
            # Side-by-side layout
            st.markdown("### 🔀 Side-by-Side Comparison")
            
            # CSS for synchronized scrolling and responsive design
            st.markdown("""
                <style>
                    .side-by-side-container {
                        display: flex;
                        gap: 20px;
                        margin-top: 20px;
                    }
                    .panel {
                        flex: 1;
                        min-height: 500px;
                        max-height: 600px;
                        overflow-y: auto;
                        border: 1px solid #e0e0e0;
                        border-radius: 8px;
                        padding: 20px;
                        background-color: #fafafa;
                    }
                    .panel::-webkit-scrollbar {
                        width: 8px;
                    }
                    .panel::-webkit-scrollbar-track {
                        background: #f1f1f1;
                        border-radius: 4px;
                    }
                    .panel::-webkit-scrollbar-thumb {
                        background: #c1c1c1;
                        border-radius: 4px;
                    }
                    .panel::-webkit-scrollbar-thumb:hover {
                        background: #a8a8a8;
                    }
                    
                    /* Mobile responsiveness */
                    @media (max-width: 768px) {
                        .side-by-side-container {
                            flex-direction: column;
                            gap: 10px;
                        }
                        .panel {
                            max-height: 400px;
                        }
                    }
                    
                    /* Toggle button for mobile */
                    .mobile-toggle {
                        display: none;
                    }
                    @media (max-width: 768px) {
                        .mobile-toggle {
                            display: block;
                            margin-bottom: 15px;
                        }
                    }
                </style>
            """, unsafe_allow_html=True)
            
            # Use Streamlit columns for side-by-side display
            left_col, right_col = st.columns(2, gap="large")
            
            with left_col:
                display_input_panel()
            
            with right_col:
                display_analysis_panel()
                
        else:
            # Single column layout
            if st.session_state.show_quiz:
                display_generated_quiz()
            elif st.session_state.view_mode == 'details':
                display_detailed_view()
            else:
                display_summary_view()
