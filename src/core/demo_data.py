"""
Realistic sample resume & pre-computed audit data for 1-click Interactive Demo mode,
plus quick target role presets for fast onboarding.
"""

ROLE_PRESETS = {
    "Embedded Systems Engineer": (
        "Seeking an Embedded Systems Engineer with strong C/C++, RTOS (FreeRTOS/Zephyr), "
        "STM32/ARM Cortex-M, CAN/SPI/I2C/UART protocols, hardware bring-up, Git CI/CD, "
        "and real-time debugging using oscilloscopes and logic analyzers."
    ),
    "Full-Stack Software Engineer": (
        "Looking for a Full-Stack Engineer proficient in TypeScript, React/Next.js, Python or Node.js, "
        "PostgreSQL, REST/GraphQL APIs, Docker, automated testing, and cloud deployment (AWS/GCP/Vercel)."
    ),
    "AI / Machine Learning Engineer": (
        "Seeking an AI/ML Engineer experienced in Python, PyTorch, LLM orchestration, RAG pipelines, "
        "vector databases, evaluation frameworks, FastAPI, Docker, and production ML deployment."
    ),
    "Product Manager": (
        "Hiring a Product Manager skilled in product strategy, user discovery, roadmap prioritization, "
        "SQL/analytics instrumentation, A/B experimentation, cross-functional execution, and B2B SaaS growth."
    ),
    "Data Analyst": (
        "Looking for a Data Analyst with expertise in SQL, Python (Pandas/Plotly), Power BI or Tableau, "
        "statistical modeling, KPI dashboarding, stakeholder reporting, and ETL data validation."
    ),
}

DEMO_RESUME_TEXT = """ALEXANDER CHEN
Senior Embedded & Robotics Engineer | San Francisco, CA
alex.chen@example.com | linkedin.com/in/alexchen-eng | github.com/alexchen

SUMMARY
Embedded Systems Engineer with 5+ years designing low-latency firmware, real-time motor control systems, and ROS2 perception stacks for autonomous industrial platforms.

EXPERIENCE
Senior Firmware Engineer — Apex Robotics Inc. (2023 – Present)
- Architected FreeRTOS firmware on STM32H7 MCUs controlling 6-DOF brushless actuators, reducing control loop jitter by 42% (sub-200us latency).
- Built CAN-FD telemetry pipeline streaming 1.2 kHz diagnostics to an onboard Linux host with zero packet loss under load.
- Led bring-up of 3 custom PCB revisions using oscilloscope, JTAG/SWD, and logic analyzers.

Embedded Software Engineer — Nova Controls (2021 – 2023)
- Developed C++17 drivers for IMU, LiDAR, and rotary encoders over SPI/I2C/UART.
- Implemented automated HIL regression testing in Python, cutting firmware release bugs by 35%.
- Reduced flash memory footprint by 28% via linker optimization and DMA-backed ring buffers.

EDUCATION
B.Sc. in Mechatronics & Robotics Engineering — University of Waterloo (2021)

SKILLS
C, C++17, Python, FreeRTOS, STM32, ARM Cortex-M, CAN-FD, SPI, I2C, UART, DMA, ROS2, Linux, Git, Oscilloscope, Logic Analyzer, PCB Bring-up

PROJECTS
Autonomous Warehouse Rover: Designed closed-loop PID navigation and STM32/ROS2 bridge achieving 1.5 cm positioning accuracy.
"""

DEMO_JOB_TITLE = "Senior Embedded Systems Engineer"
DEMO_JOB_DESCRIPTION = ROLE_PRESETS["Embedded Systems Engineer"]

DEMO_RESULT = {
    "ats_score": 87,
    "resume_score": 84,
    "job_match": 89,
    "grammar_score": 93,
    "formatting_score": 86,
    "keyword_score": 82,
    "career_level": "Senior",
    "industry_fit": "Robotics & Autonomous Hardware",
    "summary": (
        "Strong embedded firmware profile demonstrating deep hands-on ownership across STM32/ARM Cortex-M, "
        "FreeRTOS, deterministic control loops, and hardware bring-up. Quantified impact metrics (42% jitter reduction, "
        "35% fewer release bugs) position the candidate well above average for Senior Embedded roles, with minor headroom "
        "in CI/CD automation and safety-critical standards."
    ),
    "hard_skills": [
        "C / C++17", "FreeRTOS", "STM32 / ARM Cortex-M", "CAN-FD",
        "SPI / I2C / UART", "DMA", "ROS2", "Python", "Embedded Linux",
        "Hardware Bring-up", "JTAG / SWD"
    ],
    "soft_skills": [
        "Technical Leadership", "Cross-Functional Hardware Collaboration",
        "Systems Debugging", "Quality Ownership", "Mentorship"
    ],
    "matched_skills": [
        "C / C++17", "FreeRTOS", "STM32 / ARM Cortex-M", "CAN-FD",
        "SPI / I2C / UART", "Hardware Bring-up", "Python", "Git"
    ],
    "missing_skills": [
        "Zephyr RTOS", "GitHub Actions / Firmware CI/CD", "MISRA C++", "Unit Testing (GoogleTest / Ceedling)"
    ],
    "strengths": [
        "Strong quantified engineering outcomes (42% jitter reduction, 35% bug reduction, 28% flash optimization).",
        "End-to-end hardware-software credibility spanning PCB bring-up, lab instrumentation, and real-time firmware.",
        "Clean ATS-parsable hierarchy with zero formatting clutter and clear technical progression."
    ],
    "weaknesses": [
        "Missing explicit mention of unit testing frameworks (Ceedling/GoogleTest) and automated firmware CI/CD pipelines.",
        "Certifications section is absent — adding safety or ARM architecture credentials would strengthen senior positioning.",
        "Project section could highlight team size, production volume, or commercial deployment scale."
    ],
    "improvements": [
        "Add a dedicated CI/CD & Testing bullet detailing automated build checks, static analysis (cppcheck/clang-tidy), or unit test coverage.",
        "Reference MISRA C/C++ or defensive coding standards if applied in production firmware.",
        "Expand the Autonomous Rover project with measurable throughput, battery runtime, or sensor fusion latency figures.",
        "Include Zephyr RTOS or RTOS portability concepts in your skills/summary if targeting modern multi-target teams.",
        "Surface leadership scope (number of engineers mentored, architecture reviews led) in your current Senior role."
    ],
    "experience_review": (
        "Your experience progression from Embedded Software Engineer to Senior Firmware Engineer tells a compelling story. "
        "Bullets consistently pair technical depth with concrete outcomes (latency, packet loss, flash footprint). "
        "To reach Staff/Lead readiness, highlight architectural trade-offs, design reviews, and cross-team ownership."
    ),
    "education_review": (
        "Your Mechatronics & Robotics degree directly aligns with embedded hardware-software roles. "
        "Format is concise and appropriately weighted given 5+ years of production engineering experience."
    ),
    "projects_review": (
        "The Autonomous Warehouse Rover showcases practical closed-loop control and ROS2 bridging. "
        "Adding a link to firmware architecture notes, benchmarks, or test harnesses would increase recruiter confidence."
    ),
    "certifications_review": (
        "No formal certifications are listed. While experience carries primary weight, credentials such as "
        "ARM Accredited Engineer or ISO 26262 / Functional Safety training can differentiate you for regulated industries."
    ),
    "overall_recommendation": (
        "Highly competitive candidate ready for immediate technical interviews. Incorporating CI/CD testing keywords "
        "and static-analysis standards will push ATS pass probability above 95%."
    ),
    "hiring_decision": "Highly Recommended",
    "hiring_reason": (
        "Exceeds core technical and real-time firmware benchmarks with strong measurable outcomes across STM32, "
        "FreeRTOS, and industrial bus protocols. Only minor keyword gaps remain around automated firmware CI/CD."
    ),
    "interview_questions": [
        "Walk through how you reduced 6-DOF actuator control loop jitter by 42% on STM32H7 — how did you profile ISR latency and FreeRTOS task priority?",
        "How do you design a zero-packet-loss CAN-FD telemetry pipeline under bursty bus load? Discuss DMA buffers, backpressure, and error frames.",
        "Describe a tricky hardware bring-up bug you diagnosed with an oscilloscope or logic analyzer where firmware and PCB behavior diverged.",
        "How would you structure unit testing and Hardware-in-the-Loop (HIL) CI/CD for safety-sensitive embedded C++ firmware?",
        "Explain your strategy for cutting flash memory footprint by 28% without sacrificing maintainability or real-time guarantees.",
        "When choosing between FreeRTOS and Zephyr RTOS for a new product line, what technical and ecosystem trade-offs do you evaluate?",
        "How do you prevent priority inversion, stack overflow, and memory fragmentation in long-running embedded systems?"
    ],
}
