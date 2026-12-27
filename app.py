import streamlit as st
import pandas as pd

st.title("Sales Insights App")

file = st.file_uploader("Upload your sales CSV", type="csv")

if file is not None:
    df = pd.read_csv(file)

    # clean the data
    df["item"] = df["item"].str.strip().str.title()
    df = df.dropna(subset=["date", "item", "quantity", "price"])
    df["total"] = df["quantity"] * df["price"]

    st.subheader("Your data")
    st.dataframe(df)

    st.metric("Total sales", df["total"].sum())

    st.subheader("Sales by item")
    st.bar_chart(df.groupby("item")["total"].sum())

    st.subheader("Daily sales")
    st.line_chart(df.groupby("date")["total"].sum())

    st.subheader("Quick insights")

    qty = df.groupby("item")["quantity"].sum()
    st.write("Best selling item:", qty.idxmax())
    st.write("Least selling item:", qty.idxmin())

    day_sales = df.groupby("date")["total"].sum()
    st.write("Best day:", day_sales.idxmax())
