"""
Domain-aware prompt analysis, 3-tier missing information detection
(critical vs. optional vs. reasonably recommended), intelligent clarification,
and deliverable-scope detection for PromptIQ.

Pure Python standard library only. Never fabricates user business details,
technologies, or requirements.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple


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

# Context-aware feature recommendations for known website business types
WEBSITE_RECOMMENDED_FEATURES: Dict[str, List[str]] = {
    "restaurant_website": [
        "Categorized menu with prices and dietary indicators",
        "Table reservations / booking link",
        "Location map, address, phone (click-to-call), and opening hours",
        "Food photography gallery and customer reviews",
    ],
    "ecommerce_website": [
        "Product catalog with category filtering and search",
        "Shopping cart and streamlined checkout flow",
        "Order confirmation and order tracking",
        "Clear shipping, return policy, and trust signals",
    ],
    "portfolio_website": [
        "Featured projects with problem/outcome summaries",
        "Skills, tools, and experience overview",
        "Client or colleague testimonials",
        "Direct contact form / email and resume link",
    ],
    "service_website": [
        "Clear service offerings and scope breakdown",
        "Online appointment booking or quote request form",
        "Transparent pricing tiers or starting-at guidance",
        "Client testimonials, credentials, and inquiry CTA",
    ],
    "startup_landing_page": [
        "Above-the-fold value proposition and primary CTA (Waitlist / Demo / Sign-up)",
        "Core product benefits and how-it-works overview",
        "Social proof (logos, early testimonials, or trust metrics)",
        "FAQ section and low-friction lead capture form",
    ],
}


def extract_stated_technologies(prompt: str) -> List[str]:
    lower = prompt.lower()
    found: List[str] = []
    for pattern, label in TECH_PATTERNS:
        if re.search(pattern, lower) and label not in found:
            found.append(label)
    return found


def detect_deliverable_scope(prompt: str, stated_tech: List[str]) -> str:
    """
    Infers the proportional deliverable scope so simple tasks are never
    bloated into enterprise full-stack builds.
    Returns: 'planning' | 'ui_ux' | 'frontend' | 'fullstack' | 'testing_deploy'
    """
    lower = prompt.lower()
    backend_tech = {"Node.js", "Express", "Java", "Spring Boot", "Python", "FastAPI", "Django", "Flask", "PostgreSQL", "MySQL", "MongoDB", "SQLite", "REST API", "GraphQL"}
    frontend_tech = {"React", "Next.js", "Vue.js", "Angular", "HTML", "CSS", "Tailwind CSS", "JavaScript", "TypeScript"}

    has_backend = bool(set(stated_tech) & backend_tech) or bool(re.search(r"\b(backend|database|server|api|auth|payment|management\s+system)\b", lower))
    has_frontend = bool(set(stated_tech) & frontend_tech) or bool(re.search(r"\b(frontend|ui|website|landing\s+page|portfolio|dark\s*mode|responsive)\b", lower))

    if re.search(r"\b(plan|outline|architecture|wireframe|strategy|roadmap)\b", lower) and not re.search(r"\b(build|create|develop|implement|code)\b", lower):
        return "planning"
    if re.search(r"\b(ui/ux|mockup|design\s+system|figma|wireframe)\b", lower) and not has_backend:
        return "ui_ux"
    if has_backend and has_frontend:
        return "fullstack"
    if has_backend:
        return "fullstack"
    if re.search(r"\b(deploy|ci/cd|testing\s+suite|docker)\b", lower):
        return "testing_deploy"
    return "frontend"


def detect_domain(prompt: str, category: str = "general") -> str:
    """Detects the specific task domain from the prompt and selected category."""
    lower = prompt.lower()

    if re.search(r"\b(e-?commerce|online\s+shop(?:ping)?|online\s+store|shopping\s+cart|checkout|marketplace)\b", lower):
        return "ecommerce_website"
    if re.search(r"\b(restaurant|cafe|bistro|bakery|pizzeria|diner|catering)\b", lower):
        return "restaurant_website"
    if re.search(r"\b(portfolio|personal\s+website|personal\s+site|resume\s+site|cv\s+website)\b", lower):
        return "portfolio_website"
    if re.search(r"\b(startup|saas|waitlist|product\s+launch)\b", lower) and re.search(r"\b(landing\s+page|website|site|page)\b", lower):
        return "startup_landing_page"
    if re.search(r"\blanding\s+page\b", lower):
        return "startup_landing_page"
    if re.search(
        r"\b(salon|clinic|dental|plumbing|consulting|agency|law\s+firm|cleaning|repair|tutoring|service\s+business)\b",
        lower,
    ) and re.search(r"\b(website|site|page|web)\b", lower):
        return "service_website"
    if re.search(
        r"\b(management\s+system|hospital|clinic|erp|crm|inventory\s+system|school\s+system|hr\s+system|booking\s+system)\b",
        lower,
    ):
        return "enterprise_system"
    if re.search(r"\b(chat\s*bot|ai\s+assistant|conversational\s+ai|rag\s+bot|support\s+bot|virtual\s+assistant)\b", lower):
        return "ai_chatbot"
    if re.search(r"\b(web\s*site|web\s+app|webapp|homepage|company\s+site|business\s+site)\b", lower):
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
        parts.append("The primary intent is understandable, but lacks context or concrete scope.")
    else:
        parts.append("The instruction is too brief or open-ended to infer business context reliably.")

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
    - Distinguishes missing critical info vs. missing optional info vs. reasonably recommended features
    - Never assumes an unspecified business type
    - Detects proportional deliverable scope (avoids enterprise bloat on simple prompts)
    """
    trimmed = prompt.strip()
    lower = trimmed.lower()
    domain = detect_domain(trimmed, category)
    stated_tech = extract_stated_technologies(trimmed)
    deliverable_scope = detect_deliverable_scope(trimmed, stated_tech)

    clarity_score = scores["clarity"]["score"]
    clarity_missed = {s["id"] for s in scores["clarity"]["missed"]}
    dangling = "dangling_reference" in clarity_missed
    vague_list = vague_words or []

    missing_items: List[Dict[str, str]] = []
    questions: List[str] = []
    assumptions: List[str] = []
    critical_missing: List[str] = []
    optional_missing: List[str] = []
    recommended_features: List[str] = list(WEBSITE_RECOMMENDED_FEATURES.get(domain, []))

    has_audience = _has_any(lower, [
        r"\b(for|aimed at|targeting)\s+(?:beginners|students|developers|customers|clients|patients|shoppers|b2b|b2c|small business|enterprises|recruiters|diners|families|kids|adults)\b",
        r"\baudience\b",
    ])
    has_ui_pref = _has_any(lower, [
        r"\b(dark\s*mode|light\s*mode|minimalist|modern|clean|responsive|mobile-first|brutalist|corporate|playful)\b",
        r"\b(design\s+reference|inspired\s+by|color\s+palette|typography)\b",
    ])
    has_security = _has_any(lower, [
        r"\b(auth|authentication|oauth|jwt|rbac|role-based|https|ssl|encryption|hipaa|gdpr|pci|security|csrf|xss|rate\s*limit)\b"
    ])
    has_perf = _has_any(lower, [
        r"\b(latency|response\s*time|ms|seconds|caching|cdn|seo|lighthouse|core\s*web\s*vitals|pagination|scalable)\b"
    ])
    has_deploy = _has_any(lower, [
        r"\b(deploy|deployment|vercel|netlify|render|aws|gcp|azure|docker|github\s*pages|vps|hosting)\b"
    ])

    # --- Domain-Specific 3-Tier Intelligence ---

    if domain == "business_website":
        # Business type is genuinely unknown — NEVER guess it!
        missing_items.append({
            "key": "business_type",
            "label": "Business type and industry",
            "importance": "critical",
            "reason": "Without knowing what your business offers (e.g., restaurant, service, retail, SaaS), recommended pages and copy cannot be tailored accurately.",
        })
        critical_missing.append("Business type and industry")
        questions.append("What type of business is this (e.g., restaurant, service business, online store, consulting), and what do you offer?")

        missing_items.append({
            "key": "website_purpose",
            "label": "Primary website goal",
            "importance": "critical",
            "reason": "Determines the primary call-to-action (lead inquiries, appointment bookings, direct purchases, or brand showcase).",
        })
        critical_missing.append("Primary website goal")
        questions.append("What is the main action visitors should take (e.g., request a quote, book an appointment, buy online, or contact you)?")

        if not has_audience:
            missing_items.append({
                "key": "target_audience",
                "label": "Target customers",
                "importance": "critical",
                "reason": "Shapes tone, trust signals, and page messaging.",
            })
            critical_missing.append("Target customers")
            questions.append("Who are your target customers?")

        # Optional details (should NOT bloat placeholder count)
        optional_missing.extend([
            "Preferred tech stack or CMS (can recommend static HTML/CSS or React)",
            "Brand colors, typography, or design reference sites",
            "Hosting and custom domain preference",
        ])
        missing_items.append({
            "key": "optional_design_and_stack",
            "label": "Visual preferences, tech stack, and hosting",
            "importance": "optional",
            "reason": "Helpful for customization, though sensible mobile-first defaults can be recommended first.",
        })
        recommended_features = [
            "Clear value proposition & primary call-to-action (CTA)",
            "Mobile-first responsive layout & accessible navigation",
            "Trust-building elements (testimonials, credentials, clear contact info)",
            "Lead capture / contact inquiry form with spam validation",
        ]

    elif domain == "restaurant_website":
        critical_missing.append("Cuisine/restaurant concept & location")
        questions.append("What type of cuisine/dining style is it, and what is your city/neighborhood?")
        questions.append("Do you need online table reservations or online food ordering, or mainly a menu and contact/hours page?")

        missing_items.append({
            "key": "restaurant_identity",
            "label": "Cuisine style, location, and opening hours",
            "importance": "critical",
            "reason": "Shapes menu structure, local SEO, map embed, and branding.",
        })
        optional_missing.extend([
            "Menu items and pricing tiers",
            "Reservation provider (e.g., OpenTable, Resy, or simple contact form)",
            "Brand colors and photography style",
        ])
        missing_items.append({
            "key": "reservation_and_menu",
            "label": "Menu data and reservation/ordering preference",
            "importance": "optional",
            "reason": "Can start with a clean placeholder menu layout and direct phone/form booking.",
        })
        assumptions.append("Recommending core restaurant features: categorized Menu, Reservations, Location & Opening Hours, and mobile click-to-call.")

    elif domain == "ecommerce_website":
        has_catalog = _has_any(lower, [r"\b(products?|catalog|sku|digital|clothing|electronics|subscriptions?)\b"])
        has_payments = _has_any(lower, [r"\b(stripe|paypal|razorpay|checkout|payment)\b"])

        if not has_catalog:
            missing_items.append({
                "key": "product_catalog",
                "label": "Product types (physical vs. digital) and catalog scope",
                "importance": "critical",
                "reason": "Physical goods require shipping/inventory logic, while digital goods need instant delivery.",
            })
            critical_missing.append("Product types and catalog scope")
            questions.append("What types of products will you sell (physical goods, digital downloads, or services) and roughly how many items?")
        if not has_payments:
            optional_missing.append("Payment gateway (e.g., Stripe, PayPal, Razorpay)")
        if not stated_tech:
            optional_missing.append("Preferred tech stack (e.g., Shopify/WooCommerce vs. custom React + Node.js)")
        if not has_audience:
            optional_missing.append("Target shoppers, region, and currency")

        assumptions.extend([
            "Recommending core e-commerce features: Product Catalog with search/filters, Shopping Cart, Checkout, and Order Tracking.",
            "Excluding real payment credentials; checkout uses sandbox/test-ready integration patterns.",
        ])
        if stated_tech:
            assumptions.append(f"Using the stated stack ({', '.join(stated_tech)}) with server-side price/inventory validation.")

    elif domain == "portfolio_website":
        has_profession = _has_any(lower, [r"\b(developer|engineer|designer|photographer|writer|freelancer|student|artist|architect)\b"])
        if not has_profession:
            missing_items.append({
                "key": "profession_and_goal",
                "label": "Your discipline/role and primary goal (job search vs. freelance clients)",
                "importance": "critical",
                "reason": "Determines how projects, skills, and contact calls to action are framed.",
            })
            critical_missing.append("Discipline/role and portfolio goal")
            questions.append("What is your field/role (e.g., software developer, UI designer, writer), and is this mainly for job applications or freelance clients?")

        optional_missing.extend([
            "List of 3–5 featured projects with links",
            "Client/colleague testimonials and resume PDF",
            "Preferred stack or static host (e.g., HTML/CSS, React, Vercel, GitHub Pages)",
        ])
        if "dark" in lower:
            assumptions.append("Applying a dark-mode visual palette with accessible contrast and responsive layout.")
        assumptions.append("Recommending core portfolio sections: Projects, Skills, Testimonials, and Contact.")

    elif domain == "startup_landing_page":
        has_product = _has_any(lower, [r"\b(for\s+a\s+[a-z]+\s+startup|ai\s+tool|saas|fintech|healthtech|edtech|b2b|app\s+that|platform\s+that)\b"])
        if not has_product:
            missing_items.append({
                "key": "product_value_prop",
                "label": "Startup product and core value proposition",
                "importance": "critical",
                "reason": "Hero headline, benefits, and social proof must communicate what your product solves in 5 seconds.",
            })
            critical_missing.append("Startup product and value proposition")
            questions.append("What does your startup's product do, and what key problem does it solve for users?")

        if not has_audience:
            missing_items.append({
                "key": "target_audience",
                "label": "Ideal target user / customer",
                "importance": "critical",
                "reason": "Focuses hero messaging and conversion triggers.",
            })
            critical_missing.append("Ideal target user")
            questions.append("Who is the target user (e.g., solo founders, B2B marketing teams, developers)?")

        optional_missing.extend([
            "Primary CTA goal (waitlist signup, book a demo, start free trial)",
            "Pricing tiers or early social proof/testimonials",
            "Visual style or reference SaaS landing pages",
        ])
        assumptions.append("Focusing on conversion & UX: crisp above-the-fold CTA, lead capture, social proof, mobile-first design, and fast load speed.")

    elif domain == "service_website":
        if not has_audience:
            optional_missing.append("Local service area and target clients")
        optional_missing.extend([
            "Specific services list and pricing model",
            "Preferred booking tool or inquiry form fields",
        ])
        assumptions.append("Recommending core service-business features: Services, Booking/Scheduling, Pricing info, and Lead Inquiries.")

    elif domain == "ai_chatbot":
        has_use_case = _has_any(lower, [r"\b(customer\s+support|faq|coding|tutor|sales|internal|docs|documentation|healthcare|legal|ecommerce)\b"])
        has_knowledge = _has_any(lower, [r"\b(rag|vector|knowledge\s+base|pdf|database|documents?|api|tools?|function\s+calling)\b"])

        if not has_use_case:
            missing_items.append({
                "key": "chatbot_domain",
                "label": "Specific chatbot use case and domain",
                "importance": "critical",
                "reason": "'Smart' depends on the task (customer support, internal doc Q&A, coding assistant, etc.).",
            })
            critical_missing.append("Chatbot use case and domain")
            questions.append("What specific task or domain should the chatbot handle?")

        if not has_knowledge:
            missing_items.append({
                "key": "knowledge_source",
                "label": "Knowledge sources (RAG docs/APIs vs. general LLM)",
                "importance": "critical",
                "reason": "Determines whether retrieval grounding and citations are needed.",
            })
            critical_missing.append("Knowledge sources")
            questions.append("Should it answer from your own documents/APIs (RAG) or use a general LLM?")

        if not has_audience:
            optional_missing.append("Target user type and channel (web widget, Slack, API)")
        if not has_perf:
            optional_missing.append("Concrete latency target (e.g., streaming first token < 800 ms)")

    elif domain == "enterprise_system":
        has_roles = _has_any(lower, [r"\b(roles?|admin|doctor|nurse|patient|receptionist|staff|manager|rbac)\b"])
        has_db = _has_any(lower, [r"\b(postgres|mysql|sqlite|oracle|mongodb|database|jpa|hibernate)\b"])
        if not has_roles:
            optional_missing.append("Exact user roles and RBAC permissions")
        if not has_db:
            optional_missing.append("Relational database engine (e.g., PostgreSQL or MySQL)")
        if not has_security:
            optional_missing.append("Audit logging & compliance constraints")

        is_hospital = "hospital" in lower or "clinic" in lower
        if is_hospital:
            assumptions.append("Assuming core hospital workflows (Patient Registration, Appointments, Medical Records, Billing) with RBAC for Admin, Doctor, and Receptionist.")
        if stated_tech:
            assumptions.append(f"Using the stated stack ({', '.join(stated_tech)}) with input validation and automated tests.")

    else:
        if scores["context"]["score"] < 50:
            optional_missing.append("Background context and intended use")
        if category not in {"image_generation"} and not has_audience:
            optional_missing.append("Target audience")
        if category == "coding" and not stated_tech:
            optional_missing.append("Programming language or runtime")
        if scores["output_format"]["score"] < 50:
            optional_missing.append("Preferred output format")

    # Decide clarification threshold:
    # - Always flag needs_clarification when critical business/task identity is missing (>= 2 critical OR unknown business type on generic business_website)
    needs_clarification = len(critical_missing) >= 2 or (domain == "business_website" and "business_type" in [m["key"] for m in missing_items])

    if not needs_clarification and not assumptions:
        if stated_tech:
            assumptions.append(f"Proceeding with the stated technologies ({', '.join(stated_tech)}).")
        else:
            assumptions.append("Keeping implementation scope proportional to the request without unnecessary enterprise complexity.")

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
        "deliverable_scope": deliverable_scope,
        "stated_technologies": stated_tech,
        "clarity_assessment": clarity_assessment,
        "missing_information": missing_items,
        "clarification": {
            "needs_clarification": needs_clarification,
            "critical_missing": critical_missing,
            "optional_missing": optional_missing,
            "recommended_features": recommended_features,
            "questions": questions[:4],
            "assumptions": assumptions,
        },
    }
