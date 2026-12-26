import re


# High-signal technical / workflow terms commonly present in job descriptions
# that LLMs frequently hallucinate into cover letters or rewrites if not checked.
KNOWN_TECH_PATTERNS = (
    "Git CI/CD",
    "Firmware CI/CD",
    "CI/CD",
    "GitHub Actions",
    "GitLab CI",
    "Jenkins",
    "CircleCI",
    "Travis CI",
    "Zephyr RTOS",
    "Zephyr",
    "FreeRTOS",
    "ThreadX",
    "VxWorks",
    "QNX",
    "MISRA C++",
    "MISRA C",
    "MISRA",
    "AUTOSAR",
    "ISO 26262",
    "DO-178C",
    "GoogleTest",
    "Ceedling",
    "Unity Test",
    "clang-tidy",
    "Cppcheck",
    "Valgrind",
    "Kubernetes",
    "Docker",
    "Terraform",
    "Ansible",
    "GraphQL",
    "gRPC",
    "Kafka",
    "RabbitMQ",
    "Redis",
    "PostgreSQL",
    "MongoDB",
    "Snowflake",
    "Databricks",
    "Spark",
    "Airflow",
    "PyTorch",
    "TensorFlow",
    "LangChain",
    "Next.js",
    "React",
    "TypeScript",
    "Rust",
    "Golang",
    "AWS",
    "GCP",
    "Azure",
    "Vercel",
    "Cloudflare",
)

# Short/generic words that should never be flagged on their own as standalone terms
_STOP_TERMS = {
    "git",
    "unit",
    "test",
    "testing",
    "firmware",
    "software",
    "hardware",
    "system",
    "systems",
    "code",
    "coding",
    "standard",
    "standards",
    "analysis",
    "static",
    "design",
    "cloud",
    "data",
    "api",
    "apis",
    "tools",
    "tool",
    "workflows",
    "workflow",
    "pipeline",
    "pipelines",
    "engineering",
    "development",
    "management",
    "leadership",
    "experience",
    "skills",
    "rtos",
}


def _term_pattern(term):
    esc = re.escape(term.strip())
    prefix = r"\b" if term[0].isalnum() else r"(?<!\w)"
    suffix = r"\b" if term[-1].isalnum() else r"(?!\w)"
    return re.compile(f"{prefix}{esc}{suffix}", flags=re.IGNORECASE)


def _term_present(term, text):
    if not term or not text:
        return False
    return bool(_term_pattern(term).search(text))


def _expand_skill_variants(raw_skill):
    """
    Expand compound skill labels like 'GitHub Actions / Firmware CI/CD' or
    'Unit Testing (GoogleTest / Ceedling)' or 'Zephyr RTOS' into atomic checkable terms.
    """
    variants = []
    text = str(raw_skill or "").strip()
    if not text:
        return variants

    # Split on '/', ',', '(', ')', '|', ';' while preserving 'CI/CD' intact
    protected = re.sub(r"\bCI/CD\b", "__CICD__", text, flags=re.IGNORECASE)
    parts = re.split(r"[/,()|;]+", protected)

    for part in parts:
        clean = part.replace("__CICD__", "CI/CD").strip()
        if len(clean) < 2:
            continue
        variants.append(clean)

        # If a phrase ends with RTOS / C++ / CI/CD, also extract the distinctive head/tail tokens
        if re.search(r"\bCI/CD\b", clean, flags=re.IGNORECASE):
            variants.append("CI/CD")
            variants.append("Git CI/CD")
        if re.search(r"\bRTOS\b", clean, flags=re.IGNORECASE):
            head = re.sub(r"\bRTOS\b", "", clean, flags=re.IGNORECASE).strip()
            if len(head) >= 3 and head.lower() not in _STOP_TERMS:
                variants.append(head)
        if re.search(r"\bMISRA\b", clean, flags=re.IGNORECASE):
            variants.append("MISRA")

    # Deduplicate preserving longest-first priority
    unique = {}
    for v in variants:
        k = v.lower()
        if k not in _STOP_TERMS and len(v) >= 2:
            unique[k] = v
    return sorted(unique.values(), key=len, reverse=True)


def extract_forbidden_terms(resume_text, missing_skills=None, job_description=None):
    """
    Deterministically compute technical tools/skills present in missing_skills or
    job_description that do NOT appear anywhere in resume_text.
    """
    resume = str(resume_text or "")
    jd = str(job_description or "")
    candidates = {}

    # 1. Expand audit missing_skills
    for skill in (missing_skills or []):
        for variant in _expand_skill_variants(skill):
            if not _term_present(variant, resume):
                candidates[variant.lower()] = variant

    # 2. Scan job_description against curated high-risk technical terms
    if jd:
        for tech in KNOWN_TECH_PATTERNS:
            if _term_present(tech, jd) and not _term_present(tech, resume):
                candidates[tech.lower()] = tech
                if tech.upper() == "CI/CD":
                    if not _term_present("Git CI/CD", resume):
                        candidates["git ci/cd"] = "Git CI/CD"

        # Also catch explicit CamelCase / hyphenated tech tokens from JD (e.g. clang-tidy, GoogleTest)
        for m in re.finditer(r"\b(?:[A-Z][a-z]+[A-Z][A-Za-z0-9+]*|[a-z]+-[a-z]{3,})\b", jd):
            tok = m.group(0)
            if tok.lower() not in _STOP_TERMS and not _term_present(tok, resume):
                candidates[tok.lower()] = tok

    # Always guard 'Git CI/CD' if 'CI/CD' is forbidden
    if "ci/cd" in candidates and not _term_present("Git CI/CD", resume):
        candidates["git ci/cd"] = "Git CI/CD"

    return sorted(candidates.values(), key=len, reverse=True)


def find_unverified_terms(
    generated_text,
    resume_text,
    missing_skills=None,
    job_description=None,
    ignore_bracketed=False,
):
    """
    Return every unverified term (absent from resume_text) that appears in generated_text.
    When ignore_bracketed=True (for Resume Rewrite), explicit bracketed placeholders like
    [ADD IF APPLICABLE: Ceedling] are excluded from violations.
    """
    text = str(generated_text or "")
    if not text.strip():
        return []

    check_text = re.sub(r"\[[^\]]+\]", " ", text) if ignore_bracketed else text
    forbidden = extract_forbidden_terms(
        resume_text=resume_text,
        missing_skills=missing_skills,
        job_description=job_description,
    )

    found = []
    found_lower = set()
    for term in forbidden:
        # Skip sub-terms already covered by a longer matched term (e.g. 'Zephyr' if 'Zephyr RTOS' matched)
        if any(term.lower() in existing for existing in found_lower):
            continue
        if _term_present(term, check_text):
            found.append(term)
            found_lower.add(term.lower())

    return found


def format_forbidden_block(resume_text, missing_skills=None, job_description=None):
    """
    Format a concise prompt block listing exact terms that MUST NOT be claimed or inserted.
    """
    forbidden = extract_forbidden_terms(
        resume_text=resume_text,
        missing_skills=missing_skills,
        job_description=job_description,
    )
    if not forbidden:
        return ""
    # Compact display list (skip redundant sub-variants for cleaner prompt)
    display = []
    for t in forbidden:
        if not any(t.lower() in d.lower() for d in display):
            display.append(t)
    joined = ", ".join(display[:20])
    return (
        f"\nEXPLICIT DO-NOT-CLAIM BLOCKLIST (Absent from Resume — NEVER claim, imply, or reference "
        f"as candidate experience): {joined}\n"
    )


def verify_and_repair_output(
    generated_text,
    resume_text,
    repair_fn,
    missing_skills=None,
    job_description=None,
    ignore_bracketed=False,
    max_repairs=2,
):
    """
    Deterministically check generated_text against resume_text. If any unverified terms are
    detected, run up to `max_repairs` targeted self-correction passes via `repair_fn(text, flagged)`.
    Returns (final_text, remaining_flagged_terms).
    """
    current = str(generated_text or "")
    if not current.strip() or current.startswith("⚠️"):
        return current, []

    flagged = find_unverified_terms(
        current,
        resume_text,
        missing_skills=missing_skills,
        job_description=job_description,
        ignore_bracketed=ignore_bracketed,
    )
    if not flagged:
        return current, []

    for _ in range(max_repairs):
        repaired = repair_fn(current, flagged)
        if not repaired or repaired.startswith("⚠️"):
            break
        current = repaired
        flagged = find_unverified_terms(
            current,
            resume_text,
            missing_skills=missing_skills,
            job_description=job_description,
            ignore_bracketed=ignore_bracketed,
        )
        if not flagged:
            return current, []

    return current, flagged
