import streamlit as st
import os
from google_play_scraper import app as get_playstore_details
from difflib import SequenceMatcher
try:
    from androguard.core.apk import APK 
except:
    from androguard.core.bytecodes.apk import APK

# --- UI Setup ---
st.set_page_config(page_title="App Authenticity Checker", page_icon="🛡️")
st.title("🛡️ APK Authenticity Auditor")
st.markdown("Developed by **Abhay Krishna MU**")
st.divider()

def get_similarity(a, b):
    return SequenceMatcher(None, str(a).lower(), str(b).lower()).ratio()

# --- File Uploader ---
uploaded_file = st.file_uploader("Upload an APK file from your system", type=["apk"])

if uploaded_file is not None:
    # Save temp file to analyze
    with open("temp.apk", "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    with st.spinner('Analyzing security metadata...'):
        try:
            # 1. Local Analysis
            local_apk = APK("temp.apk")
            local_name = local_apk.get_app_name()
            package_id = local_apk.get_package()
            
            # 2. Play Store Fetch
            try:
                official_data = get_playstore_details(package_id)
                official_name = official_data.get('title', 'Unknown')
                
                # 3. Scoring
                score = get_similarity(local_name, official_name)
                
                # --- Results Display ---
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Local Name", local_name)
                with col2:
                    st.metric("Official Name", official_name, f"{score*100:.1f}% Match")

                if score < 0.85:
                    st.error("❌ VERDICT: SUSPICIOUS. Name mismatch detected.")
                else:
                    st.success("✅ VERDICT: Metadata matches official records.")
                    
            except Exception:
                st.warning("🚨 CRITICAL: This app is NOT found on the Play Store!")
                st.info("Verdict: Likely a Malware or Pirated clone.")

        except Exception as e:
            st.error(f"Analysis failed: {e}")
    
    os.remove("temp.apk") # Clean up

# --- Footer Disclaimer ---
st.divider()
st.caption("⚠️ DISCLAIMER: Educational use only. No guarantee of safety. Use at your own risk.")