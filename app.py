import pandas as pd
import streamlit as st

# 1. Page Setup (Optimized for mobile & desktop)
st.set_page_config(page_title="Sales Dashboard", layout="wide")
st.title("📊 Interactive Sales Dashboard")


# 2. Data Cleaning Function
@st.cache_data
def load_and_clean_data(file_path):
    df = pd.read_csv(file_path)

    # Clean column names (remove extra spaces)
    df.columns = df.columns.str.strip()

    # Standardize Order ID & remove duplicates
    df["Order ID"] = df["Order ID"].astype(str).str.upper().str.strip()
    df = df.drop_duplicates(subset=["Order ID"], keep="first")

    # Standardize Region/Zone
    df["Region/Zone"] = (
        df["Region/Zone"].fillna("Unknown").str.strip().str.title()
    )
    df["Region/Zone"] = df["Region/Zone"].replace({"N/A": "Unknown", "": "Unknown"})

    # Standardize Product Name
    df["Product Name"] = (
        df["Product Name"].fillna("Unknown").str.strip().str.title()
    )
    product_map = {
        'Monitor 27"': "27-Inch Monitor",
        "Webcam Hd": "HD Webcam",
        "Hd Webcam": "HD Webcam",
        "Usb-C Hub": "USB-C Hub",
    }
    df["Product Name"] = df["Product Name"].replace(product_map)

    # Standardize Sales Channel & Order Status
    df["Sales Channel"] = (
        df["Sales Channel"].fillna("Unknown").str.strip().str.title()
    )
    df["Sales Channel"] = df["Sales Channel"].replace({"B2B": "B2B"})

    df["Order Status"] = (
        df["Order Status"].fillna("Unknown").str.strip().str.title()
    )
    df["Order Status"] = df["Order Status"].replace({"Done": "Completed"})

    # Clean Quantity ('two' -> 2, remove negatives & 999 outlier)
    df["Qty"] = df["Qty"].astype(str).str.strip().str.lower().replace({"two": "2"})
    df["Qty"] = pd.to_numeric(df["Qty"], errors="coerce")
    df.loc[(df["Qty"] <= 0) | (df["Qty"] > 500), "Qty"] = None

    # Clean Unit Price (Convert INR to USD assuming ~84 INR = 1 USD, remove symbols)
    def parse_price(val):
        if pd.isna(val) or str(val).strip().upper() == "TBD":
            return None
        s = str(val).strip().replace(",", "")
        if "INR" in s.upper():
            num = float(s.upper().replace("INR", "").strip())
            return round(num / 84.0, 2)  # Converts INR to USD
        return float(s.replace("$", "").strip())

    df["Unit Price ($)"] = df["Unit Price"].apply(parse_price)

    # Calculate Total Revenue
    df["Revenue ($)"] = (df["Qty"] * df["Unit Price ($)"]).round(2)

    return df


# Load data
df = load_and_clean_data("sales_data.csv")

# 3. Mobile-Friendly Filters (Placed inside an expandable box)
with st.expander("🔍 Filter Data", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_region = st.multiselect(
            "Region", df["Region/Zone"].unique(), default=df["Region/Zone"].unique()
        )
    with col2:
        selected_product = st.multiselect(
            "Product", df["Product Name"].unique(), default=df["Product Name"].unique()
        )
    with col3:
        selected_status = st.multiselect(
            "Order Status",
            df["Order Status"].unique(),
            default=df["Order Status"].unique(),
        )

# Apply filters
filtered_df = df[
    (df["Region/Zone"].isin(selected_region))
    & (df["Product Name"].isin(selected_product))
    & (df["Order Status"].isin(selected_status))
]

# 4. Top KPI Metrics
st.divider()
k1, k2, k3 = st.columns(3)
k1.metric("Total Orders", len(filtered_df))
k2.metric("Units Sold", int(filtered_df["Qty"].sum()))
k3.metric("Total Revenue", f"${filtered_df['Revenue ($)'].sum():,.2f}")

# 5. Interactive Charts
st.divider()
c1, c2 = st.columns(2)

with c1:
    st.subheader("Revenue by Product")
    prod_rev = filtered_df.groupby("Product Name")["Revenue ($)"].sum().sort_values()
    st.bar_chart(prod_rev)

with c2:
    st.subheader("Orders by Status")
    status_counts = filtered_df["Order Status"].value_counts()
    st.bar_chart(status_counts)

# 6. Clean Data Table
st.divider()
st.subheader("📋 Cleaned Order Data")
st.dataframe(
    filtered_df[
        [
            "Order ID",
            "Region/Zone",
            "Product Name",
            "Qty",
            "Unit Price ($)",
            "Revenue ($)",
            "Order Status",
        ]
    ],
    use_container_width=True,
)
