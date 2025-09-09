import streamlit as st
from supabase_client import get_client
from datetime import datetime
import pandas as pd
import plotly.express as px

# Initialize Supabase client
supabase = get_client()

# Page setup
st.set_page_config(page_title="Sports Shop Management", page_icon="🏀", layout="centered")

# Background styling with dark overlay
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)),
                    url("https://images.unsplash.com/photo-1605296867304-46d5465a13f1?ixlib=rb-4.0.3&auto=format&fit=crop&w=1920&q=80
") no-repeat center center fixed;
        background-size: cover;
    }

    h1, h2, h3, h4, h5, h6, p, label {
        color: white !important;
        font-size: 24px !important;
        font-weight: 600;
    }

    .stTextInput>div>div>input,
    .stNumberInput>div>div>input,
    .stTextArea>div>textarea {
        background-color: rgba(255, 255, 255, 0.85) !important;
        color: black !important;
        font-size: 18px !important;
    }

    .stButton>button {
        font-size: 18px !important;
        font-weight: bold;
        color: black !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown("# 🏀 Sports Shop Management System")

menu = ["Add Product", "View Products", "Update Product", "Delete Product", "Analytics"]
choice = st.sidebar.selectbox("Menu", menu)

# Helper: Get next custom_id
def get_next_id():
    data = supabase.table("sports_products").select("custom_id").order("custom_id", desc=True).limit(1).execute().data
    if not data or data[0]['custom_id'] is None:
        return "P01"
    last_id = data[0]['custom_id']
    number = int(last_id[1:]) + 1
    return f"P{number:02d}"

# Add Product
if choice == "Add Product":
    st.subheader("➕ Add New Product")

    name = st.text_input("Product Name")
    category = st.text_input("Category")
    quantity = st.number_input("Quantity", min_value=0)
    price = st.number_input("Price (₹)", min_value=0.0)
    supplier = st.text_input("Supplier Name")
    date_added = st.date_input("Date Added", datetime.now())

    if st.button("Submit"):
        custom_id = get_next_id()
        data = {
            "custom_id": custom_id,
            "name": name,
            "category": category,
            "quantity": quantity,
            "price": price,
            "supplier": supplier,
            "date_added": str(date_added),
        }

        response = supabase.table("sports_products").insert(data).execute()

        if response.data:
            st.success(f"Product {custom_id} added successfully!")
        elif response.error:
            st.error(f"Error: {response.error['message']}")
        else:
            st.error("Unknown error occurred.")

# View Products
elif choice == "View Products":
    st.subheader("📦 Product Inventory")
    result = supabase.table("sports_products").select("*").order("date_added", desc=True).execute()
    df = pd.DataFrame(result.data)

    st.write("🔍 Debug - Raw Data:", df.head())  # Debug line

    if not df.empty:
        expected_columns = ["custom_id", "name", "category", "quantity", "price", "supplier", "date_added"]
        for col in expected_columns:
            if col not in df.columns:
                df[col] = ""

        df = df[expected_columns]
        df.columns = ["ID", "Product", "Category", "Quantity", "Price (₹)", "Supplier", "Date Added"]
        st.dataframe(df.style.set_properties(**{
            'background-color': '#111',
            'color': 'white',
            'border-color': 'gray'
        }))
    else:
        st.info("No products found.")

# Update Product
elif choice == "Update Product":
    st.subheader("✏️ Update Product")
    records = supabase.table("sports_products").select("custom_id").execute().data
    ids = [r["custom_id"] for r in records]
    selected_id = st.selectbox("Select Product ID", ids)

    if selected_id:
        record = supabase.table("sports_products").select("*").eq("custom_id", selected_id).execute().data[0]
        name = st.text_input("Product Name", record["name"])
        category = st.text_input("Category", record["category"])
        quantity = st.number_input("Quantity", min_value=0, value=int(record["quantity"]))
        price = st.number_input("Price (₹)", min_value=0.0, value=float(record["price"]))
        supplier = st.text_input("Supplier", record["supplier"])
        date_added = st.date_input("Date Added", datetime.strptime(record["date_added"][:10], "%Y-%m-%d"))

        if st.button("Update"):
            update_data = {
                "name": name,
                "category": category,
                "quantity": quantity,
                "price": price,
                "supplier": supplier,
                "date_added": str(date_added),
            }
            response = supabase.table("sports_products").update(update_data).eq("custom_id", selected_id).execute()

            if response.data:
                st.success("Product updated successfully.")
            elif response.error:
                st.error(f"Failed to update: {response.error['message']}")
            else:
                st.error("Unknown error.")

# Delete Product
elif choice == "Delete Product":
    st.subheader("❌ Delete Product")
    records = supabase.table("sports_products").select("custom_id").execute().data
    ids = [r["custom_id"] for r in records]
    selected_id = st.selectbox("Select Product ID", ids)

    if st.button("Delete"):
        response = supabase.table("sports_products").delete().eq("custom_id", selected_id).execute()

        if response.data:
            st.success(f"Product {selected_id} deleted.")
        elif response.error:
            st.error(f"Error: {response.error['message']}")
        else:
            st.error("Unknown error.")

# Analytics
elif choice == "Analytics":
    st.subheader("📊 Inventory Analytics")
    data = supabase.table("sports_products").select("*").execute().data

    if data:
        df = pd.DataFrame(data)
        total_products = df.shape[0]
        total_stock = df["quantity"].sum()
        most_stocked_category = df["category"].value_counts().idxmax() if "category" in df.columns else "N/A"

        st.markdown(f"""
            <div class="metric-container">
                <div class="metric-box">
                    <div class="metric-title">📦 Total Products</div>
                    <div>{total_products}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-title">📊 Total Stock</div>
                    <div>{total_stock}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-title">🏷️ Top Category</div>
                    <div>{most_stocked_category}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        # Chart: Products per Category
        if "category" in df.columns:
            cat_count = df["category"].value_counts().reset_index()
            cat_count.columns = ["Category", "Count"]
            fig_cat = px.bar(cat_count, x="Category", y="Count", text="Count", color_discrete_sequence=["#00BFFF"])
            fig_cat.update_traces(textposition="outside")
            st.plotly_chart(fig_cat, use_container_width=True)

        # Chart: Stock by Supplier
        if "supplier" in df.columns:
            supplier_group = df.groupby("supplier")["quantity"].sum().reset_index().sort_values(by="quantity", ascending=False)
            fig_supplier = px.bar(supplier_group, x="supplier", y="quantity", text="quantity", color_discrete_sequence=["#FF7F50"])
            fig_supplier.update_traces(textposition="outside")
            st.plotly_chart(fig_supplier, use_container_width=True)
    else:
        st.warning("No data available for analytics.")
