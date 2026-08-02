import os

import pandas as pd
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")

st.set_page_config(page_title="Customer Manager", layout="wide", page_icon="👥")

# ---------- Sidebar Navigation ----------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Select Page", ["Manage Customers", "DB Query"])

# ---------- Styling ----------
st.markdown(
    """
    <style>
    .main .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    div[data-testid="stMetric"] {
        background-color: #f7f9fc;
        border: 1px solid #e6e9ef;
        border-radius: 10px;
        padding: 14px 18px;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 500;
    }
    thead tr th {background-color: #f0f2f6 !important;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Header ----------
header_col1, header_col2 = st.columns([5, 1])
with header_col1:
    st.title("👥 Customers Dashboard")
    st.caption("Manage your customer records — search, add, edit, and delete.")
with header_col2:
    st.write("")
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()


# ---------- Data fetch ----------
@st.cache_data(ttl=5)
def fetch_customers():
    response = requests.get(f"{API_BASE}/customers", timeout=10)
    response.raise_for_status()
    return response.json()


if page == "Manage Customers":
    try:
        customers = fetch_customers()
    except Exception as exc:
        st.error(f"Unable to load customers: {exc}")
        st.stop()

    rows = [{"id": item.get("id"), **item["data"]} for item in customers]
    df = pd.DataFrame(rows)

    if df.empty:
        st.info("No customer records yet. Add one below to get started.")
    else:
        # ---------- Summary metrics ----------
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Customers", len(df))
        if "Segment" in df.columns:
            m2.metric("Segments", df["Segment"].nunique())
        if "Country" in df.columns:
            m3.metric("Countries", df["Country"].nunique())
        if "TotalSpend" in df.columns:
            try:
                total_spend = pd.to_numeric(df["TotalSpend"], errors="coerce").sum()
                m4.metric("Total Spend", f"{total_spend:,.0f}")
            except Exception:
                pass

    st.divider()

    # ---------- Search / filter ----------
    search_col, filter_col = st.columns([3, 1])
    with search_col:
        search_term = st.text_input("🔍 Search customers", placeholder="Search by name, email, city, ID...")
    with filter_col:
        segment_options = ["All"] + sorted(df["Segment"].dropna().unique().tolist()) if "Segment" in df.columns else ["All"]
        segment_filter = st.selectbox("Segment", segment_options)

    filtered_df = df.copy()
    if search_term:
        mask = filtered_df.apply(
            lambda row: row.astype(str).str.contains(search_term, case=False, na=False).any(),
            axis=1,
        )
        filtered_df = filtered_df[mask]
    if "Segment" in df.columns and segment_filter != "All":
        filtered_df = filtered_df[filtered_df["Segment"] == segment_filter]

    st.caption(f"Showing {len(filtered_df)} of {len(df)} customers")

    # ---------- Table ----------
    display_cols = [c for c in filtered_df.columns if c != "id"]
    
    # Render table as markdown to avoid pyarrow dependency
    if not filtered_df.empty:
        table_df = filtered_df[display_cols].copy()
        table_df = table_df.astype(str)
        
        header = " | ".join(display_cols)
        separator = " | ".join(["---"] * len(display_cols))
        rows_text = []
        for _, row in table_df.iterrows():
            rows_text.append(" | ".join(row.values))
        
        markdown_table = f"{header}\n{separator}\n" + "\n".join(rows_text)
        st.markdown(markdown_table)

    st.divider()

    # ---------- Edit / Delete panel ----------
    st.subheader("✏️ Edit or Delete a Customer")
    id_options = filtered_df["id"].tolist()
    if id_options:
        label_col = "CustomerID" if "CustomerID" in filtered_df.columns else display_cols[0]
        selected_id = st.selectbox(
            "Select customer",
            id_options,
            format_func=lambda i: f"#{i} — {filtered_df.loc[filtered_df['id'] == i, label_col].values[0]}",
        )
        selected_row = filtered_df[filtered_df["id"] == selected_id].iloc[0]

        with st.form("edit_customer_form"):
            edit_cols = st.columns(3)
            new_values = {}
            for idx, col in enumerate(display_cols):
                with edit_cols[idx % 3]:
                    new_values[col] = st.text_input(col, value=str(selected_row[col]) if pd.notna(selected_row[col]) else "")

            action_col1, action_col2 = st.columns(2)
            with action_col1:
                update_submitted = st.form_submit_button("💾 Save Changes", use_container_width=True)
            with action_col2:
                delete_submitted = st.form_submit_button("🗑️ Delete Customer", use_container_width=True, type="secondary")

            if update_submitted:
                try:
                    requests.put(f"{API_BASE}/customers/{selected_id}", json={"data": new_values}, timeout=10)
                    st.success("Customer updated.")
                    st.cache_data.clear()
                    st.rerun()
                except Exception as exc:
                    st.error(f"Update failed: {exc}")

            if delete_submitted:
                try:
                    requests.delete(f"{API_BASE}/customers/{selected_id}", timeout=10)
                    st.success("Customer deleted.")
                    st.cache_data.clear()
                    st.rerun()
                except Exception as exc:
                    st.error(f"Delete failed: {exc}")

    # ---------- Add customer ----------
    st.divider()
    st.subheader("➕ Add Customer")
    with st.form("add_customer"):
        add_cols = st.columns(2)
        with add_cols[0]:
            first_name = st.text_input("First Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
        with add_cols[1]:
            last_name = st.text_input("Last Name")
            city = st.text_input("City")
            country = st.text_input("Country")

        submitted = st.form_submit_button("Add Customer", use_container_width=True)
        if submitted:
            if not first_name or not email:
                st.warning("First Name and Email are required.")
            else:
                payload = {
                    "data": {
                        "FirstName": first_name,
                        "LastName": last_name,
                        "Email": email,
                        "Phone": phone,
                        "City": city,
                        "Country": country,
                    }
                }
                try:
                    requests.post(f"{API_BASE}/customers", json=payload, timeout=10)
                    st.success("Customer added.")
                    st.cache_data.clear()
                    st.rerun()
                except Exception as exc:
                    st.error(f"Add failed: {exc}")

elif page == "DB Query":
    st.title("🗄️ Database Query Tool")
    st.caption("Execute SQL queries directly against the customer database.")
    
    st.divider()
    
    # Query input
    query = st.text_area(
        "SQL Query",
        height=150,
        placeholder="Example: SELECT TOP 5 * FROM [dbo].[customers] WHERE [Country] = 'India'",
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        execute_btn = st.button("Execute Query", type="primary", use_container_width=True)
    with col2:
        st.write("")
    
    if execute_btn:
        if not query.strip():
            st.warning("Please enter a SQL query.")
        else:
            try:
                import pyodbc
                import os
                
                DB_SERVER = os.getenv("DB_SERVER", "localhost")
                DB_PORT = os.getenv("DB_PORT", "1433")
                DB_USER = os.getenv("DB_USER", "sa")
                DB_PASSWORD = os.getenv("DB_PASSWORD", "hareram@123")
                DB_NAME = os.getenv("DB_NAME", "customers")
                
                conn_str = (
                    f"DRIVER={{SQL Server}};"
                    f"SERVER={DB_SERVER},{DB_PORT};"
                    f"UID={DB_USER};"
                    f"PWD={DB_PASSWORD};"
                    f"TrustServerCertificate=yes;"
                )
                
                conn = pyodbc.connect(conn_str)
                conn.autocommit = True
                cursor = conn.cursor()
                cursor.execute(f"USE [{DB_NAME}]")
                
                cursor.execute(query)
                
                # Check if query returns results
                if cursor.description:
                    rows = cursor.fetchall()
                    columns = [desc[0] for desc in cursor.description]
                    
                    if rows:
                        # Convert to DataFrame for display
                        result_df = pd.DataFrame([tuple(row) for row in rows], columns=columns)
                        
                        # Render as markdown table
                        table_df = result_df.astype(str)
                        header = " | ".join(columns)
                        separator = " | ".join(["---"] * len(columns))
                        rows_text = []
                        for _, row in table_df.iterrows():
                            rows_text.append(" | ".join(row.values))
                        
                        markdown_table = f"{header}\n{separator}\n" + "\n".join(rows_text)
                        st.success(f"Query executed successfully. ({len(rows)} rows)")
                        st.markdown(markdown_table)
                    else:
                        st.info("Query executed but returned no results.")
                else:
                    conn.commit()
                    st.success("Query executed successfully (no result set).")
                
                conn.close()
            except Exception as exc:
                st.error(f"Query failed: {exc}")

