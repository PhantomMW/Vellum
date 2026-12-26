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

# Quantified metrics (percentages, currency, scaled counts, latency, frequency) — excludes years
_QUANTIFIED_METRIC_RE = re.compile(
    r"(?:(?P<curr>[$€£])\s*(?P<curr_num>\d[\d,]*(?:\.\d+)?)\s*(?P<curr_scale>[kmb])?\b"
    r"|\b(?!19\d\d\b|20\d\d\b)(?P<val>\d[\d,]*(?:\.\d+)?)\s*"
    r"(?P<unit>%|percent\b|pct\b|\+|x\b|ms\b|milliseconds?\b|μs\b|us\b|microseconds?\b|khz\b|mhz\b|ghz\b|k\b|m\b))",
    flags=re.IGNORECASE,
)


def _normalize_num(raw_num):
    cleaned = str(raw_num or "").replace(",", "").strip()
    try:
        fval = float(cleaned)
        if fval.is_integer():
            return str(int(fval))
        return f"{fval:g}"
    except ValueError:
        return cleaned


def _metric_signature(match):
    """
    Map a regex metric match to a canonical (normalized_value, unit_family) tuple
    so '42%' matches '42 percent' and '200us' matches '200 microseconds', while
    '10 engineers' can NEVER validate '$10M' or '10%'.
    """
    if match.group("curr"):
        num = _normalize_num(match.group("curr_num"))
        scale = (match.group("curr_scale") or "").lower()
        family = f"currency_{scale}" if scale else "currency"
        return (num, family)

    num = _normalize_num(match.group("val"))
    unit = (match.group("unit") or "").lower()
    if unit in ("%", "percent", "pct"):
        family = "percent"
    elif unit in ("us", "μs", "microsecond", "microseconds"):
        family = "time_us"
    elif unit in ("ms", "millisecond", "milliseconds"):
        family = "time_ms"
    elif unit == "+":
        family = "count_plus"
    elif unit == "x":
        family = "multiplier"
    elif unit in ("k", "m"):
        family = f"scale_{unit}"
    else:
        family = unit
    return (num, family)


_METRIC_CONTEXT_STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "into", "over", "under",
    "than", "more", "less", "about", "around", "across", "within", "through",
    "achieved", "achieving", "delivered", "delivering", "improved", "improving",
    "increased", "increasing", "reduced", "reducing", "decreased", "decreasing",
    "lower", "higher", "faster", "slower", "percent", "pct", "sub", "per",
    "year", "years", "month", "months", "annually", "monthly", "daily",
    "our", "your", "their", "while", "using", "via", "was", "were", "has", "have",
    "had", "been", "all", "new", "top", "key", "best", "full", "high", "low",
}


def _stem_token(tok):
    w = tok.lower()
    for suf in ("ings", "ing", "ies", "ied", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def _extract_context_words(text, start, end, window=75):
    lo = max(0, start - window)
    hi = min(len(text), end + window)
    snippet = text[lo:start] + " " + text[end:hi]
    words = set()
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9+_-]{2,}", snippet):
        w = m.group(0).lower()
        if w not in _METRIC_CONTEXT_STOPWORDS:
            words.add(_stem_token(w))
    return words


def _extract_metric_entries(text):
    """
    Return a dict mapping each canonical (normalized_value, unit_family) signature
    to a list of local context keyword sets from the source resume.
    """
    entries = {}
    s = str(text or "")
    for m in _QUANTIFIED_METRIC_RE.finditer(s):
        sig = _metric_signature(m)
        ctx = _extract_context_words(s, m.start(), m.end())
        entries.setdefault(sig, []).append(ctx)

        # Normalize "$42,000" <-> "$42K" equivalence safely with identical context
        num_str, fam = sig
        try:
            fval = float(num_str)
            if fam == "currency" and fval >= 1000 and fval % 1000 == 0:
                entries.setdefault((_normalize_num(fval / 1000), "currency_k"), []).append(ctx)
            elif fam == "currency_k":
                entries.setdefault((_normalize_num(fval * 1000), "currency"), []).append(ctx)
        except ValueError:
            pass
    return entries


def find_unverified_metrics(generated_text, resume_text, ignore_bracketed=False):
    """
    Detect concrete quantified metrics (%, $, K/M, ms/us, etc.) in generated_text whose
    (normalized_value, unit_family) pair does not match a resume metric WITH overlapping
    local domain context (preventing e.g. '42% lower defect rate' from validating '42% revenue growth').
    """
    text = str(generated_text or "")
    if not text.strip():
        return []

    check_text = re.sub(r"\[[^\]]+\]", " ", text) if ignore_bracketed else text
    resume_entries = _extract_metric_entries(resume_text)
    flagged = []
    seen = set()

    for m in _QUANTIFIED_METRIC_RE.finditer(check_text):
        token = m.group(0).strip()
        sig = _metric_signature(m)
        candidate_contexts = resume_entries.get(sig)

        matched = False
        if candidate_contexts:
            gen_ctx = _extract_context_words(check_text, m.start(), m.end())
            if gen_ctx:
                for res_ctx in candidate_contexts:
                    if res_ctx and (gen_ctx & res_ctx):
                        matched = True
                        break

        if matched:
            continue
        key = token.lower()
        if key not in seen:
            seen.add(key)
            flagged.append(token)

    return flagged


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

    protected = re.sub(r"\bCI/CD\b", "__CICD__", text, flags=re.IGNORECASE)
    parts = re.split(r"[/,()|;]+", protected)

    for part in parts:
        clean = part.replace("__CICD__", "CI/CD").strip()
        if len(clean) < 2:
            continue
        variants.append(clean)

        if re.search(r"\bCI/CD\b", clean, flags=re.IGNORECASE):
            variants.append("CI/CD")
            variants.append("Git CI/CD")
        if re.search(r"\bRTOS\b", clean, flags=re.IGNORECASE):
            head = re.sub(r"\bRTOS\b", "", clean, flags=re.IGNORECASE).strip()
            if len(head) >= 3 and head.lower() not in _STOP_TERMS:
                variants.append(head)
        if re.search(r"\bMISRA\b", clean, flags=re.IGNORECASE):
            variants.append("MISRA")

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

    for skill in (missing_skills or []):
        for variant in _expand_skill_variants(skill):
            if not _term_present(variant, resume):
                candidates[variant.lower()] = variant

    if jd:
        for tech in KNOWN_TECH_PATTERNS:
            if _term_present(tech, jd) and not _term_present(tech, resume):
                candidates[tech.lower()] = tech
                if tech.upper() == "CI/CD":
                    if not _term_present("Git CI/CD", resume):
                        candidates["git ci/cd"] = "Git CI/CD"

        for m in re.finditer(r"\b(?:[A-Z][a-z]+[A-Z][A-Za-z0-9+]*|[a-z]+-[a-z]{3,})\b", jd):
            tok = m.group(0)
            if tok.lower() not in _STOP_TERMS and not _term_present(tok, resume):
                candidates[tok.lower()] = tok

    if "ci/cd" in candidates and not _term_present("Git CI/CD", resume):
        candidates["git ci/cd"] = "Git CI/CD"

    return sorted(candidates.values(), key=len, reverse=True)


def find_unverified_terms(
    generated_text,
    resume_text,
    missing_skills=None,
    job_description=None,
    ignore_bracketed=False,
    check_metrics=True,
):
    """
    Return every unverified technical term AND (when check_metrics=True) every unverified
    quantified metric absent from resume_text that appears in generated_text.
    When ignore_bracketed=True (for Resume Rewrite), explicit bracketed placeholders like
    [ADD IF APPLICABLE: Ceedling] or [X%] are excluded from violations.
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
        if any(term.lower() in existing for existing in found_lower):
            continue
        if _term_present(term, check_text):
            found.append(term)
            found_lower.add(term.lower())

    if check_metrics:
        for metric in find_unverified_metrics(text, resume_text, ignore_bracketed=ignore_bracketed):
            if metric.lower() not in found_lower:
                found.append(metric)
                found_lower.add(metric.lower())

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
    check_metrics=True,
    max_repairs=2,
):
    """
    Deterministically check generated_text against resume_text for unverified JD/missing
    technical terms and fabricated metrics. If any are detected, run up to `max_repairs`
    targeted self-correction passes via `repair_fn(text, flagged)`.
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
        check_metrics=check_metrics,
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
            check_metrics=check_metrics,
        )
        if not flagged:
            return current, []

    return current, flagged
