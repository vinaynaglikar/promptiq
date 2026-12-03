"""
Domain-aware prompt analysis, missing information detection, clarification logic,
and contextual placeholder guidance for PromptIQ.

Pure Python standard library only. Never fabricates user business details,
technologies, or requirements.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple


# --- Signal Detectors ---

TECH_PATTERNS: List[Tuple[str, str]] = [
    (r"\breact(?:\.js|js)?\b", "React"),
    (r"\bnext(?:\.js|js)?\b", "Next.js"),
    (r"\bvue(?:\.js|js)?\b", "Vue.js"),
    (r"\bangular\b", "Angular"),
    (r"\bnode(?:\.js|js)?\b", "Node.js"),
    (r"\bexpress(?:\.js|js)?\b", "Express"),
    (r"\bjava\b", "Java"),
    (r"\bspring\s*boot\b", "Spring Boot"),
    (r"\bpython\b", "Python"),
    (r"\bfastapi\b", "FastAPI"),
    (r"\bdjango\b", "Django"),
    (r"\bflask\b", "Flask"),
    (r"\btypescript\b", "TypeScript"),
    (r"\bjavascript\b", "JavaScript"),
    (r"\bpostgres(?:ql)?\b", "PostgreSQL"),
    (r"\bmysql\b", "MySQL"),
    (r"\bmongodb\b", "MongoDB"),
    (r"\bsqlite\b", "SQLite"),
    (r"\bredis\b", "Redis"),
    (r"\bdocker\b", "Docker"),
    (r"\btailwind(?:\s*css)?\b", "Tailwind CSS"),
    (r"\bhtml\b", "HTML"),
    (r"\bcss\b", "CSS"),
    (r"\bgraphql\b", "GraphQL"),
    (r"\brest\s*api\b", "REST API"),
    (r"\bopenai\b|\bgpt\b|\bclaude\b|\bgemini\b|\bollama\b", "LLM API"),
]


def extract_stated_technologies(prompt: str) -> List[str]:
    lower = prompt.lower()
    found: List[str] = []
    for pattern, label in TECH_PATTERNS:
        if re.search(pattern, lower) and label not in found:
            found.append(label)
    return found


def detect_domain(prompt: str, category: str = "general") -> str:
    """Detects the specific task domain from the prompt and selected category."""
    lower = prompt.lower()

    if re.search(r"\b(e-?commerce|online\s+store|online\s+shop|shopping\s+cart|checkout|marketplace)\b", lower):
        return "ecommerce_website"
    if re.search(r"\b(portfolio|personal\s+website|personal\s+site|resume\s+site|cv\s+website)\b", lower):
        return "portfolio_website"
    if re.search(
        r"\b(management\s+system|hospital|clinic|erp|crm|inventory\s+system|school\s+system|hr\s+system|booking\s+system)\b",
        lower,
    ):
        return "enterprise_system"
    if re.search(r"\b(chat\s*bot|ai\s+assistant|conversational\s+ai|rag\s+bot|support\s+bot|virtual\s+assistant)\b", lower):
        return "ai_chatbot"
    if re.search(r"\b(web\s*site|landing\s+page|web\s+app|webapp|homepage|company\s+site|business\s+site)\b", lower):
        return "business_website"

    return category or "general"


def _has_any(text_lower: str, patterns: List[str]) -> bool:
    return any(re.search(p, text_lower) for p in patterns)


def build_clarity_assessment(
    prompt: str,
    clarity_score: int,
    conflicts: List[Dict[str, Any]],
    vague_words: List[str],
    dangling: bool,
    domain: str,
) -> str:
    """Produces a concise, factual assessment of prompt clarity."""
    parts: List[str] = []
    if clarity_score >= 80:
        parts.append("The core directive is grammatically clear and unambiguous.")
    elif clarity_score >= 55:
        parts.append("The primary intent is understandable, but lacks precision or supporting detail.")
    else:
        parts.append("The instruction is too brief or ambiguous to guide reliable execution.")

    if dangling:
        parts.append("Contains a dangling reference ('it'/'this') without attached material.")
    if vague_words:
        unique_vague = list(dict.fromkeys(vague_words))[:3]
        parts.append(f"Uses subjective/vague wording ({', '.join(unique_vague)}) that should be replaced with measurable criteria.")
    if domain == "ai_chatbot" and re.search(r"\b(fast|smart|intelligent|accurate)\b", prompt.lower()):
        parts.append("Terms like 'fast' and 'smart' are subjective until tied to latency targets, knowledge grounding, or evaluation criteria.")
    if conflicts:
        parts.append(f"Detected {len(conflicts)} conflicting instruction(s) that must be resolved.")
    return " ".join(parts)


def analyze_domain_context(
    prompt: str,
    category: str,
    scores: Dict[str, Dict[str, Any]],
    conflicts: List[Dict[str, Any]],
    vague_words: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Performs intelligent domain-aware analysis:
    - Detects task domain and already-stated technologies/preferences
    - Identifies genuinely missing details relevant ONLY to this task
    - Determines whether critical clarification is needed vs. explicit assumptions
    - Produces targeted clarification questions and explained placeholders
    """
    trimmed = prompt.strip()
    lower = trimmed.lower()
    domain = detect_domain(trimmed, category)
    stated_tech = extract_stated_technologies(trimmed)

    clarity_score = scores["clarity"]["score"]
    clarity_missed = {s["id"] for s in scores["clarity"]["missed"]}
    dangling = "dangling_reference" in clarity_missed
    vague_list = vague_words or []

    missing_items: List[Dict[str, str]] = []
    questions: List[str] = []
    assumptions: List[str] = []
    critical_missing: List[str] = []

    has_audience = _has_any(lower, [
        r"\b(for|aimed at|targeting)\s+(?:beginners|students|developers|customers|clients|patients|shoppers|b2b|b2c|small business|enterprises|recruiters|kids|adults)\b",
        r"\baudience\b",
    ])
    has_ui_pref = _has_any(lower, [
        r"\b(dark\s*mode|light\s*mode|minimalist|modern|clean|responsive|mobile-first|brutalist|corporate|playful|tailwind|bootstrap|material)\b",
        r"\b(design\s+reference|inspired\s+by|color\s+palette|typography)\b",
    ])
    has_security = _has_any(lower, [
        r"\b(auth|authentication|oauth|jwt|rbac|role-based|https|ssl|encryption|hipaa|gdpr|pci|security|csrf|xss|sanitiz|rate\s*limit)\b"
    ])
    has_perf = _has_any(lower, [
        r"\b(latency|response\s*time|ms|seconds|caching|cdn|seo|lighthouse|core\s*web\s*vitals|pagination|index|scalable|throughput)\b"
    ])
    has_deploy = _has_any(lower, [
        r"\b(deploy|deployment|vercel|netlify|render|aws|gcp|azure|docker|kubernetes|heroku|github\s*pages|vps|ci/cd)\b"
    ])

    # --- Domain-Specific Intelligence ---

    if domain == "business_website":
        has_industry = _has_any(lower, [
            r"\b(restaurant|bakery|cafe|salon|clinic|agency|consulting|law\s+firm|real\s+estate|saas|fitness|gym|construction|plumbing|dental|education|logistics|retail)\b",
            r"\b(?:sell|selling|offer|offering|provide|providing)\s+[a-z]{3,}",
        ])
        has_purpose = _has_any(lower, [
            r"\b(lead\s+generation|book\s+appointments?|bookings?|sell\s+products|showcase|portfolio|informational|sign-?ups?|quote\s+requests?)\b"
        ])
        has_pages = _has_any(lower, [
            r"\b(home\s*page|about\s+us|services|pricing|contact\s+(?:page|form)|testimonials|faq|blog)\b"
        ])
        has_features = _has_any(lower, [
            r"\b(contact\s+form|booking|calendar|cms|newsletter|chat|payments?|analytics|map|search)\b"
        ])

        if not has_industry:
            missing_items.append({
                "key": "business_type",
                "label": "Business type and industry",
                "importance": "critical",
                "reason": "Copy, layout, trust signals, and page structure depend heavily on what the business sells or offers.",
            })
            critical_missing.append("Business type and industry")
            questions.append("What type of business or industry is this website for, and what products or services do you offer?")

        if not has_purpose:
            missing_items.append({
                "key": "website_purpose",
                "label": "Primary website purpose and conversion goal",
                "importance": "critical",
                "reason": "Clarifies whether the site should drive leads, bookings, direct purchases, or brand credibility.",
            })
            critical_missing.append("Primary website purpose")
            questions.append("What is the main goal visitors should complete (e.g., request a quote, book an appointment, buy online, or learn about services)?")

        if not has_audience:
            missing_items.append({
                "key": "target_audience",
                "label": "Target audience / customers",
                "importance": "critical",
                "reason": "Determines messaging tone, reading level, and key value propositions.",
            })
            critical_missing.append("Target audience")
            questions.append("Who are your target customers (e.g., local consumers, B2B buyers, enterprise clients)?")

        if not has_pages or not has_features:
            missing_items.append({
                "key": "pages_and_features",
                "label": "Required pages, sections, and functionality",
                "importance": "critical",
                "reason": "Defines navigation and interactive components (e.g., contact form, booking widget, pricing table).",
            })
            critical_missing.append("Required pages and functionality")
            questions.append("Which pages and interactive features do you need (e.g., Home, Services, Pricing, Contact form, online booking)?")

        if not stated_tech:
            missing_items.append({
                "key": "tech_stack",
                "label": "Preferred technology stack or platform",
                "importance": "recommended",
                "reason": "Determines whether to output static HTML/CSS, React/Next.js, or a CMS-friendly build.",
            })
        if not has_ui_pref:
            missing_items.append({
                "key": "ui_ux_preferences",
                "label": "UI/UX preferences and design references",
                "importance": "recommended",
                "reason": "Guides visual hierarchy, color palette, typography, and brand personality.",
            })
        if not has_security or not has_perf or not has_deploy:
            missing_items.append({
                "key": "non_functional",
                "label": "Security, performance, and deployment expectations",
                "importance": "recommended",
                "reason": "Ensures HTTPS, form spam/input validation, fast mobile load times, and a clear hosting target.",
            })

    elif domain == "ecommerce_website":
        has_catalog = _has_any(lower, [r"\b(products?|catalog|sku|inventory|digital\s+downloads?|clothing|electronics|subscriptions?)\b"])
        has_payments = _has_any(lower, [r"\b(stripe|paypal|razorpay|checkout|cart|payment|orders?)\b"])

        if not has_catalog:
            missing_items.append({
                "key": "product_catalog",
                "label": "Product types, catalog scope, and variants",
                "importance": "recommended",
                "reason": "Determines database schema for SKUs, variants (size/color), and digital vs. physical shipping.",
            })
        if not has_audience:
            missing_items.append({
                "key": "target_audience",
                "label": "Target shoppers and market (B2C/B2B, currency/region)",
                "importance": "recommended",
                "reason": "Affects pricing display, tax/shipping rules, and UX flow.",
            })
        if not has_payments:
            missing_items.append({
                "key": "ecommerce_features",
                "label": "Checkout, payment gateway, and order management",
                "importance": "critical",
                "reason": "Payment provider and account/guest checkout rules drive backend API and security design.",
            })
        if not has_security:
            missing_items.append({
                "key": "security_requirements",
                "label": "Authentication, payment security (PCI/HTTPS), and input validation",
                "importance": "recommended",
                "reason": "Protects user accounts, prices, and checkout endpoints against tampering.",
            })
        if not has_perf or not has_deploy:
            missing_items.append({
                "key": "perf_and_deploy",
                "label": "Database choice, performance targets, and deployment environment",
                "importance": "recommended",
                "reason": "Clarifies persistence layer and hosting for the React frontend and Node.js backend.",
            })

        assumptions.extend([
            "Core e-commerce flows included by default: product catalog, search/filter, shopping cart, checkout, and order confirmation.",
            f"Using the stated stack ({', '.join(stated_tech) or 'React and Node.js'}) with responsive mobile-first UI and REST/JSON APIs.",
            "Excluding real payment credentials; checkout integration uses sandbox/test-ready abstractions.",
        ])

    elif domain == "portfolio_website":
        has_profession = _has_any(lower, [r"\b(developer|engineer|designer|photographer|writer|freelancer|student|artist|architect)\b"])
        has_sections = _has_any(lower, [r"\b(projects?|about|contact|resume|cv|testimonials|blog|skills)\b"])

        if not has_profession:
            missing_items.append({
                "key": "profession_and_goal",
                "label": "Profession/discipline and primary goal (job search vs. freelance clients)",
                "importance": "recommended",
                "reason": "Shapes hero messaging, project case-study framing, and calls to action.",
            })
        if not has_sections:
            missing_items.append({
                "key": "required_sections",
                "label": "Required pages/sections (Projects, Bio, Skills, Resume, Contact)",
                "importance": "recommended",
                "reason": "Ensures the layout highlights the right proof points.",
            })
        if not stated_tech:
            missing_items.append({
                "key": "tech_stack",
                "label": "Preferred frontend stack (e.g., HTML/CSS/JS, React, Next.js)",
                "importance": "recommended",
                "reason": "Determines build tooling and static deployment workflow.",
            })
        if not has_deploy:
            missing_items.append({
                "key": "deployment",
                "label": "Hosting and performance targets",
                "importance": "recommended",
                "reason": "Guides static optimization, image compression, and hosting setup.",
            })

        assumptions.extend([
            "Applying a dark-mode visual theme with accessible contrast, clean typography, and responsive layout.",
            "Including standard portfolio sections (Hero/Bio, Featured Projects, Skills/Experience, and Contact) unless customized.",
        ])

    elif domain == "ai_chatbot":
        has_use_case = _has_any(lower, [r"\b(customer\s+support|faq|coding|tutor|sales|internal|docs|documentation|healthcare|legal|ecommerce)\b"])
        has_knowledge = _has_any(lower, [r"\b(rag|vector|knowledge\s+base|pdf|database|documents?|api|tools?|function\s+calling)\b"])
        has_channel = _has_any(lower, [r"\b(web|widget|slack|discord|whatsapp|api|mobile|cli)\b"])

        if not has_use_case:
            missing_items.append({
                "key": "chatbot_domain",
                "label": "Specific chatbot use case and domain",
                "importance": "critical",
                "reason": "'Smart' depends entirely on the domain (e.g., customer support vs. code assistant vs. internal doc Q&A).",
            })
            critical_missing.append("Chatbot use case and domain")
            questions.append("What specific task or domain should the chatbot handle (e.g., customer support, internal doc Q&A, onboarding assistant)?")

        if not has_audience:
            missing_items.append({
                "key": "target_audience",
                "label": "Target users",
                "importance": "critical",
                "reason": "Determines tone, fallback escalation, and privacy constraints.",
            })
            critical_missing.append("Target users")
            questions.append("Who will interact with the chatbot (e.g., public website visitors, paying customers, internal employees)?")

        if not has_knowledge:
            missing_items.append({
                "key": "knowledge_source",
                "label": "Knowledge sources, memory, and tool integrations",
                "importance": "critical",
                "reason": "Clarifies whether the bot needs RAG over custom docs, database/API tools, or general LLM conversation.",
            })
            critical_missing.append("Knowledge sources and integrations")
            questions.append("Should it answer from your own documents/APIs (RAG/tools) or rely solely on a general LLM?")

        if not has_perf:
            missing_items.append({
                "key": "performance_metrics",
                "label": "Concrete latency, streaming, and accuracy criteria (replacing 'fast and smart')",
                "importance": "recommended",
                "reason": "Defines measurable targets like time-to-first-token, token streaming, and citation/anti-hallucination rules.",
            })
            questions.append("What response speed and accuracy behavior do you require (e.g., streaming under 2s, strict grounding with 'I don't know' fallback)?")

        if not stated_tech or not has_channel:
            missing_items.append({
                "key": "tech_and_channel",
                "label": "LLM provider/model, backend stack, and deployment channel",
                "importance": "recommended",
                "reason": "Determines SDKs, streaming transport (SSE/WebSocket), and UI integration.",
            })

    elif domain == "enterprise_system":
        has_roles = _has_any(lower, [r"\b(roles?|admin|doctor|nurse|patient|receptionist|staff|manager|user\s+types?|rbac)\b"])
        has_modules = _has_any(lower, [r"\b(appointments?|billing|patients?|records?|inventory|prescriptions?|reports?|invoic)\b"])
        has_db = _has_any(lower, [r"\b(postgres|mysql|sqlite|oracle|mongodb|database|jpa|hibernate)\b"])

        if not has_roles:
            missing_items.append({
                "key": "user_roles",
                "label": "User roles and role-based permissions",
                "importance": "recommended",
                "reason": "Enterprise systems require clear separation of privileges (e.g., Admin, Staff, End-User).",
            })
        if not has_modules:
            missing_items.append({
                "key": "core_modules",
                "label": "Core modules and data entities",
                "importance": "recommended",
                "reason": "Defines domain models, REST endpoints, and relational schema.",
            })
        if not has_db:
            missing_items.append({
                "key": "database_and_api",
                "label": "Relational database, API style, and frontend/client scope",
                "importance": "recommended",
                "reason": "Clarifies JPA/Hibernate database engine and whether a UI or REST API only is expected.",
            })
        if not has_security:
            missing_items.append({
                "key": "security_and_compliance",
                "label": "Authentication, audit logging, and sensitive-data protection",
                "importance": "recommended",
                "reason": "Critical for systems handling personal or medical records.",
            })

        is_hospital = "hospital" in lower or "clinic" in lower
        if is_hospital:
            assumptions.append(
                "Assuming core hospital modules (Patient Registration, Doctor Scheduling/Appointments, Medical Records, and Billing) with RBAC for Admin, Doctor, and Receptionist."
            )
        else:
            assumptions.append(
                "Assuming standard CRUD workflows, role-based access control, and layered service/repository architecture."
            )
        if stated_tech:
            assumptions.append(f"Using the stated technology stack ({', '.join(stated_tech)}) with RESTful validation and exception handling.")

    else:
        # Category-aware general missing info detection
        if scores["context"]["score"] < 50:
            missing_items.append({
                "key": "context",
                "label": "Background context and objective",
                "importance": "recommended",
                "reason": "Explains why this output is needed and how it will be used.",
            })
        if category not in {"image_generation"} and not has_audience:
            missing_items.append({
                "key": "target_audience",
                "label": "Target audience",
                "importance": "recommended",
                "reason": "Adjusts tone, technical depth, and examples.",
            })
        if category == "coding" and not stated_tech:
            missing_items.append({
                "key": "tech_stack",
                "label": "Programming language, framework, or runtime environment",
                "importance": "recommended",
                "reason": "Prevents guessing an unintended language or library.",
            })
        if scores["output_format"]["score"] < 50:
            missing_items.append({
                "key": "output_format",
                "label": "Expected output structure or format",
                "importance": "recommended",
                "reason": "Defines how the AI should organize its response.",
            })

    # Determine whether clarification should be flagged
    needs_clarification = len(critical_missing) >= 2
    if not needs_clarification and not assumptions:
        if stated_tech:
            assumptions.append(f"Proceeding with the stated technologies ({', '.join(stated_tech)}).")
        if scores["output_format"]["score"] < 50:
            assumptions.append("Applying a structured, practical default output format.")

    clarity_assessment = build_clarity_assessment(
        trimmed,
        clarity_score=clarity_score,
        conflicts=conflicts,
        vague_words=vague_list,
        dangling=dangling,
        domain=domain,
    )

    return {
        "detected_intent": domain,
        "stated_technologies": stated_tech,
        "clarity_assessment": clarity_assessment,
        "missing_information": missing_items,
        "clarification": {
            "needs_clarification": needs_clarification,
            "critical_missing": critical_missing,
            "questions": questions[:5],
            "assumptions": assumptions,
        },
    }
