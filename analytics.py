"""Back end: loading, joining and calculations."""
import pandas as pd

SHEETS = {
    "teachers": ["TeacherID", "TeacherName", "Age", "Gender", "Expertise",
                 "YearsOfExperience", "TeacherRating"],
    "courses": ["CourseID", "CourseName", "CourseCategory", "CourseLevel", "CourseRating"],
    "transactions": ["TransactionID", "CourseID", "TeacherID"],
}


def load_data(source):
    book = {k.strip().lower(): v for k, v in pd.read_excel(source, sheet_name=None).items()}
    frames = []
    for sheet, cols in SHEETS.items():
        if sheet not in book:
            raise ValueError(f"Missing sheet: {sheet.title()}")
        df = book[sheet].rename(columns=lambda c: str(c).strip())
        missing = [c for c in cols if c not in df.columns]
        if missing:
            raise ValueError(f"{sheet.title()} sheet is missing columns: {missing}")
        frames.append(df[cols].dropna(subset=[cols[0]]).drop_duplicates(cols[0]))
    return frames


def integrate(teachers, courses, tx):
    teachers = teachers.copy()
    pct = teachers.TeacherRating.rank(pct=True)
    teachers["Tier"] = pd.cut(pct, [0, 1/3, 2/3, 1], labels=["Low", "Mid", "High"]).astype(str)
    valid = tx.TeacherID.isin(teachers.TeacherID) & tx.CourseID.isin(courses.CourseID)
    data = tx[valid].merge(teachers, on="TeacherID").merge(courses, on="CourseID")
    return data, int((~valid).sum())


def pairs(data):
    """One row per teacher and course, so popular courses are not counted twice."""
    return data.drop_duplicates(["TeacherID", "CourseID"])


def instructor_table(data):
    info = data.drop_duplicates("TeacherID").set_index("TeacherID")[
        SHEETS["teachers"][1:] + ["Tier"]]
    ratings = pairs(data).groupby("TeacherID").CourseRating
    t = info.assign(
        Courses=ratings.count(),
        AvgCourseRating=ratings.mean(),
        ConsistencyIndex=(1 / (1 + ratings.std(ddof=0))).where(ratings.count() > 1),
        Enrollments=data.groupby("TeacherID").size(),
    )
    t["Score"] = 0.6 * t.TeacherRating + 0.4 * t.AvgCourseRating
    return t.reset_index().sort_values("Score", ascending=False)


def kpis(t, data):
    return {
        "Avg teacher rating": t.TeacherRating.mean(),
        "Avg course rating": data.drop_duplicates("CourseID").CourseRating.mean(),
        "Rating consistency": t.ConsistencyIndex.mean(),
        "Experience impact (r)": t.YearsOfExperience.corr(t.TeacherRating),
        "Enrollment influence": t[t.Tier == "High"].Enrollments.mean() / t.Enrollments.mean(),
    }
