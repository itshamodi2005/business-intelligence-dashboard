import datetime as dt
import streamlit as st
import altair as alt
from analytics import create_database, report, REGIONS, PRODUCTS

st.set_page_config(page_title="Retail Intelligence", page_icon="📊", layout="wide")
st.title("Retail Intelligence")
st.caption("Business analytics portfolio • fictional transactions • SEK")
with st.sidebar:
    st.header("Filters")
    start = st.date_input("From", dt.date(2025,1,1), min_value=dt.date(2025,1,1), max_value=dt.date(2025,12,31))
    end = st.date_input("To", dt.date(2025,12,31), min_value=dt.date(2025,1,1), max_value=dt.date(2025,12,31))
    regions = st.multiselect("Region", REGIONS, default=list(REGIONS))
    names = [p[0] for p in PRODUCTS]
    categories = st.multiselect("Product category", names, default=names)
if start > end:
    st.error("Choose a valid date range.")
    st.stop()
@st.cache_data
def load(start, end, regions, categories):
    db = create_database()
    try:
        return report(db,start,end,regions,categories)
    finally:
        db.close()
totals, monthly, breakdown, regional, detail = load(start,end,regions,categories)
cols = st.columns(4)
cols[0].metric("Revenue", f'{totals["revenue"]:,.0f} SEK')
cols[1].metric("Gross profit", f'{totals["profit"]:,.0f} SEK')
cols[2].metric("Orders", f'{totals["orders"]:,.0f}')
cols[3].metric("Gross margin", f'{totals["margin"]:.1%}')
if detail.empty:
    st.info("No transactions match these filters.")
    st.stop()
st.subheader("Monthly performance")
long = monthly.melt(id_vars="month", var_name="metric", value_name="amount")
st.altair_chart(alt.Chart(long).mark_line(point=True).encode(
    x=alt.X("month:O",title="Month"), y=alt.Y("amount:Q",title="SEK"),
    color="metric:N", tooltip=["month","metric",alt.Tooltip("amount:Q",format=",.2f")]
).interactive(), use_container_width=True)
left,right = st.columns(2)
with left:
    st.subheader("Revenue by category")
    st.altair_chart(alt.Chart(breakdown).mark_bar(cornerRadiusEnd=4).encode(
        y=alt.Y("category:N",sort="-x",title=None),x=alt.X("revenue:Q",title="SEK"),
        tooltip=["category","revenue","profit"]),use_container_width=True)
with right:
    st.subheader("Revenue by region")
    st.altair_chart(alt.Chart(regional).mark_bar(cornerRadiusEnd=4,color="#34b399").encode(
        y=alt.Y("region:N",sort="-x",title=None),x=alt.X("revenue:Q",title="SEK"),
        tooltip=["region","revenue"]),use_container_width=True)
with st.expander("Transaction details"):
    st.dataframe(detail,hide_index=True)
    st.download_button("Download filtered CSV",detail.to_csv(index=False),"retail_report.csv","text/csv")
st.caption("Gross profit is revenue minus simulated product costs, excluding overheads and taxes. This is not a real business report.")
