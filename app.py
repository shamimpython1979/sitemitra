import streamlit as st
import pandas as pd
from datetime import date
import os

st.set_page_config(page_title="SiteMitra - Smart", page_icon="🏗️", layout="wide")

# --- BEAUTIFUL DESIGN ---
st.markdown("""
<style>
.main {background-color: #FFF8E1;}
div[data-testid="stMetric"] {background: white; padding: 15px; border-radius: 12px; border-left: 5px solid #FF6D00; box-shadow: 0 2px 8px rgba(0,0,0,0.1);}
.stButton>button {background: #FF6D00; color: white; border-radius: 10px; font-weight: bold; height: 45px;}
h1 {color: #E65100;}
</style>
""", unsafe_allow_html=True)

st.title("🏗️ SiteMitra - SMART")
st.caption("Labour Hazri • Advance • Payment • Report - Sab Ek Jagah")

F1 = "workers.csv"
F2 = "hazri.csv"
F3 = "payment.csv"

for f, cols in [(F1, ["Naam","Phone","Kaam","Rate","Site"]), (F2, ["Date","Naam","Status","OT_Hours","Site"]), (F3, ["Date","Naam","Type","Amount","Remark"])]:
    if not os.path.exists(f):
        pd.DataFrame(columns=cols).to_csv(f, index=False)

workers = pd.read_csv(F1)
hazri = pd.read_csv(F2)
pay = pd.read_csv(F3)

# --- DASHBOARD ---
st.subheader("📊 Aaj Ka Dashboard")
total_workers = len(workers)
today_str = str(date.today())
today_hazri = hazri[hazri["Date"].astype(str)==today_str] if len(hazri)>0 else hazri
present = len(today_hazri[today_hazri["Status"]=="Present"]) if len(today_hazri)>0 else 0
total_adv = pay[pay["Type"]=="Advance"]["Amount"].sum() if len(pay)>0 else 0

c1,c2,c3,c4 = st.columns(4)
c1.metric("👷 Total Labour", total_workers)
c2.metric("✅ Aaj Present", present)
c3.metric("💰 Total Advance", f"₹ {total_adv}")
c4.metric("🏗️ Sites", workers["Site"].nunique() if len(workers)>0 else 0)

menu = st.sidebar.radio("MENU", ["👷 Labour Add Karo", "📋 Hazri Lagao", "💰 Advance / Payment", "📊 Worker Hisab + WhatsApp Report"])
if menu == "👷 Labour Add Karo":
    st.header("👷 Naya Labour Jodo")
    n = st.text_input("Naam *")
    ph = st.text_input("Phone")
    k = st.selectbox("Kaam", ["Mistri","Helper","Mivan","Steel","Shuttering","Plaster","Carpenter","Bar Bender"])
    r = st.number_input("Daily Rate (Rs)", value=600)
    s = st.selectbox("Site", ["Bldg 1","Bldg 2","Bldg 3","Bldg 4","Podium","Thane Site"])
    if st.button("✅ Labour Save Karo", use_container_width=True):
        if n=="":
            st.error("Naam to daalo bhai!")
        else:
            pd.DataFrame([[n,ph,k,r,s]], columns=["Naam","Phone","Kaam","Rate","Site"]).to_csv(F1, mode='a', header=False, index=False)
            st.success(f"{n} add ho gaya!")
            st.rerun()
    st.dataframe(workers, use_container_width=True)

elif menu == "📋 Hazri Lagao":
    st.header("📋 Aaj Ki Hazri")
    if len(workers)==0:
        st.warning("Pehle Labour Add karo!")
    else:
        d = st.date_input("Date", date.today())
        for idx, row in workers.iterrows():
            col1, col2, col3 = st.columns([2,2,1])
            with col1: st.write(f"**{row['Naam']}** - {row['Kaam']} - ₹{row['Rate']}")
            with col2:
                status = st.selectbox(f"Status {row['Naam']}", ["Present","Half Day","Absent"], key=f"s{idx}")
            with col3:
                ot = st.number_input(f"OT {row['Naam']}", value=0, key=f"ot{idx}")
            if st.button(f"Save - {row['Naam']}", key=f"b{idx}"):
                pd.DataFrame([[d, row['Naam'], status, ot, row['Site']]], columns=["Date","Naam","Status","OT_Hours","Site"]).to_csv(F2, mode='a', header=False, index=False)
                st.success(f"{row['Naam']} - {status} save!")
        st.divider()
        st.dataframe(hazri, use_container_width=True)

elif menu == "💰 Advance / Payment":
    st.header("💰 Advance / Payment Do")
    if len(workers)==0:
        st.warning("Pehle Labour Add karo!")
    else:
        d = st.date_input("Date", date.today())
        naam = st.selectbox("Kisko Dena Hai?", workers["Naam"].tolist())
        typ = st.selectbox("Type", ["Advance","Khoraki","Full Payment","OT Payment"])
        amt = st.number_input("Amount (Rs)", value=500)
        rem = st.text_input("Remark", placeholder="Jaise - Hafta advance")
        if st.button("💰 Save Payment", use_container_width=True):
            pd.DataFrame([[d, naam, typ, amt, rem]], columns=["Date","Naam","Type","Amount","Remark"]).to_csv(F3, mode='a', header=False, index=False)
            st.success(f"{naam} ko ₹{amt} {typ} save ho gaya!")
    st.dataframe(pay, use_container_width=True)

else:
    st.header("📊 Worker Ka Poora Hisab")
    if len(workers)==0:
        st.warning("Pehle Labour Add karo!")
    else:
        sel = st.selectbox("Worker Chunno", workers["Naam"].tolist())
        w = workers[workers["Naam"]==sel].iloc[0]
        rate = float(w["Rate"])
        my_hazri = hazri[hazri["Naam"]==sel]
        present_days = len(my_hazri[my_hazri["Status"]=="Present"])
        half_days = len(my_hazri[my_hazri["Status"]=="Half Day"])
        total_ot = my_hazri["OT_Hours"].sum() if len(my_hazri)>0 else 0
        earned = present_days*rate + half_days*rate/2 + total_ot*(rate/8)
        my_pay = pay[pay["Naam"]==sel]
        total_paid = my_pay["Amount"].sum() if len(my_pay)>0 else 0
        balance = earned - total_paid

        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Present", f"{present_days} + {half_days} Half")
        c2.metric("Kamaya", f"₹ {earned:.0f}")
        c3.metric("Diya", f"₹ {total_paid:.0f}")
        c4.metric("Baki Dena Hai", f"₹ {balance:.0f}")

        st.subheader("WhatsApp Pe Bhejne Wala Hisab")
        msg = f"""*SiteMitra - Hisab*
Worker: {sel}
Kaam: {w['Kaam']}
Present: {present_days} din, Half: {half_days}
OT: {total_ot} hrs
Total Kamaya: Rs {earned:.0f}
Total Diya: Rs {total_paid:.0f}
*Baki Dena Hai: Rs {balance:.0f}*
- Thane Site"""
        st.code(msg)
        st.info("Is msg ko copy karke WhatsApp pe bhej de. Labour ko sab samajh aa jayega.")
        st.dataframe(my_hazri, use_container_width=True)
        st.dataframe(my_pay, use_container_width=True)