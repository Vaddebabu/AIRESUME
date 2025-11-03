import base64
import io
import os
import streamlit as st
from dotenv import load_dotenv
from pdf2image import convert_from_bytes
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import google.generativeai as genai

# ------------------- SETUP -------------------
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
st.set_page_config(page_title="AI Resume Analyser", page_icon="🧠", layout="centered")

# ------------------- HELPER FUNCTIONS -------------------
def input_pdf_setup(uploaded_file):
    if uploaded_file:
        images = convert_from_bytes(
            uploaded_file.read(),
            poppler_path=r"D:\\software ides\\poppler-25.07.0\\Library\\bin"
        )
        img_byte_arr = io.BytesIO()
        images[0].save(img_byte_arr, format='JPEG')
        img_byte_arr = img_byte_arr.getvalue()
        return [{"mime_type": "image/png", "data": base64.b64encode(img_byte_arr).decode()}]
    return None


def get_gemini_response(prompt, pdf_content, jd_text):
    try:
        model = genai.GenerativeModel("models/gemini-2.0-flash")
        response = model.generate_content([prompt, jd_text, pdf_content[0]])
        return response.text if response else "No response from model."
    except Exception as e:
        return f"⚠️ Error: {str(e)}"


def create_docx(text):
    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)
    byte_io = io.BytesIO()
    doc.save(byte_io)
    byte_io.seek(0)
    return byte_io


def create_pdf(text):
    byte_io = io.BytesIO()
    pdf = canvas.Canvas(byte_io, pagesize=letter)
    width, height = letter
    y = height - 50
    for line in text.split("\n"):
        pdf.drawString(50, y, line)
        y -= 15
        if y < 50:
            pdf.showPage()
            y = height - 50
    pdf.save()
    byte_io.seek(0)
    return byte_io


# ------------------- CSS -------------------
st.markdown("""
<style>
body {
  background: linear-gradient(160deg, #0f0c29, #302b63, #24243e);
  font-family: 'Poppins', sans-serif;
  color: white;
  overflow-x: hidden;
}

/* Realistic falling resumes */
@keyframes fall {
  0% { transform: translateY(-10vh) rotate(0deg); opacity: 1; }
  85% { transform: translateY(85vh) rotate(340deg); opacity: 1; }
  100% { transform: translateY(100vh) rotate(380deg); opacity: 0; }
}

.resume {
  position: fixed;
  width: 150px;
  height: 180px;
  background: linear-gradient(135deg, #ffffff 0%, #f0f0f0 100%);
  border-radius: 10px;
  box-shadow: 0 10px 25px rgba(255,255,255,0.15);
  animation: fall linear infinite;
  border: 2px solid rgba(255,255,255,0.2);
  overflow: hidden;
}

.resume-content {
  position: relative;
  width: 100%;
  height: 100%;
  padding: 8px;
  box-sizing: border-box;
}

.resume-header {
  font-weight: 700;
  color: #007cf0;
  text-align: center;
  font-size: 13px;
}

.resume-photo {
  width: 45px;
  height: 45px;
  background: #ccc;
  border-radius: 50%;
  margin: 6px auto;
  border: 2px solid #007cf0;
}

.resume-line {
  width: 80%;
  height: 6px;
  background: rgba(0,0,0,0.1);
  border-radius: 4px;
  margin: 4px auto;
}

/* Dustbin bottom-right */
.trash-bin {
  position: fixed;
  bottom: 25px;
  right: 45px;
  width: 140px;
  height: 90px;
  background: rgba(255,255,255,0.1);
  border: 3px solid rgba(255,255,255,0.3);
  border-top: none;
  border-radius: 0 0 80px 80px;
  box-shadow: inset 0 -10px 20px rgba(0,0,0,0.4);
  text-align: center;
}

.trash-bin::before {
  content: "🗑️";
  position: absolute;
  top: -60px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 50px;
  opacity: 0.8;
}

/* JD box */
.jd-box {
  margin-top: 130px;
  background: rgba(255,255,255,0.1);
  border-radius: 25px;
  padding: 2rem;
  text-align: center;
  backdrop-filter: blur(10px);
  animation: glow 2s ease-in-out infinite alternate;
  z-index: 5;
  position: relative;
}

@keyframes glow {
  from { box-shadow: 0 0 25px #00f5a0; }
  to { box-shadow: 0 0 45px #ff6b6b; }
}

/* JOB DESCRIPTION TEXTAREA */
.stTextArea textarea {
  background: #ffffff; /* white background */
  color: #000000; /* black text */
  border-radius: 10px;
  font-size: 15px;
  border: 1px solid #ccc;
  padding: 10px;
  position: relative;
  z-index: 10;
}

/* Buttons */
.stButton>button {
  background: linear-gradient(90deg, #00dfd8, #007cf0);
  border: none;
  color: white;
  padding: 12px 30px;
  border-radius: 12px;
  font-weight: bold;
  transition: 0.3s;
  z-index: 10;
}
.stButton>button:hover {
  transform: scale(1.08);
  background: linear-gradient(90deg, #ff6b6b, #ffd93d);
}
</style>
""", unsafe_allow_html=True)

# ------------------- Falling realistic resumes -------------------
for i in range(25):
    st.markdown(
        f"""
        <div class='resume' style='left:{(i*3.5)%100}%; animation-delay:{i*0.6}s; animation-duration:{9 + (i%6)}s;'>
            <div class='resume-content'>
                <div class='resume-header'>RESUME</div>
                <div class='resume-photo'></div>
                <div class='resume-line'></div>
                <div class='resume-line'></div>
                <div class='resume-line' style='width:60%;'></div>
                <div class='resume-line' style='width:75%;'></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<div class='trash-bin'></div>", unsafe_allow_html=True)

# ------------------- HEADER -------------------
st.markdown("<h1 style='text-align:center; color:#00DFD8; font-weight:700; position:relative; z-index:10;'>🤖 AI Resume Builder</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align:center; color:#ddd; position:relative; z-index:10;'>Turning failed resumes into winning stories ✨</h4>", unsafe_allow_html=True)

# ------------------- JD Section -------------------
st.markdown("""
<div class='jd-box'>
  <h2>💼 Upload Your Job Description</h2>
  <p style='color:#ccc;'>Paste your JD here — I’ll optimize your resume to perfectly match it for ATS screening and recruiter preference.</p>
</div>
""", unsafe_allow_html=True)

# ------------------- Inputs -------------------
input_text = st.text_area("📝 Job Description", height=220, placeholder="Paste or type your job description here...", key="jd_text", help="Enter the full job description here — it stays visible while processing.")
uploaded_file = st.file_uploader("📂 Upload Your Current Resume (PDF)", type=["pdf"], key="resume_upload")

col1, col2 = st.columns(2)
with col1:
    analyze_btn = st.button("🔍 Analyze Resume")
with col2:
    match_btn = st.button("📊 Get ATS Match")

# ------------------- PROMPTS -------------------
review_prompt = """
You are a professional HR analyst. Review this resume against the job description and identify:
- Strengths
- Weaknesses
- Areas of improvement
Return a clear, structured summary.
"""
match_prompt = """
You are an ATS system evaluator. Compare this resume against the job description and return:
- Overall match percentage
- Missing critical skills
- Summary of fitment
"""
optimize_prompt = """
You are a senior resume optimization specialist. Rewrite this resume to be 100% ATS compatible and recruiter-friendly for the given JD.
Return only the optimized resume text.
"""

# ------------------- MAIN LOGIC -------------------
if analyze_btn and uploaded_file:
    pdf_content = input_pdf_setup(uploaded_file)
    response = get_gemini_response(review_prompt, pdf_content, input_text)
    st.subheader("🧩 Resume Analysis Result")
    st.write(response)

elif match_btn and uploaded_file:
    pdf_content = input_pdf_setup(uploaded_file)
    response = get_gemini_response(match_prompt, pdf_content, input_text)
    st.subheader("📊 ATS Match Result")
    st.write(response)

    if st.button("✨ Generate Optimized Resume"):
        optimized_resume = get_gemini_response(optimize_prompt, pdf_content, input_text)
        st.success("✅ Resume Optimized Successfully!")
        st.text_area("Optimized Resume Preview", optimized_resume, height=400)

        file_format = st.radio("💾 Choose Download Format", ["PDF", "Word (.docx)"], horizontal=True)
        if file_format == "PDF":
            pdf_data = create_pdf(optimized_resume)
            st.download_button("📄 Download as PDF", data=pdf_data, file_name="Optimized_Resume.pdf", mime="application/pdf")
        else:
            docx_data = create_docx(optimized_resume)
            st.download_button("📝 Download as Word", data=docx_data, file_name="Optimized_Resume.docx",
                               mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

elif (analyze_btn or match_btn) and not uploaded_file:
    st.warning("⚠️ Please upload your resume first.")
