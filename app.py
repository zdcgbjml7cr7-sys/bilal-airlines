import streamlit as st
import pandas as pd
from supabase import create_client
from datetime import datetime
import hmac

st.set_page_config(
    page_title="Bilal Airlines",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {background: #f5f7fb;}
    [data-testid="stHeader"] {background: rgba(255,255,255,0.85);}
    .hero {
        background: linear-gradient(120deg,#10243b,#174c70);
        padding: 2rem; border-radius: 18px; color: white; margin-bottom: 1rem;
    }
    .hero h1 {color:white; margin:0;}
    .hero p {color:#d7e6f2; margin-bottom:0;}
    div[data-testid="stMetric"] {
        background:white; padding:16px; border-radius:14px;
        border:1px solid #e7ebf2;
    }
    .small-note {color:#64748b; font-size:0.9rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_supabase():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SERVICE_ROLE_KEY"]
    )

def db_ready():
    return (
        "SUPABASE_URL" in st.secrets
        and "SUPABASE_SERVICE_ROLE_KEY" in st.secrets
    )

def fetch_passengers():
    response = (
        get_supabase().table("passengers")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return pd.DataFrame(response.data or [])

def money(value):
    try:
        return f"${float(value):,.2f}"
    except (TypeError, ValueError):
        return "$0.00"

st.markdown("""
<div class="hero">
    <h1>✈️ BILAL AIRLINES</h1>
    <p>Professional Passenger & Booking Management</p>
</div>
""", unsafe_allow_html=True)

if not db_ready():
    st.error("Database setup is not complete. Add your Supabase credentials to Streamlit Secrets.")
    st.info("Follow the setup instructions in README.md.")
    st.stop()

try:
    db = get_supabase()
    # Verify the database connection and table.
    db.table("passengers").select("id").limit(1).execute()
except Exception as error:
    st.error("Could not connect to the database. Check your Supabase URL, key, and SQL setup.")
    st.caption(str(error))
    st.stop()

page = st.sidebar.radio("MAIN MENU", ["Book a Ticket", "Admin Dashboard"])
st.sidebar.markdown("---")
st.sidebar.caption("Bilal Airlines • First release")

if page == "Book a Ticket":
    st.subheader("Request a Ticket")
    st.write("Complete the form below. Your request will be sent to the airline administration for review.")
    with st.form("booking_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Passenger full name")
            age = st.number_input("Passenger age", min_value=1, max_value=120, value=18, step=1)
        with col2:
            destination = st.text_input("Destination country")
            contact = st.text_input("Contact information (optional)")
        submitted = st.form_submit_button("Submit Booking Request", type="primary", use_container_width=True)

    if submitted:
        clean_name = name.strip()
        clean_destination = destination.strip()
        clean_contact = contact.strip()
        if not clean_name or not clean_destination:
            st.error("Please enter the passenger name and destination.")
        elif "|" in clean_name or "|" in clean_destination:
            st.error("Please remove the | character from the fields.")
        else:
            try:
                db.table("passengers").insert({
                    "name": clean_name,
                    "age": int(age),
                    "destination": clean_destination,
                    "contact": clean_contact or None,
                    "ticket_price": 0,
                    "status": "Pending"
                }).execute()
                st.success("Your booking request was submitted. It is pending administration review.")
            except Exception as error:
                st.error("The request could not be submitted. Please try again later.")
                st.caption(str(error))

    st.markdown("---")
    st.caption("Submitting a request does not mean a flight seat is confirmed or a ticket has been issued.")

else:
    st.subheader("Administrator Login")
    if not st.session_state.get("admin_authenticated", False):
        with st.form("admin_login"):
            password = st.text_input("Admin password", type="password")
            login = st.form_submit_button("Sign in", type="primary")
        if login:
            expected = st.secrets.get("ADMIN_PASSWORD", "")
            if expected and hmac.compare_digest(password, expected):
                st.session_state["admin_authenticated"] = True
                st.rerun()
            else:
                st.error("Incorrect admin password.")
        st.stop()

    top1, top2 = st.columns([5, 1])
    with top1:
        st.success("Administrator access")
    with top2:
        if st.button("Log out"):
            st.session_state["admin_authenticated"] = False
            st.rerun()

    try:
        df = fetch_passengers()
    except Exception as error:
        st.error("Could not load passenger records.")
        st.caption(str(error))
        st.stop()

    if df.empty:
        st.info("No booking requests or passengers have been added yet.")
    else:
        total_people = len(df)
        total_revenue = pd.to_numeric(df["ticket_price"], errors="coerce").fillna(0).sum()
        pending = int((df["status"] == "Pending").sum())
        approved = int((df["status"] == "Approved").sum())

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total passengers", total_people)
        m2.metric("Pending requests", pending)
        m3.metric("Approved", approved)
        m4.metric("Ticket revenue", money(total_revenue))

        st.markdown("### Passenger Records")
        search = st.text_input("Search by name or destination")
        view = df.copy()
        if search.strip():
            mask = (
                view["name"].astype(str).str.contains(search, case=False, na=False)
                | view["destination"].astype(str).str.contains(search, case=False, na=False)
            )
            view = view[mask]
        sort_choice = st.selectbox("Sort records", ["Newest first", "Name A-Z", "Lowest price", "Highest price"])
        if sort_choice == "Name A-Z":
            view = view.sort_values("name")
        elif sort_choice == "Lowest price":
            view = view.sort_values("ticket_price")
        elif sort_choice == "Highest price":
            view = view.sort_values("ticket_price", ascending=False)

        display_cols = ["id", "name", "age", "destination", "ticket_price", "status", "created_at"]
        st.dataframe(view[[c for c in display_cols if c in view.columns]], use_container_width=True, hide_index=True)

        csv = view.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Download displayed records (CSV)", csv, "bilal_airlines_passengers.csv", "text/csv")

        st.markdown("---")
        st.markdown("### Update or Delete a Passenger")
        ids = df["id"].tolist()
        selected_id = st.selectbox("Select passenger ID", ids)
        record = df[df["id"] == selected_id].iloc[0]

        with st.form("edit_passenger"):
            c1, c2 = st.columns(2)
            with c1:
                edit_name = st.text_input("Full name", value=str(record["name"]))
                edit_age = st.number_input("Age", min_value=1, max_value=120, value=int(record["age"]))
                edit_destination = st.text_input("Destination", value=str(record["destination"]))
            with c2:
                current_price = float(record["ticket_price"] or 0)
                edit_price = st.number_input("Ticket price (USD)", min_value=0.0, value=current_price, step=10.0)
                statuses = ["Pending", "Approved", "Rejected"]
                current_status = str(record["status"])
                status_index = statuses.index(current_status) if current_status in statuses else 0
                edit_status = st.selectbox("Booking status", statuses, index=status_index)
                edit_contact = st.text_input("Contact", value=str(record.get("contact") or ""))
            save = st.form_submit_button("Save Changes", type="primary")

        if save:
            if not edit_name.strip() or not edit_destination.strip():
                st.error("Name and destination cannot be empty.")
            else:
                try:
                    db.table("passengers").update({
                        "name": edit_name.strip(),
                        "age": int(edit_age),
                        "destination": edit_destination.strip(),
                        "ticket_price": float(edit_price),
                        "status": edit_status,
                        "contact": edit_contact.strip() or None
                    }).eq("id", selected_id).execute()
                    st.success("Passenger record updated.")
                    st.rerun()
                except Exception as error:
                    st.error("Update failed.")
                    st.caption(str(error))

        confirm_delete = st.checkbox("I understand that deleting this record cannot be undone.")
        if st.button("Delete Selected Passenger", type="secondary", disabled=not confirm_delete):
            try:
                db.table("passengers").delete().eq("id", selected_id).execute()
                st.success("Passenger record deleted.")
                st.rerun()
            except Exception as error:
                st.error("Delete failed.")
                st.caption(str(error))

        st.markdown("---")
        st.markdown("### Statistics")
        st.write("Total ticket prices:", money(total_revenue))
        st.write("Average ticket price:", money(total_revenue / total_people if total_people else 0))
        st.write("Most expensive ticket:", money(pd.to_numeric(df["ticket_price"], errors="coerce").fillna(0).max()))
        st.write("Cheapest ticket:", money(pd.to_numeric(df["ticket_price"], errors="coerce").fillna(0).min()))
        by_destination = df.groupby("destination").size().reset_index(name="passengers")
        st.bar_chart(by_destination.set_index("destination"))
