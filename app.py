import streamlit as st
import datetime, os, json
import pandas as pd

st.set_page_config(page_title="SiteMitra - SMART", page_icon="🏗️")
st.title("🏗️ SiteMitra - SMART")

# --- DATA FILES FOR PER-USER TRIAL ---
USER_FILE = "users.json"
def load_users():
    if os.path.exists(USER_FILE):
        try: return json.load(open(USER_FILE))
        except: return {}
    return {}
def save_users(d):
    open(USER_FILE,"w").write(json.dumps(d))

users = load_users()

# --- LOGIN WITH PHONE + PASSWORD ---
if "phone" not in st.session_state:
    st.session_state.phone = None

if not st.session_state.phone:
    st.subheader("🔒 Login Karo")
    phone = st.text_input("Apna Phone Number Dalo (10 Digit)")
    pwd = st.text_input("Password Dalo", type="password")
    if st.button("Unlock Karo"):
        if pwd == "shamim@123" and len(phone.strip()) >= 10:
            phone = phone.strip()
            st.session_state.phone = phone
            # Pehli baar aaya to uska Trial aaj se start
            if phone not in users:
                users[phone] = {"trial_start": str(datetime.date.today()), "paid_until": None}
                save_users(users)
            st.rerun()
        else:
            st.error("Phone ya Password Galat Hai! Password: shamim@123")
    st.stop()

phone = st.session_state.phone
user_data = users.get(phone, {"trial_start": str(datetime.date.today()), "paid_until": None})
trial_start = datetime.date.fromisoformat(user_data["trial_start"])
today = datetime.date.today()
trial_end = trial_start + datetime.timedelta(days=15)
days_left = (trial_end - today).days
paid_until = None
if user_data.get("paid_until"):
    try: paid_until = datetime.date.fromisoformat(user_data["paid_until"])
    except: paid_until = None
is_paid = paid_until and paid_until >= today

st.write(f"👤 Login: {phone}")
if st.button("Logout"):
    st.session_state.phone = None
    st.rerun()

# --- PAY WALL - PER USER ---
if not is_paid and days_left < 0:
    st.error("⛔ Tumhara 15 Din Trial Khatam Ho Gaya!")
    st.subheader("Continue karne ke liye 199 rs Pay Karo - 1 Saal Ke Liye")
    st.info("UPI ID: shamim.edmac@okaxis")
    st.write("1. UPI App se 199 rs bhejo")
    st.write("2. UTR Number yaha dalo")
    utr = st.text_input("UTR Number Dalo")
    if st.button("Payment Verify Karo"):
        if len(utr.strip()) >= 6:
            new_paid = today + datetime.timedelta(days=365)
            users[phone]["paid_until"] = str(new_paid)
            save_users(users)
            st.success(f"Ho Gaya! Ab {new_paid} tak chalega - 1 Saal")
            st.rerun()
        else:
            st.error("Sahi UTR Dalo")
    st.stop()

if is_paid:
    st.success(f"✅ Paid Plan Active - {paid_until} tak chalega")
else:
    st.warning(f"🎁 Tumhara Trial Chal Raha Hai - {days_left} Din Baki Hai | Trial Start: {trial_start}")

# --- FULL APP - SAME AS BEFORE ---
if "labours" not in st.session_state: st.session_state.labours = []
if "hajri" not in st.session_state: st.session_state.hajri = []
if "udhari" not in st.session_state: st.session_state.udhari = []
if "payments" not in st.session_state: st.session_state.payments = []

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "👷 Labour", "📅 Hajri", "💸 Udhari", "💰 Payment / Hisab"])

with tab1:
    st.subheader("Aaj Ka Dashboard")
    site = st.text_input("Aaj Ki Site Ka Naam", value="Site A")
    st.metric("Total Labour", len(st.session_state.labours))
    st.metric("Aaj Hajri", len([h for h in st.session_state.hajri if h['Date']==str(today)]))
    total_udhari = sum([u['Amount'] for u in st.session_state.udhari])
    total_paid = sum([p['Amount'] for p in st.session_state.payments])
    st.metric("Total Udhari", f"Rs {total_udhari}")
    st.metric("Total Payment Diya", f"Rs {total_paid}")
    st.write(f"Site: {site} | Date: {today}")

with tab2:
    st.subheader("Naya Labour Jodo")
    naam = st.text_input("Naam")
    phone2 = st.text_input("Phone Number", key="lp")
    kaam = st.selectbox("Kaam", ["Mason", "Helper", "Carpenter", "Plumber", "Electrician", "Other"])
    daily = st.number_input("Daily Hajri Rate (Rs)", value=500)
    if st.button("Labour Add Karo"):
        if naam:
            st.session_state.labours.append({"Naam":naam, "Phone":phone2, "Kaam":kaam, "Rate":daily})
            st.success(f"{naam} Add Ho Gaya!")
        else:
            st.error("Naam Dalo")
    if st.session_state.labours:
        st.dataframe(pd.DataFrame(st.session_state.labours))

with tab3:
    st.subheader("Hajri Lagao")
    if not st.session_state.labours:
        st.warning("Pehle Labour Add Karo")
    else:
        names = [l['Naam'] for l in st.session_state.labours]
        sel = st.selectbox("Labour Chuno", names)
        status = st.selectbox("Hajri", ["Full Day", "Half Day", "Absent"])
        if st.button("Hajri Save Karo"):
            st.session_state.hajri.append({"Date":str(today), "Naam":sel, "Status":status})
            st.success(f"{sel} - {status} Save Ho Gaya")
        if st.session_state.hajri:
            st.dataframe(pd.DataFrame(st.session_state.hajri))

with tab4:
    st.subheader("Udhari / Advance")
    if not st.session_state.labours:
        st.warning("Pehle Labour Add Karo")
    else:
        names = [l['Naam'] for l in st.session_state.labours]
        sel2 = st.selectbox("Kisko Udhari Diya?", names, key="u1")
        amt_u = st.number_input("Kitna Udhari Diya (Rs)", value=500)
        reason = st.text_input("Kis Liye? (Reason)")
        if st.button("Udhari Add Karo"):
            st.session_state.udhari.append({"Date":str(today), "Naam":sel2, "Amount":amt_u, "Reason":reason})
            st.success("Udhari Save Ho Gayi")
        if st.session_state.udhari:
            st.dataframe(pd.DataFrame(st.session_state.udhari))

with tab5:
    st.subheader("Payment / Hisab")
    if not st.session_state.labours:
        st.warning("Pehle Labour Add Karo")
    else:
        names = [l['Naam'] for l in st.session_state.labours]
        sel3 = st.selectbox("Kisko Payment Diya?", names, key="p1")
        amt_p = st.number_input("Kitna Payment Diya (Rs)", value=1000)
        if st.button("Payment Save Karo"):
            st.session_state.payments.append({"Date":str(today), "Naam":sel3, "Amount":amt_p})
            st.success("Payment Save Ho Gaya")
        if st.session_state.payments:
            st.dataframe(pd.DataFrame(st.session_state.payments))
