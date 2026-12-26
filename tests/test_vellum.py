import io
import os
import sys
import glob
import py_compile
import unittest
import zipfile
from docx import Document
import pdfplumber

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from demo_data import DEMO_JOB_DESCRIPTION, DEMO_JOB_TITLE, DEMO_RESULT, DEMO_RESUME_TEXT
from grounding import extract_forbidden_terms, find_unverified_terms
from parser import extract_resume_bytes
from report import (
    FONT_BOLD,
    FONT_REGULAR,
    _ensure_unicode_fonts,
    build_career_kit_zip,
    generate_cover_letter_pdf,
    generate_interview_prep_pdf,
    generate_pdf,
    generate_rewritten_resume_pdf,
)
from utils import (
    build_resume_xray,
    compute_overall_score,
    extract_json_object,
    extract_resume_signals,
    safe_int,
    score_tier,
    slugify_filename,
)


class TestVellumIntegrity(unittest.TestCase):
    def test_no_bom_in_repository_files(self):
        """Ensure requirements.txt and all text source files are clean UTF-8 without BOM."""
        checked = 0
        for dirpath, _, filenames in os.walk(PROJECT_ROOT):
            if ".git" in dirpath or "__pycache__" in dirpath or "assets" in dirpath:
                continue
            for name in filenames:
                if name.endswith((".py", ".txt", ".md", ".toml", ".json", ".yml", ".yaml")):
                    full_path = os.path.join(dirpath, name)
                    with open(full_path, "rb") as fh:
                        head = fh.read(4)
                    self.assertFalse(head.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM found in {full_path}")
                    self.assertFalse(head.startswith(b"\xff\xfe"), f"UTF-16 LE BOM found in {full_path}")
                    self.assertFalse(head.startswith(b"\xfe\xff"), f"UTF-16 BE BOM found in {full_path}")
                    checked += 1
        self.assertGreater(checked, 10)

    def test_requirements_txt_valid_utf8_and_parseable(self):
        """Verify requirements.txt decodes cleanly as UTF-8 and every requirement spec is valid."""
        from packaging.requirements import Requirement

        req_path = os.path.join(PROJECT_ROOT, "requirements.txt")
        with open(req_path, "rb") as fh:
            raw = fh.read()
        self.assertFalse(raw.startswith((b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")))
        text = raw.decode("utf-8")
        lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        self.assertGreaterEqual(len(lines), 7)
        for ln in lines:
            req = Requirement(ln)
            self.assertTrue(req.name)

    def test_all_python_files_compile(self):
        py_files = glob.glob(os.path.join(PROJECT_ROOT, "*.py")) + glob.glob(
            os.path.join(PROJECT_ROOT, "components", "*.py")
        )
        for path in py_files:
            py_compile.compile(path, doraise=True)

    def test_utils_scoring_and_signals(self):
        self.assertEqual(safe_int("85%"), 85)
        self.assertEqual(safe_int(None), 0)
        self.assertEqual(safe_int(True), 0)
        self.assertEqual(safe_int(150), 100)

        for bad in ("[]", "null", '"hello"', "123"):
            with self.assertRaises(ValueError):
                extract_json_object(bad)

        overall = compute_overall_score(DEMO_RESULT)
        self.assertTrue(0 <= overall <= 100)
        self.assertEqual(score_tier(90)[1], "Strong")
        self.assertEqual(score_tier(72)[1], "Competitive")
        self.assertEqual(score_tier(55)[1], "Fair")
        self.assertEqual(score_tier(40)[1], "Needs Work")
        self.assertEqual(slugify_filename("Senior R&D / C++ Engineer!"), "Senior_R_D_C_Engineer")

        sample = (
            "John Doe\n"
            "2021 - 2023 US Operations\n"
            "WORK EXPERIENCE\n"
            "Saved $500 and $2.5M and 100,000+ users on 64 x86 servers\n"
            "CORE SKILLS\n"
            "Python, Docker\n"
            "RELEVANT PROJECTS\n"
            "Built telemetry service"
        )
        sig = extract_resume_signals(sample)
        self.assertFalse(sig["has_phone"])
        self.assertEqual(sig["metrics_count"], 3)
        self.assertEqual(set(sig["sections"]), {"Experience", "Skills", "Projects"})

    def test_resume_xray_and_provenance(self):
        text = (
            "EXPERIENCE\n"
            "Responsible for building Python APIs, reducing latency by 42% and saving $42K/year.\n"
            "SKILLS\n"
            "Python, Kubernetes\n"
        )
        html_out, counts = build_resume_xray(text, matched_skills=["Python", "Kubernetes"])
        self.assertIn("xray-skill", html_out)
        self.assertIn("xray-metric", html_out)
        self.assertIn("xray-weak", html_out)
        self.assertGreaterEqual(counts["skill_hits"], 2)
        self.assertGreaterEqual(counts["metric_hits"], 2)
        self.assertGreaterEqual(counts["weak_hits"], 1)
        self.assertIn("Kubernetes", counts["skills_only"])
        self.assertNotIn("Python", counts["skills_only"])

    def test_docx_parser_english_and_arabic(self):
        doc = Document()
        doc.sections[0].header.paragraphs[0].text = "أحمد علي | ahmed@example.com | +20 100 555 0199"
        doc.add_heading("Experience", level=1)
        doc.add_paragraph("تطوير أنظمة مدمجة عالية الكفاءة باستخدام C++ و FreeRTOS بنسبة تحسن 40%.")
        tbl = doc.add_table(rows=1, cols=2)
        tbl.cell(0, 0).text = "Python"
        tbl.cell(0, 1).text = "Docker"
        buf = io.BytesIO()
        doc.save(buf)

        extracted, err = extract_resume_bytes(buf.getvalue(), "arabic_cv.docx")
        self.assertEqual(err, "")
        self.assertIn("ahmed@example.com", extracted)
        self.assertIn("أحمد علي", extracted)
        self.assertIn("FreeRTOS", extracted)
        self.assertIn("Docker", extracted)

    def test_unicode_and_arabic_pdf_exports(self):
        """Verify Unicode TrueType fonts register and Arabic + English PDFs export and parse cleanly."""
        _ensure_unicode_fonts()
        import report as report_mod

        self.assertEqual(report_mod.FONT_REGULAR, "VellumSans")
        self.assertEqual(report_mod.FONT_BOLD, "VellumSans-Bold")

        arabic_result = dict(DEMO_RESULT)
        arabic_result["summary"] = "مهندس برمجيات متميز بخبرة 5 سنوات في تطوير أنظمة Python و Docker."
        arabic_result["hiring_reason"] = "مرشح قوي جداً بفضل النتائج الموثقة والأرقام الحقيقية."
        arabic_result["strengths"] = ["خبرة عملية قوية في أنظمة الوقت الحقيقي FreeRTOS", "خفض زمن الاستجابة بنسبة 45%"]

        pdf_audit = generate_pdf(arabic_result, "مهندس برمجيات أول — Senior Engineer")
        pdf_cover = generate_cover_letter_pdf(
            "السادة فريق التوظيف،\nأتقدم لوظيفة مهندس برمجيات أول بخبرة عملية في Python و PostgreSQL."
        )
        pdf_rewrite = generate_rewritten_resume_pdf(
            "# أحمد محمد\nالقاهرة، مصر | ahmed@example.com\n## الخبرة العملية\n- تطوير خدمات خلفية باستخدام Python و Docker."
        )
        pdf_interview = generate_interview_prep_pdf(
            arabic_result,
            "مهندس برمجيات أول",
            answers={0: "قمت بتحسين زمن الاستجابة بنسبة 45% باستخدام التخزين المؤقت."},
            evals={0: {"score": 9, "what_to_improve": ["اذكر حجم الفريق"], "model_answer": "قدت تحسين الأداء بنسبة 45%."}},
        )

        for pdf_bytes in (pdf_audit, pdf_cover, pdf_rewrite, pdf_interview):
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                self.assertGreaterEqual(len(pdf.pages), 1)
                extracted_text = "\n".join(p.extract_text() or "" for p in pdf.pages)
                self.assertTrue(len(extracted_text.strip()) > 20)

        kit_zip = build_career_kit_zip(
            result=arabic_result,
            job_title="Senior Embedded Engineer",
            cover_letter="Dear Team,\nGrounded letter.",
            rewritten_resume="# Alex\n## Summary\nSenior engineer.",
            linkedin_summary="Embedded systems specialist.",
            career={"career_level": "Senior", "next_role": "Staff", "skills_to_learn": ["Rust"]},
        )
        with zipfile.ZipFile(io.BytesIO(kit_zip), "r") as zf:
            names = set(zf.namelist())
            self.assertGreaterEqual(len(names), 8)

    def test_zero_fabrication_guardrails_present_in_prompts(self):
        """Ensure all AI generator modules enforce strict zero-fabrication grounding instructions."""
        for filename in ("resume_chat.py", "cover_letter.py", "rewrite.py", "linkedin_summary.py", "interview_coach.py"):
            with open(os.path.join(PROJECT_ROOT, filename), "r", encoding="utf-8") as fh:
                src = fh.read().lower()
            self.assertIn("zero-fabrication", src, f"Missing zero-fabrication guardrail in {filename}")

    def test_grounding_detects_demo_cover_letter_hallucinations(self):
        """Reproduce the exact demo bug: catch 'Git CI/CD' and 'Zephyr' absent from DEMO_RESUME_TEXT."""
        forbidden = extract_forbidden_terms(
            resume_text=DEMO_RESUME_TEXT,
            missing_skills=DEMO_RESULT["missing_skills"],
            job_description=DEMO_JOB_DESCRIPTION,
        )
        forbidden_low = [t.lower() for t in forbidden]
        self.assertTrue(any("ci/cd" in t for t in forbidden_low))
        self.assertTrue(any("zephyr" in t for t in forbidden_low))
        # Verified skills from DEMO_RESUME_TEXT must NOT be flagged
        self.assertNotIn("freertos", forbidden_low)
        self.assertNotIn("python", forbidden_low)
        self.assertNotIn("git", forbidden_low)

        hallucinated = (
            "I bring extensive experience with STM32, FreeRTOS, Git CI/CD workflows, and Zephyr RTOS "
            "to deliver deterministic embedded firmware."
        )
        flagged = find_unverified_terms(
            hallucinated,
            resume_text=DEMO_RESUME_TEXT,
            missing_skills=DEMO_RESULT["missing_skills"],
            job_description=DEMO_JOB_DESCRIPTION,
            ignore_bracketed=False,
        )
        flagged_low = " ".join(flagged).lower()
        self.assertIn("ci/cd", flagged_low)
        self.assertIn("zephyr", flagged_low)

        clean_draft = (
            "At Apex Robotics Inc., I architected FreeRTOS firmware on STM32H7 using C++17, CAN-FD, "
            "DMA ring buffers, and Python HIL regression testing with Git version control."
        )
        self.assertEqual(
            find_unverified_terms(
                clean_draft,
                resume_text=DEMO_RESUME_TEXT,
                missing_skills=DEMO_RESULT["missing_skills"],
                job_description=DEMO_JOB_DESCRIPTION,
                ignore_bracketed=False,
            ),
            [],
        )

    def test_cover_letter_post_generation_repair_removes_unverified_claims(self):
        """Verify generate_cover_letter automatically detects and repairs hallucinated claims."""
        from unittest.mock import patch
        import cover_letter

        bad_first_draft = (
            "I bring extensive experience with **FreeRTOS**, Git CI/CD workflows, and Zephyr development "
            "for autonomous robotics."
        )
        repaired_clean_draft = (
            "At Apex Robotics Inc., I architected FreeRTOS firmware on STM32H7 using C++17 and CAN-FD "
            "for autonomous robotics."
        )

        with patch.object(
            cover_letter,
            "generate_ai_response",
            side_effect=[bad_first_draft, repaired_clean_draft],
        ) as mock_ai:
            out = cover_letter.generate_cover_letter(
                DEMO_RESUME_TEXT,
                DEMO_JOB_TITLE,
                DEMO_JOB_DESCRIPTION,
                missing_skills=DEMO_RESULT["missing_skills"],
            )
            self.assertEqual(mock_ai.call_count, 2, "Expected automatic post-generation repair pass")
            self.assertNotIn("CI/CD", out)
            self.assertNotIn("Zephyr", out)
            self.assertNotIn("**", out)
            self.assertEqual(
                find_unverified_terms(
                    out,
                    DEMO_RESUME_TEXT,
                    missing_skills=DEMO_RESULT["missing_skills"],
                    job_description=DEMO_JOB_DESCRIPTION,
                ),
                [],
            )

    def test_rewrite_grounding_allows_bracketed_placeholders_only(self):
        """Ensure Resume Rewrite allows [ADD IF APPLICABLE: ...] while catching unbracketed hallucinations."""
        with_placeholder = (
            "# Alex Mercer\n## Experience\n"
            "- Built FreeRTOS motor control loops on STM32H7.\n"
            "- [ADD IF APPLICABLE: Describe any Ceedling or GitHub Actions CI experience]\n"
        )
        self.assertEqual(
            find_unverified_terms(
                with_placeholder,
                DEMO_RESUME_TEXT,
                missing_skills=DEMO_RESULT["missing_skills"],
                job_description=DEMO_JOB_DESCRIPTION,
                ignore_bracketed=True,
            ),
            [],
        )

        unbracketed_hallucination = (
            "# Alex Mercer\n## Experience\n"
            "- Built automated Ceedling unit test pipelines on GitHub Actions.\n"
        )
        flagged = find_unverified_terms(
            unbracketed_hallucination,
            DEMO_RESUME_TEXT,
            missing_skills=DEMO_RESULT["missing_skills"],
            job_description=DEMO_JOB_DESCRIPTION,
            ignore_bracketed=True,
        )
        flagged_low = " ".join(flagged).lower()
        self.assertIn("ceedling", flagged_low)
        self.assertIn("github actions", flagged_low)

    def test_streamlit_apptest_all_workspaces(self):
        from streamlit.testing.v1 import AppTest

        at = AppTest.from_file(os.path.join(PROJECT_ROOT, "app.py"), default_timeout=25)
        at.run()
        self.assertFalse(at.exception, f"Intake raised exception: {at.exception}")

        at.session_state["result"] = DEMO_RESULT
        at.session_state["previous_result"] = dict(DEMO_RESULT, ats_score=80, resume_score=78)
        at.session_state["resume_text"] = DEMO_RESUME_TEXT
        at.session_state["job_title"] = DEMO_JOB_TITLE
        at.session_state["job_description"] = "FreeRTOS C++ STM32"
        at.session_state["cover_letter"] = "Dear Hiring Manager,\nVerified background."
        at.session_state["rewritten_resume"] = "# Alex Mercer\n## Summary\n- Built FreeRTOS firmware"
        at.session_state["linkedin_summary"] = "Embedded & Robotics Engineer."
        at.session_state["session_history"] = [
            {
                "job": "Embedded Engineer",
                "ats": 82,
                "resume": 79,
                "job_match": 80,
                "decision": "Recommended",
                "timestamp": "2026-12-26 12:00",
                "snapshot": DEMO_RESULT,
                "resume_text": DEMO_RESUME_TEXT,
                "job_description": "STM32",
            }
        ]

        for page in ("intake", "dashboard", "skills", "reviews", "interview", "deliverables", "copilot", "history"):
            at.session_state["active_page"] = page
            at.run()
            self.assertFalse(at.exception, f"Workspace '{page}' raised exception: {at.exception}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
