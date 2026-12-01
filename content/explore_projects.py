"""Explore: the three projects shown on the Explore page. Data only: no Streamlit import, no network access.

Rules for editing this file:

* Exactly three projects, in this order. Names, descriptions and URLs are the approved wording; do not shorten them.
* Every URL must be https. The page opens each one in a new browser tab.
* Images are the supplied project photographs in assets/projects/, referenced by file name only (no remote images).
* Sahay AI is listed as a portfolio entry. It is a separate application, not a part of CyberShield AI.
"""

from __future__ import annotations

from dataclasses import dataclass

TITLE = "Explore"
SUBTITLE = "Discover other projects built with AI, data analytics, and student wellbeing."
NOTE = ("These are separate projects, not features of CyberShield AI. "
        "Each one opens in a new tab, so CyberShield AI stays open here.")
BUTTON_LABEL = "Explore Project →"
IMAGE_DIR = "assets/projects"


@dataclass(frozen=True)
class Project:
    key: str
    name: str
    description: str
    url: str
    image: str          # file name inside IMAGE_DIR
    image_alt: str


PROJECTS: tuple[Project, ...] = (
    Project(
        key="learnmate_ai",
        name="LearnMate AI – Personalized Career Learning Pathway Agent",
        description=(
            "LearnMate AI is an agentic career-learning platform that creates personalized roadmaps, "
            "identifies skill gaps, and recommends relevant courses and certifications. Powered by IBM "
            "watsonx.ai and Granite models, it combines intelligent guidance with downloadable PDF and Word "
            "reports, secure Supabase accounts, and an administrative dashboard in a polished, responsive "
            "Streamlit experience."
        ),
        url="https://learnmate-ai-personalized-career-learning-pathway-agent.streamlit.app/",
        image="learnmate_ai.jpg",
        image_alt="Screenshot of the LearnMate AI home page",
    ),
    Project(
        key="learnmate_analytics_ai",
        name="LearnMate Analytics AI",
        description=(
            "LearnMate Analytics AI transforms placement and other structured datasets into actionable "
            "insights through exploratory analysis, predictive modelling, clustering, and interactive "
            "scenario simulations. Its AI Insight Copilot answers natural-language questions using evidence "
            "from the active dataset, while adaptive profiling supports multiple domains and preserves a "
            "specialized campus-placement workflow for informed decision-making."
        ),
        url="https://learnmate-analytics-ai-student-employability.streamlit.app/",
        image="learnmate_analytics_ai.jpg",
        image_alt="Screenshot of the LearnMate Analytics AI navigation menu",
    ),
    Project(
        key="sahay_ai",
        name="Sahay AI – Your AI Companion for Student Wellbeing",
        description=(
            "Sahay AI is an AI-powered student wellbeing companion offering a calm space to reflect, check "
            "in, and find support. It combines conversational AI, mood check-ins, wellness dashboards, guided "
            "relaxation, practical resources, and human-support pathways, with privacy-conscious Demo Mode and "
            "safety screening. It does not provide clinical or medical diagnosis or treatment."
        ),
        url="https://sahay-ai-ai-companion-for-student-wellbeing.streamlit.app/",
        image="sahay_ai.jpg",
        image_alt="Screenshot of the Sahay AI landing page",
    ),
)
