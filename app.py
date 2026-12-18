import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.svm import LinearSVC

st.set_page_config(page_title="Topher EduHub", page_icon="🎓", layout="wide")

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
qcol,fcol = st.columns([3,1])
with qcol:
    query = st.text_input("What would you like to learn?", placeholder="e.g. Explain how photosynthesis works")
with fcol:
    subject = st.selectbox("Filter subject", ["All subjects"] + sorted(df["Subject"].unique()))
if query.strip():
    scores = cosine_similarity(vectorizer.transform([query]), matrix).ravel()
    query_vector = vectorizer.transform([query])
    predicted = model.predict(query_vector)[0]
    results = df.copy()
    results["Similarity"] = scores
    if subject != "All subjects":
        results = results[results.Subject == subject]
    results = results.sort_values("Similarity", ascending=False).head(8)
    st.subheader("Your learning matches")
    st.caption(f"Predicted subject: {predicted}. Similarity is a text-match score, not a probability.")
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
    browse = st.selectbox("Choose a subject", ["All subjects"] + sorted(df.Subject.unique()), key="browse")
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
