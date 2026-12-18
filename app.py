import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.svm import LinearSVC

st.set_page_config(page_title="Topher EduHub", page_icon="🎓", layout="wide")

import os
from supabase import create_client

# Authentication: students and teachers can self-register; no approval queue.
def get_supabase():
    try:
        url = st.secrets.get("SUPABASE_URL") or os.getenv("SUPABASE_URL")
        key = st.secrets.get("SUPABASE_ANON_KEY") or os.getenv("SUPABASE_ANON_KEY")
        if url and key:
            return create_client(url, key)
    except Exception:
        pass
    return None

supabase = get_supabase()
if "topher_user" not in st.session_state:
    st.session_state.topher_user = None
if "topher_role" not in st.session_state:
    st.session_state.topher_role = None

def show_auth():
    st.markdown("""
    <div style="background:linear-gradient(120deg,#111c38,#263e6b);padding:2rem;border-radius:18px;color:white">
      <div style="color:#ff9d2e;font-weight:800;letter-spacing:.12em">TOPHER • EDUCATION TECHNOLOGY</div>
      <h1 style="color:white;margin:.3rem 0">Topher EduHub 🎓</h1>
      <p style="color:#e8edf7">Learn smarter. Discover more.</p>
    </div>
    """, unsafe_allow_html=True)
    st.subheader("Choose your learning portal")
    if supabase is None:
        st.error("Login is not connected yet. Add SUPABASE_URL and SUPABASE_ANON_KEY to Streamlit secrets after configuring Supabase.")
        st.code('[general]\nSUPABASE_URL = "https://YOUR-PROJECT.supabase.co"\nSUPABASE_ANON_KEY = "YOUR-SUPABASE-ANON-KEY"')
        st.markdown("See the repository file **supabase_schema.sql** for the database setup.")
        return
    mode = st.radio("Account action", ["Log in", "Create account"], horizontal=True)
    role = "student"
    if mode == "Create account":
        role = st.radio("Register as", ["Student", "Teacher"], horizontal=True).lower()
    with st.form("topher_auth_form"):
        email = st.text_input("Email address")
        password = st.text_input("Password", type="password")
        full_name = st.text_input("Full name") if mode == "Create account" else ""
        grade_value = st.selectbox("Grade", [f"Grade {n}" for n in range(1, 12)]) if mode == "Create account" and role == "student" else None
        submitted = st.form_submit_button("Create account" if mode == "Create account" else "Log in", use_container_width=True)
    if submitted:
        try:
            if mode == "Create account":
                metadata = {"full_name": full_name.strip(), "role": role}
                if grade_value:
                    metadata["grade"] = grade_value
                result = supabase.auth.sign_up({"email": email.strip(), "password": password, "options": {"data": metadata}})
                if result.user:
                    st.success("Account created. Check your email if confirmation is enabled, then log in.")
            else:
                result = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
                st.session_state.topher_user = result.user
                profile_result = supabase.table("profiles").select("role,full_name,grade").eq("id", result.user.id).single().execute()
                st.session_state.topher_profile = profile_result.data
                st.session_state.topher_role = profile_result.data.get("role", "student")
                st.rerun()
        except Exception as exc:
            st.error(f"Authentication failed: {exc}")

if st.session_state.topher_user is None:
    show_auth()
    st.stop()

user = st.session_state.topher_user
role = st.session_state.topher_role or "student"
with st.sidebar:
    st.title("🎓 Topher EduHub")
    st.write(f"Signed in: {user.email}")
    st.caption(f"Portal: {role.title()}")
    if st.button("Log out", use_container_width=True):
        try:
            supabase.auth.sign_out()
        finally:
            st.session_state.topher_user = None
            st.session_state.topher_role = None
            st.session_state.topher_profile = None
            st.rerun()

st.title("Student Portal" if role == "student" else "Teacher Portal")
st.caption("Welcome to your TOPHER EduHub workspace.")
if role == "student":
    profile = st.session_state.get("topher_profile") or user.user_metadata or {}
    st.info(f"Welcome, {profile.get('full_name') or user.email}. Your learning dashboard is ready.")
    st.write("**Student tools**")
    st.markdown("- Browse grade and subject resources\n- Study notes and learning activities\n- Practise quizzes and sample examinations\n- Track your learning progress (progress tracking will be enabled as assessments are added)")
else:
    profile = user.user_metadata or {}
    st.info(f"Welcome, {profile.get('full_name') or user.email}. Your teaching workspace is ready.")
    st.write("**Teacher tools**")
    st.markdown("- Browse curriculum designs and teaching resources\n- Prepare lesson and revision materials\n- Build assignments and practice assessments (publishing and marking tools are being developed)\n- Support learners using grade and subject resources")
st.divider()


DATA = [
("Fasihi simulizi","Oral literature passed from one generation to another through storytelling, songs and performances.","Kiswahili"),
("Ushairi wa Kiswahili","Kiswahili poetry uses rhythm, rhyme, imagery and artistic language.","Kiswahili"),
("Methali na nahau","Proverbs communicate traditional wisdom while idioms have figurative meanings.","Kiswahili"),
("Sarufi ya Kiswahili","Grammar studies word classes, sentence structure and language rules.","Kiswahili"),
("Riwaya ya Kiswahili","A novel is a long fictional narrative with characters, setting, themes and plot.","Kiswahili"),
("Kenya before independence","Kenya experienced British colonial rule before attaining independence in 1963.","History"),
("The Mau Mau uprising","The Mau Mau movement was part of the resistance against British colonial rule in Kenya.","History"),
("The Lancaster House Conferences","The conferences negotiated constitutional arrangements leading to Kenya's independence.","History"),
("Kenya's independence in 1963","Kenya attained independence from Britain in 1963 and formed a new government.","History"),
("The Constitution of Kenya 2010","The Constitution introduced a devolved system with national and county governments.","History"),
("Algebraic expressions","Algebraic expressions combine variables, constants and mathematical operations.","Mathematics"),
("Solving linear equations","A linear equation is solved by isolating the unknown variable while maintaining equality.","Mathematics"),
("Fractions and decimals","Fractions represent parts of a whole and decimals use place value notation.","Mathematics"),
("Geometry and angles","Geometry studies shapes, lines, angles, area and spatial relationships.","Mathematics"),
("Statistics and probability","Statistics analyses data while probability measures how likely an event is to occur.","Mathematics"),
("Human digestive system","The digestive system breaks down food and absorbs nutrients into the body.","Science"),
("Photosynthesis in plants","Green plants use sunlight, water and carbon dioxide to make glucose and release oxygen.","Science"),
("The water cycle","The water cycle includes evaporation, condensation, precipitation and collection.","Science"),
("States of matter","The common states of matter are solids, liquids and gases, each with different properties.","Science"),
("The solar system","The solar system consists of the Sun and the planets and other objects orbiting it.","Science"),
]

@st.cache_resource
def build_engine():
    frame = pd.DataFrame(DATA, columns=["Topic", "Description", "Subject"])
    corpus = (frame["Topic"] + ". " + frame["Description"]).tolist()
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vectorizer.fit_transform(corpus)
    model = LinearSVC(class_weight="balanced", random_state=42).fit(matrix, frame["Subject"])
    return frame, vectorizer, matrix, model

df, vectorizer, matrix, model = build_engine()

# CBE curriculum catalogue (subject menus are a guide; actual offerings can vary by school).
LOWER_PRIMARY = ["English", "Kiswahili", "Mathematics", "Environmental Activities", "Creative Activities", "CRE", "IRE", "HRE", "Indigenous Language"]
UPPER_PRIMARY = ["English", "Kiswahili", "Mathematics", "Science and Technology", "Agriculture", "Social Studies", "Creative Arts", "CRE", "IRE", "HRE", "Indigenous Languages", "Arabic", "French", "German", "Mandarin"]
JUNIOR_SCHOOL = ["English", "Kiswahili", "Mathematics", "Integrated Science", "Social Studies", "Agriculture", "Pre-Technical Studies", "Creative Arts and Sports", "CRE", "IRE", "HRE", "Indigenous Language", "Arabic", "French", "German", "Mandarin"]
SENIOR_CORE = ["English", "Kiswahili", "Core Mathematics / Essential Mathematics", "Community Service Learning"]
SENIOR_OPTIONS = {
    "STEM": ["Advanced Mathematics", "Biology", "Chemistry", "Physics", "General Science", "Computer Studies", "Agriculture", "Applied Sciences", "Aviation", "Building Construction", "Electricity", "Marine and Fisheries Technology", "Media Technology", "Metalwork", "Power Mechanics", "Woodwork"],
    "Social Sciences": ["History and Citizenship", "Geography", "Business Studies", "Christian Religious Education", "Islamic Religious Education", "Hindu Religious Education", "Literature in English", "Foreign Languages"],
    "Arts and Sports Science": ["Sports and Recreation", "Physical Education", "Music and Dance", "Fine Arts", "Theatre and Film", "Media Technology"]
}
def subjects_for_grade(grade, pathway):
    if grade <= 3:
        return LOWER_PRIMARY
    if grade <= 6:
        return UPPER_PRIMARY
    if grade <= 9:
        return JUNIOR_SCHOOL
    options = SENIOR_OPTIONS.get(pathway, [])
    return SENIOR_CORE + options

st.markdown("""
<style>
.stApp{background:#f6f7fb}
.hero{background:linear-gradient(120deg,#111c38,#263e6b);padding:2.2rem;border-radius:20px;color:white;margin-bottom:1rem}
.hero h1{color:white;font-size:2.5rem;margin:0}
.hero p{color:#e8edf7;margin:.5rem 0 0}
.kicker{color:#ff9d2e;font-weight:800;letter-spacing:.15em;font-size:.78rem}
.card{background:white;border:1px solid #e6e9f0;border-radius:14px;padding:1rem 1.2rem;margin:.7rem 0}
</style>
<div class="hero"><div class="kicker">TOPHER • EDUCATION TECHNOLOGY</div>
<h1>Topher EduHub 🎓</h1><p>Learn smarter. Discover more. Find resources that match what you want to understand.</p></div>
""", unsafe_allow_html=True)
st.write("An AI-assisted learning resource finder for students, teachers and lifelong learners.")
c1,c2,c3 = st.columns(3)
c1.metric("Demo resources", len(df))
c2.metric("Subject areas", df["Subject"].nunique())
c3.metric("Search engine", "TF-IDF + ML")
st.divider()
st.subheader("Explore the CBE curriculum")
gcol,pcol,scol = st.columns([1,1,2])
with gcol:
    grade = st.selectbox("Select grade", list(range(1, 12)), format_func=lambda x: f"Grade {x}")
with pcol:
    pathway = st.selectbox("Senior School pathway", list(SENIOR_OPTIONS.keys()), disabled=grade < 10)
with scol:
    curriculum_subject = st.selectbox("Select learning area / subject", ["All subjects"] + subjects_for_grade(grade, pathway))
st.caption("Grades 1–9 show the relevant grade-band subject catalogue. Grades 10–11 show core learning areas and pathway-related options; confirm actual subject combinations with the learner's school and current KICD guidance.")

with st.expander("Official KICD curriculum designs and approved materials", expanded=True):
    st.write("Use these official KICD libraries to access the curriculum designs. Select the grade and subject inside each library.")
    st.markdown("- [Grades 1–3: Lower Primary and regular curriculum designs](https://kicd.ac.ke/cbc-materials/curriculum-designs/regular-curriculum-designs/)")
    st.markdown("- [Grades 4–6: Upper Primary curriculum designs](https://kicd.ac.ke/cbc-materials/curriculum-designs/upper-primary-designs/)")
    st.markdown("- [Grades 7–9: Junior School curriculum designs](https://kicd.ac.ke/cbc-materials/curriculum-designs/junior-school-designs/)")
    st.markdown("- [Grades 10–11: Senior School curriculum designs and pathways](https://kicd.ac.ke/cbc-materials/curriculum-designs/senior-school-designs/)")
    st.markdown("- [KICD-approved CBC coursebooks and learning materials](https://kicd.ac.ke/cbc-materials/approved-cbc-course-materials/)")
    st.caption("Official KICD documents remain hosted by KICD. TOPHER EduHub links to them and will add original learner-friendly explanations and activities; it does not claim ownership of KICD publications.")

with st.expander("National assessment samples and examination practice"):
    st.markdown("- [KNEC Competency-Based Assessment portal](https://cba.knec.ac.ke)")
    st.markdown("- [KNEC circular: accessing KPSEA and KJSEA sample papers, rubrics and OMR sheets (PDF)](https://knec.ac.ke/wp-content/uploads/2025/06/CIRCULAR-ON-ACCESSING-KJSEA-SAMPLE-PAPER-8.pdf)")
    st.write("KNEC's circular explains that official KPSEA and KJSEA sample papers are accessed through the CBA portal using assessment-centre credentials. Ask your school for access if you are a learner or parent.")
    st.info("TOPHER practice exams will be original revision papers aligned to the relevant curriculum—not leaked, confidential or falsely labelled official KNEC examinations. Senior School practice assessments will be organised by Grade 10/11 subject and pathway.")

with st.expander("What TOPHER learning content will contain"):
    st.write("For each grade and subject, the library is being structured around:")
    st.markdown("- Strands, sub-strands and learning outcomes")
    st.markdown("- Learner-friendly notes, examples and worked activities")
    st.markdown("- Practice exercises, quizzes and answer explanations")
    st.markdown("- Revision papers and marking guides")
    st.markdown("- Teacher support materials and links to official KICD designs")
qcol,fcol = st.columns([3,1])
with qcol:
    query = st.text_input("What would you like to learn?", placeholder="e.g. Explain how photosynthesis works")
with fcol:
    subject = st.selectbox("Filter sample library", ["All subjects"] + sorted(df["Subject"].unique()))
if query.strip():
    scores = cosine_similarity(vectorizer.transform([query]), matrix).ravel()
    query_vector = vectorizer.transform([query])
    predicted = model.predict(query_vector)[0]
    results = df.copy()
    results["Similarity"] = scores
    if curriculum_subject != "All subjects":
        subject_map = {"Kiswahili": "Kiswahili", "Mathematics": "Mathematics", "Core Mathematics / Essential Mathematics": "Mathematics", "History and Citizenship": "History", "Integrated Science": "Science", "Science and Technology": "Science", "General Science": "Science", "Biology": "Science", "Chemistry": "Science", "Physics": "Science"}
        mapped_subject = subject_map.get(curriculum_subject)
        if mapped_subject:
            results = results[results.Subject == mapped_subject]
        else:
            results = results.iloc[0:0]
    if subject != "All subjects":
        results = results[results.Subject == subject]
    results = results.sort_values("Similarity", ascending=False).head(8)
    st.subheader("Your learning matches")
    st.caption(f"Predicted sample-library subject: {predicted}. Similarity is a text-match score, not a probability.")
    if results.empty:
        st.info(f"No sample learning resources are available yet for {curriculum_subject} in this prototype. The subject is included in the CBE catalogue and its resources can be added next.")
    for _, item in results.iterrows():
        st.markdown(f'<div class="card"><b>{item["Topic"]}</b><br><small>{item["Subject"]} · Text similarity: {item["Similarity"]:.0%}</small><p>{item["Description"]}</p></div>', unsafe_allow_html=True)
else:
    st.subheader("Explore learning subjects")
    cols = st.columns(4)
    icons = {"Kiswahili":"📚","History":"🏛️","Mathematics":"➗","Science":"🔬"}
    for col, name in zip(cols, sorted(df.Subject.unique())):
        with col:
            col.metric(f'{icons[name]} {name}', int((df.Subject == name).sum()), "resources")
    st.subheader("Browse the resource library")
    st.caption("The catalogue covers the curriculum subject menu. Learning content is being added progressively; the table below shows the currently available sample resources.")
    browse = st.selectbox("Choose a sample-resource subject", ["All subjects"] + sorted(df.Subject.unique()), key="browse")
    view = df if browse == "All subjects" else df[df.Subject == browse]
    st.dataframe(view, use_container_width=True, hide_index=True)
with st.sidebar:
    st.title("🎓 Topher EduHub")
    st.write("Learn smarter. Discover more.")
    st.divider()
    st.write("**Designed for**")
    st.write("• Students\n• Teachers\n• Lifelong learners")
    st.info("Prototype release. The current app contains 20 sample resources; the research notebook contains the broader original dataset and experiments.")
    st.markdown("[View source repository](https://github.com/wambuachris38/smartlearn-ai-educational-resource-finder)")
st.divider()
st.caption("Topher EduHub • An education technology project by TOPHER")
