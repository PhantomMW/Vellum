# ◆ Vellum

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11-18181B?logo=python&logoColor=D8B46C)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50+-18181B?logo=streamlit&logoColor=D8B46C)
![Google Gemini](https://img.shields.io/badge/Google-Gemini-18181B?logo=google&logoColor=D8B46C)
![License](https://img.shields.io/badge/License-MIT-18181B?color=D8B46C)

</p>

<h3 align="center">
Career &amp; Resume Studio
</h3>

<p align="center">
Benchmark resumes against real hiring criteria, surface missing technical qualifications, rewrite weak impact statements, craft tailored cover letters and LinkedIn summaries, map career trajectories, and export print-ready executive PDF dossiers.
</p>

---

## Live Application

- **Streamlit Cloud:** https://vellum-cv.streamlit.app/
- **Repository:** https://github.com/PhantomMW/vellum

---

## Capabilities

| Module | Description |
|--------|-------------|
| **ATS Calibration** | Six-dimension audit covering Resume Quality, ATS Compatibility, Job Match, Grammar, Structure, and Keyword Density |
| **Skill Gap Matrix** | Separates verified technical & leadership competencies from missing role requirements |
| **Executive Dossier** | Hiring simulation verdict, strengths, critical gaps, priority action plan, and section-by-section critique |
| **Interactive Telemetry** | Editorial bar charts, competency radar, skills composition donut, and ATS readiness gauge |
| **Interview Prep** | Role-specific technical and behavioral interview questions tailored to your resume |
| **Deliverables Studio** | One-click Cover Letter, ATS Resume Rewrite, LinkedIn About section, Career Roadmap, and Resume Copilot Q&A |
| **Print-Ready PDFs** | Thread-safe, in-memory PDF exports for Executive Reports, Cover Letters, and Rewritten Resumes |
| **Audit History Vault** | Track score improvements across revisions |

---

## Local Setup

```bash
git clone https://github.com/PhantomMW/vellum.git
cd vellum
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=YOUR_API_KEY
```

Run the application:

```bash
streamlit run app.py
```

Run the automated test suite:

```bash
python -m unittest discover -s tests -v
```

---

## License

Released under the **MIT License**.
