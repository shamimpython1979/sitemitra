import streamlit as st
import datetime
import os

st.set_page_config(page_title="SiteMitra - SMART", page_icon="🏗️")

# --- 1. LOCK SCREEN ---
st.title("🏗️ SiteMitra - SMART")

if "unlocked" not in st.session_state:
    st.session_state.unlocked = False

if not st.session_state.unlocked:
    st.subheader("🔒 Login Karo")
    pwd = st.text_input("Password Dalo", type="password")
    if st.button("Unlock Karo"):
        if pwd == "shamim@123":
            st.session_state.unlocked = True
            st.rerun()
        else:
            st.error("Galat Password!")
    st.stop()

# --- 2. TRIAL + PAY SYSTEM ---
# Trial start date file
TRIAL_FILE = "trial_start.txt"
PAID_FILE = "paid_until.txt"

if not os.path.exists(TRIAL_FILE):
    with open(TRIAL_FILE, "w") as f:
        f.write(str(datetime.date.today()))

with open(TRIAL_FILE) as f:
    trial_start = datetime.date.fromisoformat(f.read().strip())

today = datetime.date.today()
trial_end = trial_start + datetime.timedelta(days=15)
days_left = (trial_end - today).days

paid_until = None
if os.path.exists(PAID_FILE):
    with open(PAID_FILE) as f:
        try:
            paid_until = datetime.date.fromisoformat(f.read().strip())
        except:
            paid_until = None

is_paid = paid_until and paid_until >= today

if not is_paid and days_left < 0:
    st.error("⛔ Trial Khatam Ho Gaya!")
    st.subheader("Continue karne ke liye 199 rs Pay Karo - 1 Saal Ke Liye")
    st.info("UPI ID: shamim.edmac@okaxis")
    st.write("1. UPI App se 199 rs bhejo")
    st.write("2. UTR / Transaction ID yaha dalo")
    utr = st.text_input("UTR Number Dalo (12 Digit)")
    if st.button("Payment Verify Karo"):
        if len(utr.strip()) >= 6:
            new_paid = today + datetime.timedelta(days=365)
            with open(PAID_FILE, "w") as f:
                f.write(str(new_paid))
            st.success(f"Payment Ho Gaya! Ab 1 Saal tak chalega - {new_paid} tak")
            st.rerun()
        else:
            st.error("Sahi UTR Dalo")
    st.stop()

if is_paid:
    st.success(f"✅ Paid Plan Active - {paid_until} tak chalega")
else:
    st.warning(f"🎁 Trial Chal Raha Hai - {days_left} Din Baki Hai")

# --- 3. TERA PURANA APP YAHASE ---
st.subheader("Aaj Ka Dashboard")
st.write("Yaha tera purana SiteMitra ka kaam aayega")

st.subheader("Naya Labour Jodo")
naam = st.text_input("Naam")
phone = st.text_input("Phone Number")
if st.button("Labour Add Karo"):
    if naam:
        st.success(f"{naam} Add Ho Gaya!")
    else:
        st.error("Naam Dalo")
