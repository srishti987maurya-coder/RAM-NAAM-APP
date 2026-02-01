import streamlit as st
import pandas as pd
import os
from datetime import datetime
import random

# --- डेटाबेस सेटअप ---
DB_FILE = "ram_seva_data.csv"
ADMIN_NUMBER = "9999" # अपना नंबर यहाँ बदलें

def load_db():
    if os.path.exists(DB_FILE):
        try:
            df = pd.read_csv(DB_FILE, dtype={'Phone': str})
            # एरर से बचने के लिए कॉलम चेक
            if 'Today_Count' not in df.columns: df['Today_Count'] = 0
            if 'Total_Counts' not in df.columns: df['Total_Counts'] = 0
            return df
        except: pass
    return pd.DataFrame(columns=["Phone", "Name", "Total_Counts", "Last_Active", "Today_Count"])

def save_db(df):
    df.to_csv(DB_FILE, index=False)

st.set_page_config(page_title="श्री राम धाम", page_icon="🚩", layout="centered")

# --- सुंदर डिज़ाइन (UI) ---
st.markdown("""
    <style>
    .stApp { background: #FFF5E6; }
    .shri-ram-header {
        background: linear-gradient(135deg, #FF4D00 0%, #FF9933 100%);
        color: white; padding: 40px 20px; border-radius: 0px 0px 30px 30px;
        text-align: center; font-size: 45px; font-weight: 900;
        margin: -60px -20px 30px -20px; border-bottom: 5px solid #FFD700;
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
    .date-badge {
        background: #FF9933; color: white; padding: 10px 25px;
        border-radius: 50px; font-weight: bold; font-size: 18px;
        display: inline-block; margin: 20px 0;
    }
    .stat-card {
        background: #ffffff; padding: 25px; border-radius: 20px;
        text-align: center; width: 100%; box-shadow: 0 10px 25px rgba(0,0,0,0.08);
        border: 1px solid #FFE0B2;
    }
    .stat-card h1 { color: #FF4D00; font-size: 42px; margin: 5px 0; }
    </style>
    """, unsafe_allow_html=True)

df = load_db()
today_str = datetime.now().strftime("%Y-%m-%d")
display_date = datetime.now().strftime("%A, %d %B %Y")

# कैलेंडर डेटा
calendar_data = {
    "राम उत्सव 🚩": ["राम नवमी - 27 मार्च", "हनुमान जयंती - 12 अप्रैल", "विजयादशमी - 20 अक्टूबर", "दीपावली - 9 नवंबर"],
    "मुख्य एकादशी 🙏": ["षटतिला एकादशी - 14 जनवरी", "जया एकादशी - 29 जनवरी", "आमलकी एकादशी - 14 मार्च"],
    "पावन व्रत 🌙": ["महाशिवरात्रि - 15 फरवरी", "होली - 14 मार्च", "गणेश चतुर्थी - 27 अगस्त"]
}

if 'user_session' not in st.session_state:
    st.session_state.user_session = None

# --- लॉगिन ---
if not st.session_state.user_session:
    st.markdown("<div class='shri-ram-header'>🚩 श्री राम धाम 🚩</div>", unsafe_allow_html=True)
    u_name = st.text_input("अपना पावन नाम लिखें")
    u_phone = st.text_input("मोबाइल नंबर")
    if st.button("प्रवेश करें"):
        if u_name and u_phone:
            st.session_state.user_session = u_phone
            if u_phone not in df['Phone'].values:
                new_user = pd.DataFrame([[u_phone, u_name, 0, today_str, 0]], columns=df.columns)
                df = pd.concat([df, new_user], ignore_index=True)
                save_db(df)
            st.rerun()

# --- मुख्य ऐप ---
else:
    st.markdown("<div class='shri-ram-header'>🚩 श्री राम धाम 🚩</div>", unsafe_allow_html=True)
    st.markdown(f"<div style='text-align:center;'><span class='date-badge'>🗓️ {display_date}</span></div>", unsafe_allow_html=True)

    user_idx = df[df['Phone'] == st.session_state.user_session].index[0]
    
    # डेली रिसेट
    if df.at[user_idx, 'Last_Active'] != today_str:
        df.at[user_idx, 'Today_Count'] = 0
        df.at[user_idx, 'Last_Active'] = today_str
        save_db(df)

    st.markdown(f"<h3 style='text-align:center;'>जय श्री राम, {df.at[user_idx, 'Name']}!</h3>", unsafe_allow_html=True)

    # डैशबोर्ड - केवल जाप होने पर ही कुल संख्या दिखेगी
    today_total = int(df.at[user_idx, 'Today_Count'])
    total_jap = int(df.at[user_idx, 'Total_Counts'])

    if today_total > 0:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"<div class='stat-card'><p>आज की माला</p><h1>{today_total // 108}</h1></div>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"<div class='stat-card'><p>जीवनकाल के कुल जाप</p><h1>{total_jap}</h1></div>", unsafe_allow_html=True)
    else:
        st.info("आज की सेवा प्रारंभ करें...")

    st.write("---")

    # --- सुधार और एंट्री सेक्शन ---
    st.subheader("📝 सेवा दर्ज करें या सुधारें")
    st.write("सुझाव: यदि संख्या घटानी हो (जैसे 20 माला से 19), तो बस यहाँ नई संख्या लिखकर अपडेट करें।")
    
    entry_type = st.radio("प्रकार चुनें:", ["जाप की संख्या (Counts)", "पूरी माला (Malas)"], horizontal=True)
    
    if entry_type == "जाप की संख्या (Counts)":
        new_val = st.number_input("आज के कुल जाप:", min_value=0, step=1, value=today_total)
        final_today = new_val
    else:
        new_val = st.number_input("आज की कुल माला:", min_value=0, step=1, value=today_total // 108)
        final_today = new_val * 108

    if st.button("डाटा अपडेट करें"):
        # सुधार लॉजिक (Rectification)
        old_today = df.at[user_idx, 'Today_Count']
        df.at[user_idx, 'Total_Counts'] = (df.at[user_idx, 'Total_Counts'] - old_today) + final_today
        df.at[user_idx, 'Today_Count'] = final_today
        df.at[user_idx, 'Last_Active'] = today_str
        save_db(df)
        st.success("आपकी सेवा सफलतापूर्वक अपडेट कर दी गई है!")
        st.rerun()

    st.write("---")

    # --- वार्षिक कैलेंडर ---
    st.subheader("📅 पावन वार्षिक कैलेंडर 2026")
    tabs = st.tabs(list(calendar_data.keys()))
    for i, tab in enumerate(tabs):
        with tab:
            for event in calendar_data[list(calendar_data.keys())[i]]:
                st.markdown(f"🔸 **{event}**")

    if st.sidebar.button("लॉगआउट"):
        st.session_state.user_session = None
        st.rerun()