import streamlit as st
import pandas as pd

# Load data
coeff = pd.read_csv("coefficients.csv")
refs = pd.read_csv("ref_ranges.csv")

st.set_page_config(page_title="Tumor Marker Converter", layout="centered")
st.title("🎯 Tumor Marker Converter")

marker = st.selectbox("Select Marker", sorted(coeff["marker"].unique()))

source_platforms = coeff[coeff["marker"] == marker]["source_platform"].unique()
source_platform = st.selectbox("Source Platform", sorted(source_platforms))

target_platforms = coeff[(coeff["marker"] == marker) & (coeff["source_platform"] == source_platform)]["target_platform"].unique()
target_platform = st.selectbox("Target Platform", sorted(target_platforms))

value = st.number_input("Enter Value", min_value=0.0, value=10.0)

row = coeff[
    (coeff["marker"] == marker) &
    (coeff["source_platform"] == source_platform) &
    (coeff["target_platform"] == target_platform)
]

if not row.empty:
    slope = row.iloc[0]["slope"]
    intercept = row.iloc[0]["intercept"]
    converted = slope * value + intercept
    st.success(f"Converted Value: {converted:.2f}")

    ref_row = refs[(refs["marker"] == marker) & (refs["platform"] == target_platform)]
    if not ref_row.empty:
        low = ref_row.iloc[0]["lower_ref"]
        high = ref_row.iloc[0]["upper_ref"]
        units = ref_row.iloc[0]["units"]
        st.write(f"Reference Range on {target_platform}: **{low}–{high} {units}**")

        if converted < low:
            st.warning("Below normal range")
        elif converted > high:
            st.error("Above normal range")
        else:
            st.success("Within normal range")

    delta = (converted - value) / value * 100 if value else 0
    st.write(f"Platform Bias: **{delta:+.1f}%**")
else:
    st.error("Conversion coefficients not found.")