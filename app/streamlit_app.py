import pandas as pd
import streamlit as st

import db

st.set_page_config(page_title="Customer Manager", layout="wide", page_icon="👥")


@st.cache_resource
def setup_database() -> bool:
    db.init_db()
    return True


setup_database()

# ---------- Sidebar Navigation ----------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Select Page", ["Manage Customers", "DB Query"])
st.sidebar.divider()
st.sidebar.caption(
    "Demo app: data is stored in a SQLite file and loaded from an Excel sheet. "
    "On the hosted version, changes reset when the app restarts."
)

# ---------- Styling ----------
st.markdown(
    """
    <style>
    .main .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    div[data-testid="stMetric"] {
        border: 1px solid rgba(128,128,128,0.25);
        border-radius: 10px;
        padding: 14px 18px;
    }
    .stButton>button {border-radius: 8px; font-weight: 500;}
    </style>
    """,
    unsafe_allow_html=True,
)


def show_table(frame: pd.DataFrame) -> None:
    """Show a table; fall back to markdown if pyarrow is unavailable (some Windows setups)."""
    try:
        st.dataframe(frame, use_container_width=True, hide_index=True)
    except Exception:
        text = frame.astype(str)
        header = " | ".join(text.columns)
        sep = " | ".join(["---"] * len(text.columns))
        body = "\n".join(" | ".join(r) for r in text.values.tolist())
        st.markdown(f"{header}\n{sep}\n{body}")


def refresh() -> None:
    st.rerun()


if page == "Manage Customers":
    header_col1, header_col2 = st.columns([5, 1])
    with header_col1:
        st.title("👥 Customers Dashboard")
        st.caption("Manage your customer records: search, add, edit and delete.")
    with header_col2:
        st.write("")
        if st.button("🔄 Refresh", use_container_width=True):
            refresh()

    try:
        df = db.list_customers()
    except Exception as exc:
        st.error(f"Unable to load customers: {exc}")
        st.stop()

    if df.empty:
        st.info("No customer records yet. Add one below to get started.")
    else:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Customers", len(df))
        m2.metric("Segments", df["Segment"].nunique())
        m3.metric("Countries", df["Country"].nunique())
        m4.metric("Total Spend", f"{pd.to_numeric(df['TotalSpend'], errors='coerce').sum():,.0f}")

    st.divider()

    # ---------- Search / filter ----------
    search_col, filter_col = st.columns([3, 1])
    with search_col:
        search_term = st.text_input("🔍 Search customers", placeholder="Search by name, email, city, ID...")
    with filter_col:
        segments = sorted(df["Segment"].dropna().unique().tolist()) if not df.empty else []
        segment_filter = st.selectbox("Segment", ["All"] + segments)

    filtered_df = df.copy()
    if search_term:
        mask = filtered_df.astype(str).apply(
            lambda col: col.str.contains(search_term, case=False, na=False, regex=False)
        ).any(axis=1)
        filtered_df = filtered_df[mask]
    if segment_filter != "All":
        filtered_df = filtered_df[filtered_df["Segment"] == segment_filter]

    st.caption(f"Showing {len(filtered_df)} of {len(df)} customers")
    display_cols = [c for c in filtered_df.columns if c != "id"]
    if not filtered_df.empty:
        show_table(filtered_df[display_cols])

    st.divider()

    # ---------- Edit / Delete ----------
    st.subheader("✏️ Edit or Delete a Customer")
    id_options = filtered_df["id"].tolist()
    if id_options:
        selected_id = st.selectbox(
            "Select customer",
            id_options,
            format_func=lambda i: "#{} — {} {} ({})".format(
                i, *filtered_df.loc[filtered_df["id"] == i, ["FirstName", "LastName", "CustomerID"]].iloc[0].fillna("")
            ),
        )
        selected_row = filtered_df[filtered_df["id"] == selected_id].iloc[0]

        with st.form("edit_customer_form"):
            edit_cols = st.columns(3)
            new_values = {}
            for idx, col in enumerate(display_cols):
                value = selected_row[col]
                with edit_cols[idx % 3]:
                    new_values[col] = st.text_input(col, value="" if pd.isna(value) else str(value))

            a1, a2 = st.columns(2)
            with a1:
                update_submitted = st.form_submit_button("💾 Save Changes", use_container_width=True)
            with a2:
                delete_submitted = st.form_submit_button("🗑️ Delete Customer", use_container_width=True)

        if update_submitted:
            try:
                db.update_customer(int(selected_id), new_values)
                st.success("Customer updated.")
                refresh()
            except ValueError as exc:
                st.error(f"Update failed: {exc}")
        if delete_submitted:
            db.delete_customer(int(selected_id))
            st.success("Customer deleted.")
            refresh()
    else:
        st.caption("No customers match the current search.")

    # ---------- Add customer ----------
    st.divider()
    st.subheader("➕ Add Customer")
    with st.form("add_customer", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            first_name = st.text_input("First Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            segment = st.selectbox("Segment", ["Consumer", "Corporate", "Home Office"])
        with c2:
            last_name = st.text_input("Last Name")
            city = st.text_input("City")
            country = st.text_input("Country", value="India")
            orders = st.number_input("Orders", min_value=0, step=1)
        submitted = st.form_submit_button("Add Customer", use_container_width=True)

    if submitted:
        if not first_name or not email:
            st.warning("First Name and Email are required.")
        else:
            db.add_customer(
                {
                    "FirstName": first_name,
                    "LastName": last_name,
                    "Email": email,
                    "Phone": phone,
                    "City": city,
                    "Country": country,
                    "Segment": segment,
                    "Orders": orders,
                }
            )
            st.success("Customer added.")
            refresh()

elif page == "DB Query":
    st.title("🗄️ Database Query Tool")
    st.caption("Run read-only SQL (SELECT) queries on the customers table. Changes are blocked here.")
    st.divider()

    examples = {
        "All customers in India": "SELECT * FROM customers WHERE Country = 'India'",
        "Customers by segment": "SELECT Segment, COUNT(*) AS Customers FROM customers GROUP BY Segment",
        "Top 5 by total spend": "SELECT FirstName, LastName, TotalSpend FROM customers ORDER BY TotalSpend DESC LIMIT 5",
    }
    example = st.selectbox("Example queries", ["(write your own)"] + list(examples))
    query = st.text_area(
        "SQL Query",
        value=examples.get(example, ""),
        height=150,
        placeholder="SELECT * FROM customers LIMIT 5",
    )

    if st.button("Execute Query", type="primary"):
        if not query.strip():
            st.warning("Please enter a SQL query.")
        else:
            try:
                result = db.run_read_only_query(query)
                if result.empty:
                    st.info("Query ran but returned no rows.")
                else:
                    st.success(f"Query executed successfully ({len(result)} rows).")
                    show_table(result)
            except Exception as exc:
                st.error(f"Query failed: {exc}")
