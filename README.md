# Instructor Performance and Course Quality Evaluation on EduPro

A Streamlit dashboard that evaluates instructor effectiveness, course quality and the link between teaching experience and ratings.

**Live app:** PASTE_YOUR_RENDER_LINK_HERE

## Questions it explores
- How are instructor ratings distributed?
- Do more experienced instructors receive higher ratings?
- Is teacher rating related to course rating?
- Which expertise areas deliver high-quality courses?
- Do highly rated instructors get more enrollments?

## Features
- Instructor leaderboard with CSV download
- Experience vs rating scatter plots
- Course quality heatmaps
- Expertise-wise comparisons
- Filters for expertise, course category, level and teacher rating

## Dataset
`edupro.xlsx` with three sheets:

| Sheet | Columns |
|---|---|
| Teachers | TeacherID, TeacherName, Age, Gender, Expertise, YearsOfExperience, TeacherRating |
| Courses | CourseID, CourseName, CourseCategory, CourseLevel, CourseRating |
| Transactions | TransactionID, CourseID, TeacherID |

## Key measures
| Measure | Calculation |
|---|---|
| Average teacher rating | Mean of TeacherRating |
| Average course rating | Mean of CourseRating, each course counted once |
| Rating consistency | 1 / (1 + standard deviation of an instructor's course ratings), for instructors with 2+ courses |
| Experience impact | Correlation between experience and teacher rating |
| Enrollment influence | Average enrollments of top-tier instructors / average of all instructors |
| Leaderboard score | 60% teacher rating + 40% average course rating |

Instructors are split into Low, Mid and High tiers by teacher rating.

## Run locally
    pip install -r requirements.txt
    streamlit run app.py

## Project files
- `app.py`: dashboard interface
- `analytics.py`: data loading and calculations
- `requirements.txt`: Python libraries

## Built with
Python, Pandas, Plotly, Streamlit

## Author
Kriti Agnihotri
