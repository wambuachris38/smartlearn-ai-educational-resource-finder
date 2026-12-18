import os
from datetime import datetime, timezone

import streamlit as st
from supabase import create_client

st.set_page_config(page_title="TOPHER EduHub Admin", page_icon="🔐", layout="wide")

st.markdown("""
<style>
.stApp { background: #f6f7fb; }
.hero { background: linear-gradient(120deg,#111c38,#263e6b); padding: 1.6rem 2rem; border-radius: 18px; color: white; }
.hero h1 { color: white; margin: .25rem 0; }
</style>
<div class="hero">
<div style="color:#ff9d2e;font-weight:800;letter-spacing:.14em">TOPHER • PRIVATE ADMINISTRATION</div>
<h1>EduHub Admin Portal</h1>
<div>Manage accounts and learning materials.</div>
</div>
""", unsafe_allow_html=True)

def get_client():
    url = st.secrets.get("SUPABASE_URL") or os.getenv("SUPABASE_URL")
    key = st.secrets.get("SUPABASE_ANON_KEY") or os.getenv("SUPABASE_ANON_KEY")
    if url and key:
        return create_client(url, key)
    return None

supabase = get_client()
if "admin_user" not in st.session_state:
    st.session_state.admin_user = None
if "supabase_access_token" not in st.session_state:
    st.session_state.supabase_access_token = None
if "supabase_refresh_token" not in st.session_state:
    st.session_state.supabase_refresh_token = None

# Streamlit reruns the script and creates a new Supabase client. Restore the
# authenticated session from Streamlit's server-side session state each time.
if supabase and st.session_state.supabase_access_token and st.session_state.supabase_refresh_token:
    try:
        restored = supabase.auth.set_session(
            st.session_state.supabase_access_token,
            st.session_state.supabase_refresh_token
        )
        if restored and restored.session:
            st.session_state.supabase_access_token = restored.session.access_token
            st.session_state.supabase_refresh_token = restored.session.refresh_token
    except Exception:
        st.session_state.admin_user = None
        st.session_state.supabase_access_token = None
        st.session_state.supabase_refresh_token = None

if not supabase:
    st.error("Supabase is not configured. Add SUPABASE_URL and SUPABASE_ANON_KEY to this app's Streamlit secrets.")
    st.stop()

def admin_login():
    st.subheader("Administrator sign in")
    with st.form("admin_login"):
        email = st.text_input("Admin email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Sign in", use_container_width=True)
    if submit:
        try:
            result = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
            if not result.session:
                st.error("Supabase did not return a login session. Please try again.")
                return
            # Keep tokens only in this server-side Streamlit session so they
            # survive reruns; never put them in the page or URL.
            st.session_state.supabase_access_token = result.session.access_token
            st.session_state.supabase_refresh_token = result.session.refresh_token
            # The RPC checks the role on the server; client-side role values are never trusted.
            check = supabase.rpc("is_eduhub_admin").execute()
            if check.data is not True:
                supabase.auth.sign_out()
                st.session_state.supabase_access_token = None
                st.session_state.supabase_refresh_token = None
                st.error("This account is not authorised to access the admin portal. Confirm its role is admin in Supabase.")
                return
            st.session_state.admin_user = {"id": result.user.id, "email": result.user.email}
            st.rerun()
        except Exception as exc:
            st.error(f"Sign-in failed: {exc}")

if st.session_state.admin_user is None:
    admin_login()
    st.stop()

try:
    if supabase.rpc("is_eduhub_admin").execute().data is not True:
        st.session_state.admin_user = None
        st.error("Admin access could not be verified. Please sign in again.")
        st.stop()
except Exception as exc:
    st.error("Could not verify administrator permissions. Confirm that admin_portal_schema.sql has been run in Supabase.")
    st.exception(exc)
    st.stop()

with st.sidebar:
    st.write("**Signed in as**")
    st.write(st.session_state.admin_user["email"])
    if st.button("Log out", use_container_width=True):
        supabase.auth.sign_out()
        st.session_state.admin_user = None
        st.session_state.supabase_access_token = None
        st.session_state.supabase_refresh_token = None
        st.rerun()

users_tab, upload_tab, library_tab = st.tabs(["👥 Accounts", "⬆️ Upload materials", "📚 Material library"])

with users_tab:
    st.subheader("Registered accounts")
    st.caption("Account details are read from the protected profiles table.")
    if st.button("Refresh accounts"):
        st.rerun()
    try:
        users = supabase.rpc("admin_list_eduhub_users").execute().data or []
        st.metric("Total registered accounts", len(users))
        if users:
            st.dataframe(users, use_container_width=True, hide_index=True)
        else:
            st.info("No registered accounts were found.")
    except Exception as exc:
        st.error("Could not load accounts. Check the admin SQL setup.")
        st.exception(exc)

with upload_tab:
    st.subheader("Upload learning materials")
    st.write("Upload original notes, worksheets, revision papers, lesson resources and other materials you are authorised to share.")
    with st.form("material_upload", clear_on_submit=True):
        title = st.text_input("Material title")
        grade = st.selectbox("Grade", [f"Grade {n}" for n in range(1, 12)])
        subject = st.text_input("Subject / learning area")
        pathway = st.selectbox("Pathway (Senior School)", ["Not applicable", "STEM", "Social Sciences", "Arts and Sports Science"])
        topic = st.text_input("Topic / strand")
        description = st.text_area("Short description")
        uploaded = st.file_uploader("Choose a file", type=["pdf","doc","docx","ppt","pptx","txt","png","jpg","jpeg","xlsx","csv"])
        publish = st.checkbox("Make available in the student and teacher library", value=True)
        submit_upload = st.form_submit_button("Upload material", use_container_width=True)
    if submit_upload:
        if not title.strip() or not subject.strip() or uploaded is None:
            st.error("Enter a title and subject, then choose a file.")
        else:
            try:
                safe_name = uploaded.name.replace("/", "_").replace("\\", "_")
                object_path = f"{grade.lower().replace(' ', '-')}/{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}_{safe_name}"
                payload = uploaded.getvalue()
                supabase.storage.from_("eduhub-materials").upload(
                    object_path, payload,
                    {"content-type": uploaded.type or "application/octet-stream", "upsert": "false"}
                )
                record = {
                    "title": title.strip(), "grade": grade, "subject": subject.strip(),
                    "pathway": None if pathway == "Not applicable" else pathway,
                    "topic": topic.strip() or None, "description": description.strip() or None,
                    "file_path": object_path, "file_name": uploaded.name,
                    "mime_type": uploaded.type or "application/octet-stream",
                    "published": publish, "uploaded_by": st.session_state.admin_user["id"]
                }
                supabase.table("learning_materials").insert(record).execute()
                st.success("Material uploaded successfully.")
            except Exception as exc:
                st.error("Upload failed. Confirm the storage bucket and admin policies are installed.")
                st.exception(exc)

with library_tab:
    st.subheader("Uploaded materials")
    try:
        materials = supabase.table("learning_materials").select(
            "id,title,grade,subject,pathway,topic,file_name,published,created_at"
        ).order("created_at", desc=True).execute().data or []
        st.metric("Materials uploaded", len(materials))
        if materials:
            st.dataframe(materials, use_container_width=True, hide_index=True)
            ids = {f"{m['title']} — {m['grade']} — {m['file_name']}": m["id"] for m in materials}
            selected = st.selectbox("Select a material to change its visibility", list(ids))
            if st.button("Toggle published status"):
                current = next(m for m in materials if m["id"] == ids[selected])
                supabase.table("learning_materials").update(
                    {"published": not current["published"]}
                ).eq("id", current["id"]).execute()
                st.success("Visibility updated.")
                st.rerun()
        else:
            st.info("No materials uploaded yet.")
    except Exception as exc:
        st.error("Could not load the material library. Check the admin SQL setup.")
        st.exception(exc)
