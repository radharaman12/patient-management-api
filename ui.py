import os
import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


def api_error_message(response: httpx.Response) -> str:
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        return f"Request failed ({response.status_code})."
    if isinstance(detail, list):
        return "; ".join(item.get("msg", str(item)) for item in detail)
    return str(detail)


def request_api(method: str, path: str, **kwargs) -> httpx.Response | None:
    try:
        with httpx.Client(base_url=API_URL, timeout=5.0) as client:
            return client.request(method, path, **kwargs)
    except httpx.RequestError:
        st.error(
            f"Cannot reach FastAPI at `{API_URL}`. "
            "Start it with: `uvicorn main:app --reload`"
        )
        return None


st.set_page_config(page_title="Patient Management", layout="centered")
st.title("Patient Management")

if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))

view_res = request_api("GET", "/view")
if view_res is None:
    st.stop()

if view_res.status_code != 200:
    st.error(api_error_message(view_res))
    st.stop()

patients: dict[str, dict] = view_res.json()

tab_list, tab_find, tab_add, tab_edit, tab_delete = st.tabs(
    ["Patients", "Find", "Add", "Edit", "Delete"]
)

with tab_list:
    col1, col2 = st.columns(2)
    sort_by = col1.selectbox("Sort by", ["id", "height", "weight", "bmi"])
    order = col2.selectbox("Order", ["asc", "desc"])

    if sort_by == "id":
        items = sorted(patients.items(), key=lambda x: x[0], reverse=(order == "desc"))
        rows = [{"id": pid, **info} for pid, info in items]
    else:
        sort_res = request_api("GET", "/sort", params={"sort_by": sort_by, "order": order})
        if sort_res is None:
            rows = []
        elif sort_res.status_code == 200:
            rows = sort_res.json()
        else:
            st.error(api_error_message(sort_res))
            rows = []

    if rows:
        st.dataframe(rows, hide_index=True, width="stretch")
        st.caption(f"Total patients: {len(rows)}")
    else:
        st.info("No patients found.")

with tab_find:
    search_id = st.text_input("Patient ID", placeholder="e.g. P002").strip()
    if st.button("Search", type="primary"):
        if not search_id:
            st.warning("Enter a patient ID.")
        else:
            res = request_api("GET", f"/patient/{search_id}")
            if res is None:
                pass
            elif res.status_code == 200:
                record = {"id": search_id, **res.json()}
                st.table([{"Field": k, "Value": str(v)} for k, v in record.items()])
            else:
                st.error(api_error_message(res))

with tab_add:
    with st.form("add_patient", clear_on_submit=True):
        pid = st.text_input("ID", placeholder="e.g. P011")
        name = st.text_input("Name")
        city = st.text_input("City")
        age = st.number_input("Age", min_value=1, max_value=119, value=25, step=1)
        gender = st.selectbox("Gender", ["male", "female", "other"])
        height = st.number_input("Height (m)", min_value=0.1, max_value=3.0, value=1.70, step=0.01, format="%.2f")
        weight = st.number_input("Weight (kg)", min_value=0.1, max_value=500.0, value=70.0, step=0.1, format="%.1f")
        submitted = st.form_submit_button("Add Patient", type="primary")

    if submitted:
        pid, name, city = pid.strip(), name.strip(), city.strip()
        if not (pid and name and city):
            st.warning("ID, Name, and City are required.")
        else:
            payload = {
                "id": pid,
                "name": name,
                "city": city,
                "age": int(age),
                "gender": gender,
                "height": float(height),
                "weight": float(weight),
            }
            res = request_api("POST", "/create", json=payload)
            if res is None:
                pass
            elif res.status_code == 201:
                st.session_state["notice"] = f"Added patient {pid}."
                st.rerun()
            else:
                st.error(api_error_message(res))

with tab_edit:
    if not patients:
        st.info("No patients available to edit.")
    else:
        edit_id = st.selectbox(
            "Select patient",
            list(patients.keys()),
            format_func=lambda k: f"{k} — {patients[k]['name']}",
            key="edit_select",
        )
        current = patients[edit_id]
        genders = ["male", "female", "other"]
        gender_idx = genders.index(current["gender"]) if current["gender"] in genders else 0

        with st.form(f"edit_patient_{edit_id}"):
            name = st.text_input("Name", value=current["name"])
            city = st.text_input("City", value=current["city"])
            age = st.number_input("Age", min_value=1, max_value=119, value=int(current["age"]), step=1)
            gender = st.selectbox("Gender", genders, index=gender_idx)
            height = st.number_input("Height (m)", min_value=0.1, max_value=3.0, value=float(current["height"]), step=0.01, format="%.2f")
            weight = st.number_input("Weight (kg)", min_value=0.1, max_value=500.0, value=float(current["weight"]), step=0.1, format="%.1f")
            updated = st.form_submit_button("Save Changes", type="primary")

        if updated:
            name, city = name.strip(), city.strip()
            if not (name and city):
                st.warning("Name and City cannot be empty.")
            else:
                candidate = {
                    "name": name,
                    "city": city,
                    "age": int(age),
                    "gender": gender,
                    "height": float(height),
                    "weight": float(weight),
                }
                changes = {k: v for k, v in candidate.items() if v != current.get(k)}
                if not changes:
                    st.info("No changes to save.")
                else:
                    res = request_api("PUT", f"/edit/{edit_id}", json=changes)
                    if res is None:
                        pass
                    elif res.status_code == 200:
                        st.session_state["notice"] = f"Updated patient {edit_id}."
                        st.rerun()
                    else:
                        st.error(api_error_message(res))

with tab_delete:
    if not patients:
        st.info("No patients available to delete.")
    else:
        del_id = st.selectbox(
            "Select patient",
            list(patients.keys()),
            format_func=lambda k: f"{k} — {patients[k]['name']}",
            key="delete_select",
        )
        if st.button("Delete Patient", type="primary"):
            res = request_api("DELETE", f"/delete/{del_id}")
            if res is None:
                pass
            elif res.status_code == 200:
                st.session_state["notice"] = f"Deleted patient {del_id}."
                st.rerun()
            else:
                st.error(api_error_message(res))
