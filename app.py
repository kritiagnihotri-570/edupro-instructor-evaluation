"""Front end: Streamlit dashboard."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
import analytics as an

st.set_page_config(page_title="EduPro instructor evaluation", layout="wide")
st.title("EduPro instructor and course quality")
DATA = Path(__file__).parent / "edupro.xlsx"
TIERS = {"Tier": ["Low", "Mid", "High"]}


@st.cache_data
def load(source):
    return an.integrate(*an.load_data(source))


source = st.sidebar.file_uploader("Upload dataset (.xlsx)", type="xlsx") or (
    DATA if DATA.exists() else None)
if source is None:
    st.info("Upload the dataset in the sidebar, or add edupro.xlsx next to app.py.")
    st.stop()
try:
    data, bad = load(source)
except Exception as error:
    st.error(f"Could not read the file. {error}")
    st.stop()


def pick(label, col):
    options = sorted(data[col].dropna().astype(str).unique())
    return st.sidebar.multiselect(label, options) or options


expertise = pick("Instructor expertise", "Expertise")
category = pick("Course category", "CourseCategory")
level = pick("Course level", "CourseLevel")
low, high = float(data.TeacherRating.min()), float(data.TeacherRating.max())
rating = st.sidebar.slider("Teacher rating", low, high, (low, high)) if low < high else (low, high)

f = data[data.Expertise.astype(str).isin(expertise)
         & data.CourseCategory.astype(str).isin(category)
         & data.CourseLevel.astype(str).isin(level)
         & data.TeacherRating.between(*rating)]
if f.empty:
    st.warning("No records match these filters. Widen your selection.")
    st.stop()
t, p = an.instructor_table(f), an.pairs(f)

for box, (name, value) in zip(st.columns(5), an.kpis(t, f).items()):
    box.metric(name, "n/a" if pd.isna(value) else f"{value:.2f}")

board, profile, exp, quality, expert, checks = st.tabs(
    ["Leaderboard", "Instructors", "Experience", "Course quality", "Expertise", "Data checks"])
show = st.plotly_chart

with board:
    st.caption("Score = 60% teacher rating + 40% average course rating")
    st.dataframe(t, hide_index=True)
    st.download_button("Download CSV", t.to_csv(index=False), "leaderboard.csv")

with profile:
    for col in ["TeacherRating", "Age", "YearsOfExperience", "Expertise"]:
        show(px.histogram(t, x=col, title=f"Instructors by {col}"))

with exp:
    for y in ["TeacherRating", "AvgCourseRating"]:
        st.write(f"Correlation of experience with {y}: {t.YearsOfExperience.corr(t[y]):.2f}")
        show(px.scatter(t, x="YearsOfExperience", y=y, trendline="ols", hover_name="TeacherName"))
    st.write(f"Teacher vs course rating correlation: {t.TeacherRating.corr(t.AvgCourseRating):.2f}")
    show(px.scatter(t, x="TeacherRating", y="AvgCourseRating", trendline="ols"))
    bands = pd.cut(t.YearsOfExperience, [-1, 2, 5, 10, 15, 100],
                   labels=["0-2", "3-5", "6-10", "11-15", "16+"])
    st.subheader("Experience thresholds")
    st.dataframe(t.groupby(bands, observed=True)[["TeacherRating", "AvgCourseRating"]].mean())

with quality:
    heat = p.pivot_table("CourseRating", "CourseCategory", "CourseLevel")
    show(px.imshow(heat, text_auto=".2f", title="Average course rating"))
    st.subheader("Category consistency")
    st.dataframe(p.drop_duplicates("CourseID").groupby("CourseCategory")
                 .CourseRating.agg(["mean", "std", "count"]).sort_values("mean", ascending=False))
    st.subheader("Courses taught by gender and level")
    st.dataframe(pd.crosstab(p.Gender, p.CourseLevel))
    show(px.box(p, x="Tier", y="CourseRating", category_orders=TIERS,
                title="Course rating by instructor tier"))
    means = t.groupby("Tier", as_index=False).Enrollments.mean()
    show(px.bar(means, x="Tier", y="Enrollments", category_orders=TIERS,
                title="Average enrollments per instructor"))

with expert:
    by = p.groupby("Expertise", as_index=False).CourseRating.mean()
    show(px.bar(by.sort_values("CourseRating"), x="CourseRating", y="Expertise", orientation="h"))
    show(px.imshow(p.pivot_table("CourseRating", "Expertise", "CourseCategory"), text_auto=".2f"))
    st.subheader("Where teacher quality matters most")
    st.caption("Higher correlation means course rating moves more closely with teacher rating.")
    st.dataframe(pd.Series({c: g.TeacherRating.corr(g.CourseRating)
                            for c, g in p.groupby("CourseCategory")},
                           name="Correlation").sort_values(ascending=False))
    st.subheader("Training needs (below average course rating)")
    st.dataframe(by[by.CourseRating < p.CourseRating.mean()], hide_index=True)

with checks:
    st.write(f"Transactions with an unknown teacher or course: {bad}")
    shared = p.groupby("CourseID").TeacherID.nunique().gt(1).sum()
    st.write(f"Courses mapped to more than one teacher: {shared}")
    st.write(f"Missing values in joined data: {int(data.isna().sum().sum())}")
