# import streamlit as st
# import requests

# st.title("📄 Resume Auto-Filler")

# uploaded_file = st.file_uploader("Upload your Resume (PDF/DOCX)", type=["pdf", "docx"])

# if uploaded_file:
#     if st.button("Extract Data"):
#         with st.spinner("Processing..."):
#             # Send file to FastAPI
#             files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
#             response = requests.post("http://localhost:8000/parse-resume", files=files)
            
#             if response.status_code == 200:
#                 data = response.json()
#                 st.success("Data Extracted!")
                
#                 # These fields simulate your "Job Portal" profile
#                 with st.form("profile_form"):
#                     st.subheader("User Profile Preview")
#                     name = st.text_input("Full Name", value=data.get("full_name", ""))
#                     summary = st.text_area("Professional Summary", value=data.get("summary", ""))
#                     skills = st.multiselect("Skills", options=data.get("skills", []), default=data.get("skills", []))
                    
#                     if st.form_submit_button("Save to Portal"):
#                         st.info("Data saved successfully (Mocked)")
#             else:
#                 st.error("Failed to parse resume.")

import streamlit as st
import requests

st.set_page_config(page_title="AI Profiler", layout="wide")
st.title("📄 Resume Auto-Filler")

uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx"])

if uploaded_file:
    if st.button("🚀 Process Resume"):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
        res = requests.post("http://localhost:8000/parse-resume", files=files)
        
        if res.status_code == 200:
            data = res.json()
            
            # Header Info
            st.header(f"👤 {data['full_name']}")
            st.caption(f"📍 {data['location']} | ✉️ {data['contact_info']['email']} | 📞 {data['contact_info']['phone']}")
            
            st.subheader("About")
            st.write(data['summary'])

            # Skills Tags
            st.subheader("🛠 Skills")
            st.write(", ".join(data['skills']))

            # Multi-column layout for details
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("💼 Experience")
                for exp in data['experience']:
                    st.markdown(f"**{exp['job_title']}** @ {exp['company']} ({exp['duration']})")
                    for r in exp['responsibilities']:
                        st.markdown(f"- {r}")
                
                st.subheader("🎓 Education")
                for edu in data['education']:
                    st.write(f"**{edu['degree']}** - {edu['institution']} ({edu['year']})")

            with col2:
                st.subheader("🚀 Projects")
                for p in data['projects']:
                    with st.expander(p['name']):
                        st.write(p['description'])
                        st.info(f"Tech: {', '.join(p['tech_used'])}")

                st.subheader("📜 Certifications")
                for c in data['certifications_and_publications']:
                    st.success(f"{c['title']} ({c['issuer']})")

        else:
            st.error("Extraction failed.")