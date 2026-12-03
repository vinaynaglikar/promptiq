import re
from typing import Dict, Any, List, Tuple
from app.improvement.templates import (
    CATEGORY_ROLES,
    CATEGORY_FORMATS,
    NO_FABRICATION_CONSTRAINT,
    TARGET_MODEL_LABELS,
)
from app.evaluation.scorer import evaluate_prompt
from app.evaluation.diff import compute_diff
from app.evaluation.domain_analyzer import detect_domain, extract_stated_technologies


PLACEHOLDER_CATALOG: Dict[str, Tuple[str, str]] = {
    "[PASTE_THE_TEXT_OR_CODE_HERE]": (
        "Insert the exact source text, error log, or code snippet that should be analyzed or modified.",
        "Paste function code or draft paragraph here",
    ),
    "[BUSINESS_TYPE_AND_PRIMARY_GOAL]": (
        "State your business type/industry, what you sell or offer, and the primary goal (leads, bookings, or sales).",
        "Local dental clinic aiming to increase online appointment bookings",
    ),
    "[IDEAL_CUSTOMERS]": (
        "Describe who your target customers are so messaging, tone, and calls to action fit them.",
        "Families and working professionals within 15 miles of Austin, TX",
    ),
    "[REQUIRED_PAGES_AND_SECTIONS]": (
        "List the specific pages and key sections the website needs.",
        "Home, Services, Pricing, About, Testimonials, Contact",
    ),
    "[ESSENTIAL_WEBSITE_FEATURES]": (
        "Specify required interactive functionality (forms, booking widget, newsletter, CMS, analytics).",
        "Mobile-friendly contact form with spam protection and Google Calendar booking link",
    ),
    "[DESIGN_STYLE_OR_REFERENCE_SITES]": (
        "Describe preferred visual style, brand colors, or 1-2 reference websites you like.",
        "Clean editorial layout, warm neutral palette, similar to Linear or Stripe",
    ),
    "[PREFERRED_TECH_STACK_AND_HOSTING]": (
        "Specify your preferred framework/CMS and deployment platform (or ask for a recommendation).",
        "React + Tailwind CSS deployed on Vercel, or static HTML/CSS",
    ),
    "[PRODUCT_CATALOG_AND_VARIANTS]": (
        "Describe what you are selling (physical vs. digital), approximate catalog size, and variants.",
        "~120 apparel items with size/color variants and inventory tracking",
    ),
    "[TARGET_SHOPPERS_AND_CURRENCY]": (
        "Specify buyer segment (B2C/B2B), primary region, and supported currency.",
        "B2C shoppers in North America using USD",
    ),
    "[PAYMENT_GATEWAY]": (
        "Name the checkout/payment provider to integrate (using test/sandbox mode during development).",
        "Stripe Checkout (with guest checkout + order history)",
    ),
    "[DATABASE_ENGINE]": (
        "Specify the database engine for persistent records and relationships.",
        "PostgreSQL or MySQL",
    ),
    "[AUTH_AND_DEPLOYMENT_TARGET]": (
        "Specify authentication method and target hosting environment.",
        "JWT authentication; frontend on Vercel and API on Render/Railway",
    ),
    "[YOUR_ROLE_AND_PRIMARY_GOAL]": (
        "State your profession/discipline and what the portfolio should achieve.",
        "Full-stack software engineer seeking senior backend/frontend roles",
    ),
    "[PRIMARY_AUDIENCE]": (
        "Identify who will view the portfolio most.",
        "Engineering hiring managers and technical recruiters",
    ),
    "[PORTFOLIO_SECTIONS]": (
        "List the sections to include on the portfolio.",
        "Hero bio, 4 featured project case studies, skills/experience timeline, downloadable CV, contact form",
    ),
    "[ACCENT_COLOR_OR_TYPOGRAPHY_PREFERENCE]": (
        "Specify accent colors, typography, or layout inspiration beyond dark mode.",
        "Charcoal dark background (#111113) with muted blue accent and monospace metadata",
    ),
    "[FRONTEND_STACK_AND_HOSTING]": (
        "Choose your preferred frontend stack and static/SSR hosting target.",
        "React + Tailwind CSS on Vercel or GitHub Pages",
    ),
    "[CHATBOT_USE_CASE_AND_DOMAIN]": (
        "Define the assistant's exact domain and tasks so responses can be scoped accurately.",
        "SaaS customer support bot answering billing, onboarding, and troubleshooting questions",
    ),
    "[CHATBOT_TARGET_USERS]": (
        "Describe who will use the chatbot and where they access it.",
        "Logged-in web app users via an embedded support drawer",
    ),
    "[KNOWLEDGE_SOURCE_AND_MEMORY]": (
        "Specify whether the bot retrieves from your docs/APIs (RAG/tools) and how conversation memory works.",
        "RAG over Markdown help-center docs with 10-turn session history",
    ),
    "[TARGET_LATENCY_MS]": (
        "Define a measurable speed target instead of 'fast' (e.g., time-to-first-token and total response budget).",
        "First streamed token under 800 ms; full reply under 4 seconds",
    ),
    "[LLM_PROVIDER_AND_BACKEND_STACK]": (
        "Specify the LLM provider/model and backend/UI framework.",
        "OpenAI/Claude API or local Ollama with FastAPI streaming SSE and React UI",
    ),
    "[USER_ROLES_AND_PERMISSIONS]": (
        "List the system user roles and what data or actions each role can access.",
        "Admin (full control), Doctor (patient charts & prescriptions), Receptionist (appointments & billing)",
    ),
    "[CORE_SYSTEM_MODULES]": (
        "List the core functional modules and domain entities required.",
        "Patient registration, appointment scheduling, medical records, prescriptions, invoicing",
    ),
    "[API_AND_FRONTEND_SCOPE]": (
        "Specify whether you need REST APIs only or a paired frontend UI, plus auth strategy.",
        "RESTful JSON APIs with JWT RBAC and OpenAPI/Swagger documentation",
    ),
    "[PROJECT_BACKGROUND_AND_GOAL]": (
        "Explain the project context and the outcome you want to achieve with this output.",
        "Building an internal onboarding guide so new hires can set up the repo in 15 minutes",
    ),
    "[INTENDED_AUDIENCE]": (
        "Specify who will read or use this output so depth and vocabulary match.",
        "Junior backend developers familiar with basic Python",
    ),
    "[PROGRAMMING_LANGUAGE_AND_RUNTIME]": (
        "Specify the language, framework, and version constraints.",
        "Python 3.12 with standard library only",
    ),
    "[INPUT_OUTPUT_AND_TEST_SCOPE]": (
        "Describe expected inputs/outputs and which edge cases or tests to include.",
        "Validate malformed rows and include pytest unit tests",
    ),
    "[DESIRED_TONE_AND_STYLE]": (
        "Specify the writing tone and stylistic voice.",
        "Clear, practical, and conversational without marketing hype",
    ),
    "[TARGET_WORD_COUNT]": (
        "Specify an approximate length or word count range.",
        "800-1000 words",
    ),
    "[ART_STYLE_OR_MEDIUM]": (
        "Specify the visual medium or artistic style.",
        "Cinematic editorial photography or clean 3D isometric illustration",
    ),
    "[LIGHTING_AND_COMPOSITION]": (
        "Specify lighting, camera angle, framing, and color mood.",
        "Soft natural window light, wide-angle framing, muted warm palette",
    ),
    "[NEGATIVE_CONSTRAINTS]": (
        "List visual artifacts or elements to exclude.",
        "No text overlays, no watermarks, no extra limbs",
    ),
}


def normalize_task_text(prompt: str) -> str:
    """
    Normalizes task text per Appendix D.1:
    - trim, collapse whitespace, capitalize first letter, ensure terminal punctuation.
    - Never rewrites the user's words beyond this.
    """
    trimmed = " ".join(prompt.strip().split())
    if not trimmed:
        return ""
    capitalized = trimmed[0].upper() + trimmed[1:] if len(trimmed) > 1 else trimmed[0].upper()
    if not re.search(r"[.!?]$", capitalized):
        capitalized += "."
    return capitalized


def extract_placeholders(text: str) -> List[str]:
    """Extracts all [UPPERCASE_WITH_UNDERSCORES] placeholders in order of appearance."""
    matches = re.findall(r"\[[A-Z0-9_]+\]", text)
    seen = set()
    result = []
    for m in matches:
        if m not in seen:
            seen.add(m)
            result.append(m)
    return result


def build_placeholder_guides(placeholders: List[str]) -> List[Dict[str, Any]]:
    """Returns clear explanations for each placeholder present in the improved prompt."""
    guides: List[Dict[str, Any]] = []
    for ph in placeholders:
        if ph in PLACEHOLDER_CATALOG:
            desc, example = PLACEHOLDER_CATALOG[ph]
        else:
            readable = ph.strip("[]").replace("_", " ").lower()
            desc = f"Provide specific details for {readable}."
            example = None
        guides.append({
            "placeholder": ph,
            "description": desc,
            "example": example,
        })
    return guides


def _format_sections(
    blocks: List[Tuple[str, str]],
    target_model: str,
) -> str:
    """Formats logical prompt blocks according to the selected target AI model."""
    if target_model == "claude":
        tag_map = {
            "role": "role",
            "task": "task",
            "input": "input",
            "context": "context",
            "target_audience": "target_audience",
            "requirements": "requirements",
            "technical_specs": "technical_specifications",
            "constraints": "constraints",
            "output_format": "output_format",
            "quality_criteria": "quality_criteria",
        }
        return "\n\n".join(
            f"<{tag_map.get(key, key)}>\n{body}\n</{tag_map.get(key, key)}>"
            for key, body in blocks
        )

    if target_model == "chatgpt":
        heading_map = {
            "role": "### Role",
            "task": "### Task",
            "input": "### Input",
            "context": "### Context",
            "target_audience": "### Target Audience",
            "requirements": "### Requirements",
            "technical_specs": "### Technical Specifications",
            "constraints": "### Constraints",
            "output_format": "### Output Format",
            "quality_criteria": "### Quality & Validation Criteria",
        }
        return "\n\n".join(f"{heading_map.get(key, f'### {key}')}\n{body}" for key, body in blocks)

    if target_model == "gemini":
        order = {
            "role": 0,
            "context": 1,
            "target_audience": 2,
            "input": 3,
            "task": 4,
            "requirements": 5,
            "technical_specs": 6,
            "constraints": 7,
            "output_format": 8,
            "quality_criteria": 9,
        }
        blocks = sorted(blocks, key=lambda item: order.get(item[0], 99))

    rendered: List[str] = []
    for key, body in blocks:
        if key == "role":
            rendered.append(body)
        elif key == "task":
            if target_model == "reasoning":
                rendered.append(f"Goal: {body}")
            elif target_model == "image":
                rendered.append(f"Subject & scene: {body}")
            else:
                rendered.append(f"Task: {body}")
        elif key == "input":
            rendered.append(f"Input:\n{body}")
        elif key == "context":
            rendered.append(f"Context:\n{body}" if "\n" in body or not body.startswith("Context:") else body)
        elif key == "target_audience":
            rendered.append(f"Target Audience: {body}")
        elif key == "requirements":
            rendered.append(f"Requirements:\n{body}")
        elif key == "technical_specs":
            rendered.append(f"Technical Specifications:\n{body}")
        elif key == "constraints":
            lbl = "Visual details" if target_model == "image" else "Constraints"
            rendered.append(f"{lbl}:\n{body}")
        elif key == "output_format":
            rendered.append(f"Expected Output: {body}")
        elif key == "quality_criteria":
            rendered.append(f"Quality & Validation Criteria:\n{body}")
    return "\n\n".join(rendered)


def _add_specialized_domain_blocks(
    domain: str,
    prompt: str,
    lower: str,
    stated_tech: List[str],
    blocks: List[Tuple[str, str]],
    changes: List[Dict[str, str]],
    target_model: str,
    orig_eval: Dict[str, Any],
) -> None:
    """Populates tailored sections & meaningful placeholders for recognized software/web/AI domains."""
    normalized_task = normalize_task_text(prompt)
    role_map = {
        "business_website": "a senior full-stack web developer and conversion-focused UX designer",
        "ecommerce_website": "a senior full-stack e-commerce architect",
        "portfolio_website": "a front-end web engineer and UI designer",
        "ai_chatbot": "a senior conversational AI and backend systems engineer",
        "enterprise_system": "a principal enterprise software architect",
    }

    matched_role_ids = [s["id"] for s in orig_eval["scores"]["context"]["matched"]]
    if "role_persona" not in matched_role_ids:
        if target_model == "reasoning":
            changes.append({
                "type": "target_model_style",
                "description": "Omitted persona framing because reasoning models perform better with direct task framing.",
            })
        else:
            blocks.append(("role", f"Act as {role_map[domain]}."))
            changes.append({
                "type": "added_role",
                "description": f"Assigned specialist role ({role_map[domain]}) matched to {domain.replace('_', ' ')}.",
            })

    blocks.append(("task", normalized_task))

    if domain == "business_website":
        blocks.append(("context", "Business type, industry & primary goal: [BUSINESS_TYPE_AND_PRIMARY_GOAL]"))
        blocks.append(("target_audience", "[IDEAL_CUSTOMERS]"))
        blocks.append((
            "requirements",
            "- Required pages & sections: [REQUIRED_PAGES_AND_SECTIONS]\n"
            "- Essential functionality: [ESSENTIAL_WEBSITE_FEATURES]\n"
            "- UI/UX style & design references: [DESIGN_STYLE_OR_REFERENCE_SITES]",
        ))
        tech_line = f"- Preferred stack & hosting: {', '.join(stated_tech)}" if stated_tech else "- Preferred stack & hosting: [PREFERRED_TECH_STACK_AND_HOSTING]"
        blocks.append(("technical_specs", tech_line))
        blocks.append((
            "constraints",
            "- Ensure responsive mobile-first layout, accessible color contrast, HTTPS, and form input/spam validation.\n"
            "- Optimize initial page load speed and semantic HTML for SEO.\n"
            "- Do not invent business claims, pricing, or testimonials; mark placeholder copy clearly.",
        ))
        blocks.append((
            "output_format",
            "Provide the site architecture, page/section breakdown, responsive implementation in fenced code blocks, and deployment instructions.",
        ))
        blocks.append((
            "quality_criteria",
            "- Verify desktop and mobile breakpoints, keyboard navigation, form error states, and SEO metadata.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": "Tailored structure for a business website (industry, conversion goal, pages, features, UX, security/SEO, deployment) without inventing business details.",
        })

    elif domain == "ecommerce_website":
        blocks.append(("context", "Store catalog & product variants: [PRODUCT_CATALOG_AND_VARIANTS]"))
        blocks.append(("target_audience", "[TARGET_SHOPPERS_AND_CURRENCY]"))
        blocks.append((
            "requirements",
            "- Product catalog browsing, search/filtering, and product detail views.\n"
            "- Shopping cart state management, checkout flow via [PAYMENT_GATEWAY], and order confirmation/history.",
        ))
        stack_str = ", ".join(stated_tech) if stated_tech else "React and Node.js"
        blocks.append((
            "technical_specs",
            f"- Frontend & Backend Stack: {stack_str} (preserved from prompt)\n"
            "- Database: [DATABASE_ENGINE]\n"
            "- Authentication & Deployment: [AUTH_AND_DEPLOYMENT_TARGET]",
        ))
        blocks.append((
            "constraints",
            "- Perform price, tax, and inventory validation strictly server-side; enforce HTTPS, input validation, and parameterized queries.\n"
            "- Do not hardcode real payment API keys or fabricate product data.",
        ))
        blocks.append((
            "output_format",
            "Provide system architecture, database schema, backend REST endpoints, frontend component code in fenced code blocks, and local setup instructions.",
        ))
        blocks.append((
            "quality_criteria",
            "- Include unit/integration tests covering empty cart, invalid quantity, out-of-stock handling, and checkout validation.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": "Preserved React/Node.js stack and added e-commerce catalog, payment, server-side validation, database, and deployment specifications.",
        })

    elif domain == "portfolio_website":
        blocks.append(("context", "Profession & primary goal: [YOUR_ROLE_AND_PRIMARY_GOAL]"))
        blocks.append(("target_audience", "[PRIMARY_AUDIENCE]"))
        ui_note = "Dark mode theme (preserved from prompt)" if "dark" in lower else "Responsive theme"
        blocks.append((
            "requirements",
            f"- Visual design: {ui_note}; typography & accent preference: [ACCENT_COLOR_OR_TYPOGRAPHY_PREFERENCE]\n"
            "- Sections to include: [PORTFOLIO_SECTIONS]",
        ))
        tech_line = f"- Frontend stack: {', '.join(stated_tech)}" if stated_tech else "- Frontend stack & hosting: [FRONTEND_STACK_AND_HOSTING]"
        blocks.append(("technical_specs", tech_line))
        blocks.append((
            "constraints",
            "- Ensure WCAG AA contrast in dark mode, fast asset/image loading, and clean mobile-to-desktop responsiveness.\n"
            "- Do not fabricate project metrics, employer names, or testimonials.",
        ))
        blocks.append((
            "output_format",
            "Provide the component/section layout, responsive code in fenced code blocks, and static deployment steps.",
        ))
        blocks.append((
            "quality_criteria",
            "- Verify dark-mode text contrast, keyboard focus rings, responsive navigation, and working anchor/contact interactions.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": "Preserved dark-mode preference and structured portfolio sections, contrast checks, stack/hosting, and deployment.",
        })

    elif domain == "ai_chatbot":
        blocks.append(("context", "Chatbot domain & use case: [CHATBOT_USE_CASE_AND_DOMAIN]"))
        blocks.append(("target_audience", "[CHATBOT_TARGET_USERS]"))
        blocks.append((
            "requirements",
            "- Knowledge & context: [KNOWLEDGE_SOURCE_AND_MEMORY]\n"
            "- Replace vague 'fast and smart' goals with measurable behavior: stream responses with target first-token latency of [TARGET_LATENCY_MS], ground answers in retrieved context, and admit uncertainty when unsure.",
        ))
        tech_line = f"- Model & stack: {', '.join(stated_tech)}" if stated_tech else "- Model provider & backend stack: [LLM_PROVIDER_AND_BACKEND_STACK]"
        blocks.append(("technical_specs", tech_line))
        blocks.append((
            "constraints",
            "- Add prompt-injection guardrails, input length limits, rate limiting, and graceful API error fallbacks.\n"
            f"- {NO_FABRICATION_CONSTRAINT}",
        ))
        blocks.append((
            "output_format",
            "Provide system architecture, streaming chat API design, grounded system prompt, and runnable code in fenced code blocks.",
        ))
        blocks.append((
            "quality_criteria",
            "- Validate response streaming latency, groundedness against source documents, out-of-scope refusal, and timeout fallback behavior.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": "Converted subjective 'fast and smart' phrasing into measurable latency streaming, RAG grounding, guardrails, and evaluation criteria.",
        })

    elif domain == "enterprise_system":
        is_hospital = "hospital" in lower or "clinic" in lower
        role_hint = "User roles & permissions (e.g., Admin, Doctor, Nurse, Receptionist, Patient): [USER_ROLES_AND_PERMISSIONS]" if is_hospital else "User roles & permissions: [USER_ROLES_AND_PERMISSIONS]"
        blocks.append(("context", role_hint))
        blocks.append(("requirements", "- Core functional modules & workflows: [CORE_SYSTEM_MODULES]"))
        stack_str = ", ".join(stated_tech) if stated_tech else "Java Spring Boot"
        blocks.append((
            "technical_specs",
            f"- Backend Stack: {stack_str} (preserved from prompt)\n"
            "- Database Engine: [DATABASE_ENGINE]\n"
            "- API & Client Scope: [API_AND_FRONTEND_SCOPE]",
        ))
        privacy_line = (
            "- Enforce role-based access control (RBAC), DTO validation, centralized exception handling, audit logging, and strict patient/PII privacy safeguards."
            if is_hospital
            else "- Enforce role-based access control (RBAC), input validation, centralized exception handling, and audit logging."
        )
        blocks.append((
            "constraints",
            f"{privacy_line}\n"
            "- Do not fabricate compliance certifications or production database credentials.",
        ))
        blocks.append((
            "output_format",
            "Provide layered package architecture, relational entity schema, REST controller/service/repository code in fenced code blocks, and configuration steps.",
        ))
        test_hint = "JUnit 5 and Mockito" if "Java" in stated_tech or "Spring Boot" in stated_tech else "automated unit and integration tests"
        blocks.append((
            "quality_criteria",
            f"- Include {test_hint} covering validation failures, unauthorized access (401/403), and core business workflows.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": f"Preserved {stack_str} and structured enterprise RBAC, data entities, database, security/privacy, and {test_hint} validation criteria.",
        })


def improve_prompt_rule_based(
    prompt: str,
    category: str = "general",
    orig_eval: Dict[str, Any] = None,
    target_model: str = "general",
) -> Dict[str, Any]:
    """
    Intelligent, deterministic prompt improvement engine.
    Adapts missing-info detection, placeholders, and structural sections to the prompt's actual intent.
    """
    if orig_eval is None:
        orig_eval = evaluate_prompt(prompt, category=category, target_model=target_model)

    normalized_task = normalize_task_text(prompt)
    lower = prompt.strip().lower()
    domain = orig_eval.get("detected_intent") or detect_domain(prompt, category)
    stated_tech = extract_stated_technologies(prompt)
    conflicts = orig_eval.get("conflicts", [])

    changes: List[Dict[str, str]] = []
    blocks: List[Tuple[str, str]] = []

    specialized_domains = {
        "business_website",
        "ecommerce_website",
        "portfolio_website",
        "ai_chatbot",
        "enterprise_system",
    }

    if domain in specialized_domains and target_model != "image":
        _add_specialized_domain_blocks(
            domain=domain,
            prompt=prompt,
            lower=lower,
            stated_tech=stated_tech,
            blocks=blocks,
            changes=changes,
            target_model=target_model,
            orig_eval=orig_eval,
        )
    else:
        clarity_res = orig_eval["scores"]["clarity"]
        spec_res = orig_eval["scores"]["specificity"]
        ctx_res = orig_eval["scores"]["context"]
        const_res = orig_eval["scores"]["constraints"]
        out_res = orig_eval["scores"]["output_format"]
        is_image_mode = category == "image_generation" or target_model == "image"

        # 1. Role
        matched_role_ids = [s["id"] for s in ctx_res["matched"]]
        role_name = CATEGORY_ROLES.get(category)
        if role_name and "role_persona" not in matched_role_ids and not is_image_mode:
            if target_model == "reasoning":
                changes.append({
                    "type": "target_model_style",
                    "description": "Omitted persona framing because reasoning models perform better with direct task framing.",
                })
            else:
                blocks.append(("role", f"Act as {role_name}."))
                changes.append({
                    "type": "added_role",
                    "description": "Added an appropriate expert role (edit if needed).",
                })

        # 2. Task / Objective
        blocks.append(("task", normalized_task))

        # 3. Input (if dangling pronoun reference)
        clarity_missed_ids = [s["id"] for s in clarity_res["missed"]]
        if "dangling_reference" in clarity_missed_ids:
            blocks.append(("input", "[PASTE_THE_TEXT_OR_CODE_HERE]"))
            changes.append({
                "type": "added_placeholder",
                "description": "Added [PASTE_THE_TEXT_OR_CODE_HERE] so 'it'/'this' has explicit input material.",
            })

        # 4. Context & Audience (only if needed)
        if ctx_res["score"] < 70 and target_model != "image":
            blocks.append(("context", "[PROJECT_BACKGROUND_AND_GOAL]"))
            changes.append({
                "type": "added_placeholder",
                "description": "Added [PROJECT_BACKGROUND_AND_GOAL] to clarify project purpose and situation.",
            })

        has_audience = "audience_stated" in [s["id"] for s in spec_res["matched"]]
        if not has_audience and not is_image_mode:
            blocks.append(("target_audience", "[INTENDED_AUDIENCE]"))
            changes.append({
                "type": "added_placeholder",
                "description": "Added [INTENDED_AUDIENCE] so tone and depth match the reader.",
            })

        # 5. Technical specs / Constraints
        if const_res["score"] < 70:
            if target_model == "image":
                blocks.append((
                    "constraints",
                    "- Style & medium: [ART_STYLE_OR_MEDIUM]\n"
                    "- Lighting & composition: [LIGHTING_AND_COMPOSITION]\n"
                    "- Avoid: [NEGATIVE_CONSTRAINTS]",
                ))
                changes.append({
                    "type": "added_placeholder",
                    "description": "Added visual style, lighting/composition, and negative constraint placeholders.",
                })
            elif category == "coding":
                tech_bullets: List[str] = []
                if stated_tech:
                    tech_bullets.append(f"- Stack: {', '.join(stated_tech)} (preserved from prompt)")
                else:
                    tech_bullets.append("- Language & runtime: [PROGRAMMING_LANGUAGE_AND_RUNTIME]")
                tech_bullets.append("- Inputs, outputs & tests: [INPUT_OUTPUT_AND_TEST_SCOPE]")
                blocks.append(("technical_specs", "\n".join(tech_bullets)))
                blocks.append(("constraints", f"- {NO_FABRICATION_CONSTRAINT}"))
                changes.append({
                    "type": "added_technical_specs",
                    "description": "Added coding specifications and anti-fabrication constraint tailored to the task.",
                })
            elif category != "image_generation":
                blocks.append((
                    "constraints",
                    "- Tone & style: [DESIRED_TONE_AND_STYLE]\n"
                    "- Target length: [TARGET_WORD_COUNT]\n"
                    f"- {NO_FABRICATION_CONSTRAINT}",
                ))
                changes.append({
                    "type": "added_constraint",
                    "description": "Added tone, length, and anti-hallucination constraints.",
                })

        # 6. Expected Output
        if out_res["score"] < 70:
            fmt_key = "image_generation" if target_model == "image" else category
            cat_format = CATEGORY_FORMATS.get(fmt_key, CATEGORY_FORMATS["general"])
            blocks.append(("output_format", cat_format))
            changes.append({
                "type": "added_output_format",
                "description": "Added an explicit expected output structure.",
            })

    if target_model != "general":
        target_label = TARGET_MODEL_LABELS.get(target_model, target_model)
        changes.append({
            "type": "target_model_style",
            "description": f"Formatted prompt structure for {target_label}.",
        })

    for c in conflicts:
        changes.append({
            "type": "conflict_warning",
            "description": f"Conflict detected: {c['description']} – please decide which instruction to keep.",
        })

    improved_prompt = _format_sections(blocks, target_model)
    placeholders = extract_placeholders(improved_prompt)
    placeholder_guides = build_placeholder_guides(placeholders)

    clean_for_scoring = re.sub(r"\[[A-Z0-9_]+\]", "", improved_prompt)
    improved_eval = evaluate_prompt(clean_for_scoring, category=category, target_model=target_model)

    diff_segments = compute_diff(prompt, improved_prompt)

    return {
        "detected_intent": domain,
        "improved_prompt": improved_prompt,
        "changes": changes,
        "placeholders": placeholders,
        "placeholder_guides": placeholder_guides,
        "clarification": orig_eval.get("clarification"),
        "diff": diff_segments,
        "original_evaluation": orig_eval,
        "improved_evaluation": improved_eval,
    }
