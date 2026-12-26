"""Login, doctor list, appointment and admin pages."""
import datetime as dt
import os
import streamlit as st
import db

STATUSES = ["Pending", "Approved", "Rescheduled", "Rejected", "Completed"]

def sign_in_form(key, roles):
    with st.form(key):
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            user = db.login(u, p)
            if user and user["role"] in roles:
                st.session_state.user = user
                st.rerun()
            st.error("Wrong username or password for this login.")

def logged_in():
    user = st.session_state.get("user")
    if not user:
        return False
    st.success(f"Logged in as {user['name']}")
    if st.button("Log out"):
        st.session_state.clear()
        st.rerun()
    return True

def account_page():
    st.subheader("Login / Register")
    if logged_in():
        return
    sign_in, register = st.tabs(["Log in", "Create account"])
    with sign_in:
        sign_in_form("login", ["patient", "admin"])
    with register, st.form("register"):
        name = st.text_input("Full name")
        phone = st.text_input("Mobile number (10 digits)")
        u = st.text_input("Choose a username")
        p = st.text_input("Choose a password (8+ characters)", type="password")
        if st.form_submit_button("Create account"):
            if not (name.strip() and u.strip() and len(p) >= 8 and phone.isdigit() and len(phone) == 10):
                st.error("Fill every field, with a 10-digit mobile number and 8+ character password.")
            elif db.create_user(u, p, name.strip(), phone):
                st.success("Account created. You can log in now.")
            else:
                st.error("That username is taken.")

def doctor_login_page():
    st.subheader("Doctor login")
    st.caption("Doctor accounts are created by the admin.")
    sign_in_form("doctor_login", ["doctor"])

def doctors_page():
    st.subheader("Skin doctors in Hubballi")
    st.caption("Please call to confirm timings. This list is not an endorsement.")
    for d in db.run("SELECT * FROM doctors ORDER BY id"):
        with st.container(border=True):
            st.markdown(f"**{d['name']}**  \n{d['clinic']}, {d['area']}  \n📞 [{d['phone']}](tel:{d['phone'].replace(' ', '')})")

def appointment_page():
    user = st.session_state.get("user")
    st.subheader("Request an appointment")
    if not user or user["role"] != "patient":
        st.info("Please log in as a patient on the Login / Register page to request an appointment.")
        return
    doctors = {f"{d['name']} ({d['clinic']})": d["id"] for d in db.run("SELECT * FROM doctors")}
    last = st.session_state.get("last_scan")
    with st.form("appointment", clear_on_submit=True):
        doctor = st.selectbox("Doctor", list(doctors))
        date = st.date_input("Preferred date", min_value=dt.date.today())
        symptoms = st.text_area("Describe the problem (since when, itching, pain)")
        use_last = bool(last) and st.checkbox(f"Attach my last scanned photo ({last['prediction']})", value=True)
        photo = st.file_uploader("Or upload a photo", type=["jpg", "jpeg", "png"])
        consent = st.checkbox("I agree that my photo and details are saved for the doctor to examine")
        if st.form_submit_button("Send request"):
            data = photo.getvalue() if photo else (last["image"] if use_last else None)
            if not consent:
                st.error("Please tick the consent box.")
            else:
                try:
                    image = db.save_image(data) if data else ""
                except OSError:
                    st.error("That file is not a readable image.")
                    return
                prediction = last["prediction"] if use_last and not photo else ""
                db.run("INSERT INTO appointments(user_id,doctor_id,preferred_date,symptoms,image,prediction) VALUES(?,?,?,?,?,?)",
                       (user["id"], doctors[doctor], str(date), symptoms, image, prediction))
                st.success("Request sent. Check its status below.")

    st.subheader("My appointments")
    rows = db.run("""SELECT a.*, d.name doctor, d.phone dphone FROM appointments a
                     JOIN doctors d ON d.id=a.doctor_id WHERE user_id=? ORDER BY a.id DESC""", (user["id"],))
    if not rows:
        st.info("No appointment requests yet.")
    for a in rows:
        with st.container(border=True):
            st.markdown(f"**#{a['id']} {a['doctor']}**, {a['status']}  \nPreferred: {a['preferred_date']}  \nClinic phone: {a['dphone']}")
            if a["appt_date"]:
                st.write(f"Appointment: {a['appt_date']} {a['appt_time']}")
            if a["note"]:
                st.text("Message: " + a["note"])

def doctor_dashboard():
    user = st.session_state.user
    st.subheader(f"Appointment requests for {user['name']}")
    logged_in()
    requests_list(user["doctor_id"])

def admin_page():
    st.subheader("Admin")
    logged_in()
    doctors = {f"{d['name']} ({d['clinic']})": d for d in db.run("SELECT * FROM doctors")}
    with st.expander("Create a doctor login"), st.form("new_doctor", clear_on_submit=True):
        choice = st.selectbox("Doctor", list(doctors))
        u = st.text_input("Username for the doctor")
        p = st.text_input("Password (8+ characters)", type="password")
        if st.form_submit_button("Create"):
            d = doctors[choice]
            if not u.strip() or len(p) < 8:
                st.error("Enter a username and an 8+ character password.")
            elif db.create_user(u, p, d["name"], d["phone"], "doctor", d["id"]):
                st.success("Doctor login created.")
            else:
                st.error("That username is taken.")
    requests_list()

def requests_list(doctor_id=None):
    wanted = st.selectbox("Show", ["All"] + STATUSES)
    rows = db.run("""SELECT a.*, u.name patient, u.phone, d.name doctor FROM appointments a
                     JOIN users u ON u.id=a.user_id JOIN doctors d ON d.id=a.doctor_id
                     ORDER BY a.id DESC""")
    rows = [a for a in rows if wanted in ("All", a["status"])
            and (doctor_id is None or a["doctor_id"] == doctor_id)]
    if not rows:
        st.info("Nothing to show.")
    for a in rows:
        with st.expander(f"#{a['id']} {a['patient']} → {a['doctor']} ({a['status']})"):
            st.write(f"Phone: {a['phone']} | Preferred date: {a['preferred_date']}")
            st.text(a["symptoms"] or "No description given")
            path = os.path.join(db.UPLOADS, a["image"])
            if a["image"] and os.path.isfile(path):
                st.image(path, width=350)
            if a["prediction"]:
                st.caption(f"App's guess (not a diagnosis): {a['prediction']}")
            with st.form(f"update{a['id']}"):
                status = st.selectbox("Status", STATUSES, index=STATUSES.index(a["status"]))
                date = st.text_input("Appointment date (YYYY-MM-DD)", a["appt_date"] or a["preferred_date"])
                time = st.text_input("Time (e.g. 11:30 AM)", a["appt_time"])
                note = st.text_area("Message to patient", a["note"])
                if st.form_submit_button("Save"):
                    db.run("UPDATE appointments SET status=?,appt_date=?,appt_time=?,note=? WHERE id=?",
                           (status, date, time, note, a["id"]))
                    st.rerun()
