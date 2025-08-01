import streamlit as st
import duckdb
import pandas as pd
import io

# بارگذاری چند CSV
@st.cache_data
def load_data():
    students = pd.read_csv("students.csv")
    courses = pd.read_csv("courses.csv")
    grades = pd.read_csv("grades.csv")
    return students, courses, grades

students_df, courses_df, grades_df = load_data()

# اتصال DuckDB در حافظه و ثبت جدول‌ها
con = duckdb.connect(database=':memory:')
con.register('students', students_df)
con.register('courses', courses_df)
con.register('grades', grades_df)

st.title("وب اپ SQL با DuckDB و چند CSV")

st.write("### جداول موجود:")
st.write("- students")
st.dataframe(students_df)
st.write("- courses")
st.dataframe(courses_df)
st.write("- grades")
st.dataframe(grades_df)

# ---------------------------
#  بخش کوئری سفارشی کاربر
# ---------------------------
st.subheader("کوئری دلخواه بنویسید")

query = st.text_area("کوئری SQL:", value="SELECT * FROM students LIMIT 5")

if st.button("اجرای کوئری دلخواه"):
    try:
        result = con.execute(query).fetchdf()
        st.success("نتیجه کوئری:")
        st.dataframe(result)

        # دانلود نتیجه
        csv_buffer = io.StringIO()
        result.to_csv(csv_buffer, index=False)
        st.download_button(
            label="دانلود نتیجه کوئری",
            data=csv_buffer.getvalue(),
            file_name="custom_query_result.csv",
            mime="text/csv"
        )
    except Exception as e:
        st.error(f"خطا در کوئری: {e}")

# ---------------------------
#  کوئری‌های آماده (پیچیده‌تر)
# ---------------------------
st.subheader("کوئری‌های آماده")

queries = {
    "میانگین نمره هر دانشجو با نام و رشته": """
        SELECT s.name, s.major, AVG(g.grade) AS avg_grade
        FROM students s
        JOIN grades g ON s.student_id = g.student_id
        GROUP BY s.name, s.major
        ORDER BY avg_grade DESC
    """,
    "دانشجویانی که نمره بالای 90 در هر درس گرفته‌اند": """
        SELECT s.name, c.course_name, g.grade
        FROM grades g
        JOIN students s ON g.student_id = s.student_id
        JOIN courses c ON g.course_id = c.course_id
        WHERE g.grade > 90
    """,
    "درس‌هایی که بیشترین میانگین نمره را دارند": """
        SELECT c.course_name, AVG(g.grade) AS avg_course_grade
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        GROUP BY c.course_name
        ORDER BY avg_course_grade DESC
    """,
    "بهترین دانشجو در هر رشته": """
        SELECT major, name, MAX(avg_grade) AS best_avg
        FROM (
            SELECT s.major, s.name, AVG(g.grade) AS avg_grade
            FROM students s
            JOIN grades g ON s.student_id = g.student_id
            GROUP BY s.major, s.name
        )
        GROUP BY major, name
        ORDER BY major
    """
}

selected_query = st.selectbox("یک کوئری آماده انتخاب کن:", list(queries.keys()))

if st.button("اجرای کوئری آماده"):
    sql = queries[selected_query]
    result = con.execute(sql).fetchdf()
    st.success(f"نتیجه کوئری: {selected_query}")
    st.dataframe(result)

    # دانلود نتیجه
    csv_buffer = io.StringIO()
    result.to_csv(csv_buffer, index=False)
    st.download_button(
        label="دانلود نتیجه کوئری آماده",
        data=csv_buffer.getvalue(),
        file_name="preset_query_result.csv",
        mime="text/csv"
    )
