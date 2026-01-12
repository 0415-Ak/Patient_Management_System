import streamlit as st
import requests
import pandas as pd

BASE_URL = "http://backend:8000"


st.set_page_config(page_title="Patient Management System", layout="wide")

st.title("🏥 Patient Management System")

menu = st.sidebar.selectbox(
    "Select Operation",
    ["View All Patients", "View Patient", "Add Patient", "Update Patient", "Delete Patient"]
)

# ---------------- VIEW ALL PATIENTS ----------------
if menu == "View All Patients":
    st.subheader("📋 All Patients")

    response = requests.get(f"{BASE_URL}/view")

    if response.status_code == 200:
        data = response.json()
        if data:
            df = pd.DataFrame.from_dict(data, orient="index")
            st.dataframe(df)
        else:
            st.info("No patients found")
    else:
        st.error("Failed to fetch patients")


# ---------------- VIEW SINGLE PATIENT ----------------
elif menu == "View Patient":
    st.subheader("🔍 View Patient Details")

    patient_id = st.text_input("Enter Patient ID (e.g. P001)")

    if st.button("Get Patient"):
        response = requests.get(f"{BASE_URL}/patients/{patient_id}")

        if response.status_code == 200:
            st.json(response.json())
        else:
            st.error("Patient not found")


# ---------------- ADD PATIENT ----------------
elif menu == "Add Patient":
    st.subheader("➕ Add New Patient")

    with st.form("add_patient"):
        pid = st.text_input("Patient ID")
        name = st.text_input("Name")
        city = st.text_input("City")
        age = st.number_input("Age", min_value=1, max_value=120)
        gender = st.selectbox("Gender", ["Male", "Female"])
        height = st.number_input("Height (meters)", min_value=0.5, step=0.01)
        weight = st.number_input("Weight (kg)", min_value=1.0, step=0.5)

        submit = st.form_submit_button("Create Patient")

        if submit:
            payload = {
                "id": pid,
                "name": name,
                "city": city,
                "age": age,
                "gender": gender,
                "height": height,
                "weight": weight
            }

            response = requests.post(f"{BASE_URL}/create", json=payload)

            if response.status_code == 201:
                st.success("Patient created successfully 🎉")
            else:
                st.error(response.json()["detail"])


# ---------------- UPDATE PATIENT ----------------
elif menu == "Update Patient":
    st.subheader("✏️ Update Patient")

    patient_id = st.text_input("Patient ID")

    with st.form("update_patient"):
        name = st.text_input("Name (optional)")
        city = st.text_input("City (optional)")
        age = st.number_input("Age (optional)", min_value=0, max_value=120)
        gender = st.selectbox("Gender (optional)", ["", "Male", "Female"])
        height = st.number_input("Height (optional)", min_value=0.0, step=0.01)
        weight = st.number_input("Weight (optional)", min_value=0.0, step=0.5)

        submit = st.form_submit_button("Update Patient")

        if submit:
            payload = {}

            if name: payload["name"] = name
            if city: payload["city"] = city
            if age > 0: payload["age"] = age
            if gender: payload["gender"] = gender
            if height > 0: payload["height"] = height
            if weight > 0: payload["weight"] = weight

            response = requests.put(
                f"{BASE_URL}/update/{patient_id}",
                json=payload
            )

            if response.status_code == 201:
                st.success("Patient updated successfully ✅")
            else:
                st.error(response.json()["detail"])


# ---------------- DELETE PATIENT ----------------
elif menu == "Delete Patient":
    st.subheader("🗑️ Delete Patient")

    patient_id = st.text_input("Patient ID")

    if st.button("Delete"):
        response = requests.delete(f"{BASE_URL}/delete/{patient_id}")

        if response.status_code == 200:
            st.success("Patient deleted successfully 🗑️")
        else:
            st.error(response.json()["detail"])
