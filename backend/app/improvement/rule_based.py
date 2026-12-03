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
from app.evaluation.domain_analyzer import (
    detect_domain,
    detect_deliverable_scope,
    extract_stated_technologies,
)


PLACEHOLDER_CATALOG: Dict[str, Tuple[str, str]] = {
    "[PASTE_THE_TEXT_OR_CODE_HERE]": (
        "Insert the exact source text, error log, or code snippet to analyze or edit.",
        "Paste function code or draft paragraph here",
    ),
    "[BUSINESS_TYPE_AND_OFFERINGS]": (
        "State your business type/industry and the core products or services you offer.",
        "Local residential landscaping company offering lawn care and patio design",
    ),
    "[PRIMARY_GOAL_AND_AUDIENCE]": (
        "Specify the main action visitors should take (inquiries, bookings, sales) and who your customers are.",
        "Generate quote requests from local homeowners",
    ),
    "[CUISINE_STYLE_AND_LOCATION]": (
        "Specify your restaurant's cuisine/dining style and city or neighborhood.",
        "Family-owned wood-fired Neapolitan pizzeria in Austin, TX",
    ),
    "[OPENING_HOURS_AND_RESERVATION_LINK]": (
        "Provide your opening hours, phone/address, and preferred reservation or ordering method.",
        "Tue–Sun 11am–10pm; reservations via OpenTable or phone",
    ),
    "[PRODUCT_TYPES_AND_CATALOG_SIZE]": (
        "Describe what you sell (physical vs. digital products), variants, and approximate catalog size.",
        "~80 handmade leather accessories with color variants",
    ),
    "[PAYMENT_AND_SHIPPING_SCOPE]": (
        "Specify checkout/payment preferences and shipping or tax regions (using sandbox keys for development).",
        "Stripe Checkout supporting USD and US flat-rate shipping",
    ),
    "[DATABASE_ENGINE]": (
        "Specify the database engine for persistent records and orders.",
        "PostgreSQL or MongoDB",
    ),
    "[YOUR_DISCIPLINE_AND_GOAL]": (
        "State your profession/field and whether the portfolio targets job recruiters or freelance clients.",
        "Frontend engineer targeting senior product-team roles",
    ),
    "[FEATURED_PROJECTS_LIST]": (
        "List 2–4 projects (title, summary, role, link) and contact details to showcase.",
        "3 React/TypeScript projects with GitHub/live links + LinkedIn and email",
    ),
    "[STARTUP_PRODUCT_AND_VALUE_PROP]": (
        "Explain what your startup's product does and the core problem it solves in one sentence.",
        "Automated invoice reconciliation tool that saves small agencies 5 hours/week",
    ),
    "[TARGET_USERS_AND_PRIMARY_CTA]": (
        "Identify your ideal users and the primary call-to-action button goal.",
        "Boutique agency founders; CTA: 'Join early access waitlist'",
    ),
    "[SERVICE_OFFERINGS_AND_AREA]": (
        "List your core services and the geographic area or client segment you serve.",
        "Residential plumbing & emergency repairs in Seattle",
    ),
    "[BOOKING_OR_PRICING_DETAILS]": (
        "State how clients book/inquire and whether starting prices or packages should be shown.",
        "Online quote form + emergency phone line with transparent flat-rate diagnostic fee",
    ),
    "[CHATBOT_USE_CASE_AND_DOMAIN]": (
        "Define what the chatbot helps users accomplish and its exact topic boundary.",
        "SaaS customer support assistant for billing and onboarding",
    ),
    "[KNOWLEDGE_SOURCE_AND_MEMORY]": (
        "Specify whether it retrieves from your docs/APIs (RAG/tools) or uses a general LLM.",
        "RAG over Markdown help-center docs with session conversation history",
    ),
    "[TARGET_LATENCY_MS]": (
        "Replace 'fast' with a measurable speed target (time-to-first-token and streaming).",
        "Stream first token in under 800 ms",
    ),
    "[LLM_PROVIDER_AND_BACKEND_STACK]": (
        "Specify preferred LLM provider/model and backend/UI framework.",
        "OpenAI/Claude API or local Ollama with FastAPI SSE",
    ),
    "[USER_ROLES_AND_PERMISSIONS]": (
        "List the system user roles and what actions each role can perform.",
        "Admin, Doctor, Nurse, Receptionist, Patient with RBAC",
    ),
    "[CORE_SYSTEM_MODULES]": (
        "List the core modules and domain entities required.",
        "Patient registration, appointment scheduling, medical records, billing",
    ),
    "[API_AND_FRONTEND_SCOPE]": (
        "Specify whether you need REST APIs only or a paired web UI, plus auth strategy.",
        "REST APIs with JWT RBAC and OpenAPI documentation",
    ),
    "[PROJECT_BACKGROUND_AND_GOAL]": (
        "Explain the project context and the outcome you want to achieve.",
        "Internal onboarding guide so new developers run the app in 15 minutes",
    ),
    "[INTENDED_AUDIENCE]": (
        "Specify who will read or use this output.",
        "Junior developers familiar with basic Python",
    ),
    "[PROGRAMMING_LANGUAGE_AND_RUNTIME]": (
        "Specify language, framework, and version constraints.",
        "Python 3.12 using standard library only",
    ),
    "[INPUT_OUTPUT_AND_TEST_SCOPE]": (
        "Describe inputs/outputs and key edge cases or tests to include.",
        "Handle malformed rows and include pytest unit tests",
    ),
    "[DESIRED_TONE_AND_STYLE]": (
        "Specify the writing tone and stylistic voice.",
        "Clear, practical, and free of hype",
    ),
    "[TARGET_WORD_COUNT]": (
        "Specify an approximate length or word count.",
        "800-1000 words",
    ),
    "[ART_STYLE_OR_MEDIUM]": (
        "Specify the visual medium or artistic style.",
        "Editorial photography or clean 3D isometric illustration",
    ),
    "[LIGHTING_AND_COMPOSITION]": (
        "Specify lighting, framing, and color mood.",
        "Soft natural window light, wide-angle framing, muted palette",
    ),
    "[NEGATIVE_CONSTRAINTS]": (
        "List visual artifacts or elements to exclude.",
        "No text overlays, no watermarks",
    ),
}


def normalize_task_text(prompt: str) -> str:
    """Normalizes task text while preserving user words verbatim."""
    trimmed = " ".join(prompt.strip().split())
    if not trimmed:
        return ""
    capitalized = trimmed[0].upper() + trimmed[1:] if len(trimmed) > 1 else trimmed[0].upper()
    if not re.search(r"[.!?]$", capitalized):
        capitalized += "."
    return capitalized


def extract_placeholders(text: str) -> List[str]:
    """Extracts all unique [UPPERCASE_WITH_UNDERSCORES] placeholders in order of appearance."""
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


def _expected_output_by_scope(scope: str, domain: str, stated_tech: List[str]) -> str:
    """Selects a flexible, proportional deliverable instead of forcing full code on every prompt."""
    if scope == "planning":
        return "Provide a structured site map, section-by-section wireframe outline, UX/conversion notes, and a clear implementation roadmap."
    if scope == "ui_ux":
        return "Provide the page hierarchy, UI/UX layout structure, sample conversion copy with clear CTAs, and visual design specifications."
    if scope == "fullstack":
        stack_note = f" using {', '.join(stated_tech)}" if stated_tech else ""
        return f"Provide the system architecture, data schema, backend API endpoints, frontend components{stack_note} in fenced code blocks, and setup steps."
    if scope == "testing_deploy":
        return "Provide automated test cases, validation checks, and step-by-step deployment configuration."

    # Proportional frontend/web default: layout + clean responsive code without enterprise bloat
    if domain == "business_website":
        return "First propose a concise page/section plan tailored to the business above, then provide a clean, responsive HTML/CSS (or React) implementation in fenced code blocks."
    if domain == "startup_landing_page":
        return "Provide high-converting section copy structure (hero, benefits, social proof, CTA, FAQ) and a clean responsive landing page implementation in fenced code blocks."
    return "Provide a clean section breakdown and responsive frontend implementation in fenced code blocks, with brief setup notes."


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
    deliverable_scope: str,
    blocks: List[Tuple[str, str]],
    changes: List[Dict[str, str]],
    target_model: str,
    orig_eval: Dict[str, Any],
) -> None:
    """
    Populates concise, proportional, context-aware sections with minimal placeholders
    tailored to the detected domain and deliverable scope.
    """
    normalized_task = normalize_task_text(prompt)
    role_map = {
        "business_website": "a web designer and conversion-focused front-end developer",
        "restaurant_website": "a web designer and hospitality UX specialist",
        "ecommerce_website": "an e-commerce web architect and UX designer",
        "portfolio_website": "a front-end developer and personal-brand UI designer",
        "startup_landing_page": "a conversion copywriter and startup landing-page designer",
        "service_website": "a small-business web designer and lead-conversion specialist",
        "ai_chatbot": "a conversational AI and backend systems engineer",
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
        # Keep only 2 essential placeholders; do NOT guess business type or bloat with enterprise specs
        blocks.append(("context", "Business type & offerings: [BUSINESS_TYPE_AND_OFFERINGS]"))
        blocks.append(("target_audience", "[PRIMARY_GOAL_AND_AUDIENCE]"))
        blocks.append((
            "requirements",
            "- Organize intuitive navigation and key pages tailored to the business above (e.g., Home, Services/Products, About, Contact).\n"
            "- Include a clear above-the-fold value proposition, prominent primary call-to-action (CTA), and lead-capture/inquiry path.\n"
            "- Add trust-building elements (client testimonials, credentials, clear contact details) without inventing facts.",
        ))
        if stated_tech:
            blocks.append(("technical_specs", f"- Stack: {', '.join(stated_tech)} (preserved from prompt)"))
        blocks.append((
            "constraints",
            "- Mobile-first responsive layout, accessible contrast/navigation (WCAG), and clean form validation.\n"
            "- Keep scope proportional and practical; do not invent business claims, prices, or testimonials.",
        ))
        blocks.append(("output_format", _expected_output_by_scope(deliverable_scope, domain, stated_tech)))
        changes.append({
            "type": "domain_tailoring",
            "description": "Added only 2 essential business/goal placeholders, conversion & UX guidance, and proportional output scope without assuming business type.",
        })

    elif domain == "restaurant_website":
        blocks.append(("context", "Restaurant concept & location: [CUISINE_STYLE_AND_LOCATION]"))
        blocks.append((
            "requirements",
            "- Categorized Menu with clear section headings, descriptions, and dietary notes (vegetarian, gluten-free, etc.).\n"
            "- Table Reservations & Ordering: [OPENING_HOURS_AND_RESERVATION_LINK].\n"
            "- Location, interactive map/directions link, opening hours, and mobile click-to-call button.\n"
            "- Trust & engagement: authentic food photography placeholders and customer review highlights.",
        ))
        if stated_tech:
            blocks.append(("technical_specs", f"- Stack: {', '.join(stated_tech)} (preserved from prompt)"))
        blocks.append((
            "constraints",
            "- Mobile-first responsive design (diners commonly browse on mobile for hours, menu, and directions) and accessible navigation.\n"
            "- Do not fabricate menu prices, addresses, phone numbers, or customer reviews.",
        ))
        blocks.append(("output_format", _expected_output_by_scope(deliverable_scope, domain, stated_tech)))
        changes.append({
            "type": "domain_tailoring",
            "description": "Added restaurant-specific features (menu, reservations, location/hours, mobile click-to-call, reviews) with only 2 focused placeholders.",
        })

    elif domain == "ecommerce_website":
        blocks.append(("context", "Products & catalog scope: [PRODUCT_TYPES_AND_CATALOG_SIZE]"))
        blocks.append((
            "requirements",
            "- Product catalog with category browsing, search/filtering, and clear product cards.\n"
            "- Shopping cart, streamlined checkout, and order confirmation/tracking.\n"
            "- Payment & shipping scope: [PAYMENT_AND_SHIPPING_SCOPE].\n"
            "- Conversion & trust: transparent shipping/return policies, security reassurance, and clear primary CTAs.",
        ))
        if stated_tech:
            blocks.append((
                "technical_specs",
                f"- Stack: {', '.join(stated_tech)} (preserved from prompt)\n"
                "- Persistence: [DATABASE_ENGINE]",
            ))
        blocks.append((
            "constraints",
            "- Mobile-first checkout UX, accessible controls, server-side price/inventory validation, and HTTPS/input validation.\n"
            "- Never hardcode real payment API keys or invent product catalog prices.",
        ))
        blocks.append(("output_format", _expected_output_by_scope(deliverable_scope, domain, stated_tech)))
        if deliverable_scope == "fullstack":
            blocks.append((
                "quality_criteria",
                "- Include tests covering empty cart, invalid quantity, out-of-stock handling, and checkout validation.",
            ))
        changes.append({
            "type": "domain_tailoring",
            "description": "Tailored e-commerce features (catalog, cart, checkout, order tracking, trust signals) proportionally to the requested scope.",
        })

    elif domain == "portfolio_website":
        blocks.append(("context", "Role & portfolio objective: [YOUR_DISCIPLINE_AND_GOAL]"))
        ui_line = (
            "- Apply a dark-mode visual palette with high-contrast readable typography (preserved from prompt)."
            if "dark" in lower
            else "- Use a clean, mobile-first visual hierarchy with strong typography and clear navigation."
        )
        blocks.append((
            "requirements",
            f"{ui_line}\n"
            "- Include core sections: Featured Projects ([FEATURED_PROJECTS_LIST]), Skills & Experience, Testimonials, and Contact / Resume link.\n"
            "- Include clear calls to action for hiring managers or prospective clients.",
        ))
        if stated_tech:
            blocks.append(("technical_specs", f"- Stack: {', '.join(stated_tech)} (preserved from prompt)"))
        blocks.append((
            "constraints",
            "- Accessible contrast (WCAG AA), fast asset loading, and clean mobile/desktop responsiveness.\n"
            "- Do not fabricate project metrics, company names, or testimonials.",
        ))
        blocks.append(("output_format", _expected_output_by_scope(deliverable_scope, domain, stated_tech)))
        changes.append({
            "type": "domain_tailoring",
            "description": "Tailored portfolio structure (projects, skills, testimonials, contact) with lightweight scope and only 2 placeholders.",
        })

    elif domain == "startup_landing_page":
        blocks.append(("context", "Product & value proposition: [STARTUP_PRODUCT_AND_VALUE_PROP]"))
        blocks.append(("target_audience", "[TARGET_USERS_AND_PRIMARY_CTA]"))
        blocks.append((
            "requirements",
            "- Above-the-fold hero with a sharp headline, concise value proposition, and prominent primary CTA.\n"
            "- Key benefits / 'How it works' section, social proof/trust signals, brief FAQ, and low-friction lead capture form.\n"
            "- Clear visual hierarchy and mobile-first responsive layout.",
        ))
        if stated_tech:
            blocks.append(("technical_specs", f"- Stack: {', '.join(stated_tech)} (preserved from prompt)"))
        blocks.append((
            "constraints",
            "- Fast page load speed, accessible forms/buttons, and clear privacy note on lead capture.\n"
            "- Do not invent user counts, funding claims, or customer logos.",
        ))
        blocks.append(("output_format", _expected_output_by_scope(deliverable_scope, domain, stated_tech)))
        changes.append({
            "type": "domain_tailoring",
            "description": "Optimized startup landing-page prompt for conversion (hero CTA, lead capture, social proof, mobile UX) with 2 focused placeholders.",
        })

    elif domain == "service_website":
        blocks.append(("context", "Service offerings & area: [SERVICE_OFFERINGS_AND_AREA]"))
        blocks.append((
            "requirements",
            "- Clear Services overview, online Booking or quote Inquiry form, and transparent Pricing guidance: [BOOKING_OR_PRICING_DETAILS].\n"
            "- Trust signals (certifications, client reviews, local contact info) and prominent booking/contact CTA.",
        ))
        if stated_tech:
            blocks.append(("technical_specs", f"- Stack: {', '.join(stated_tech)} (preserved from prompt)"))
        blocks.append((
            "constraints",
            "- Mobile-first responsive design, accessible forms with spam/input validation, and no fabricated claims or reviews.",
        ))
        blocks.append(("output_format", _expected_output_by_scope(deliverable_scope, domain, stated_tech)))
        changes.append({
            "type": "domain_tailoring",
            "description": "Tailored service-business structure (services, booking, pricing guidance, inquiries, trust signals).",
        })

    elif domain == "ai_chatbot":
        blocks.append(("context", "Chatbot domain & use case: [CHATBOT_USE_CASE_AND_DOMAIN]"))
        blocks.append((
            "requirements",
            "- Knowledge & context: [KNOWLEDGE_SOURCE_AND_MEMORY].\n"
            "- Replace 'fast and smart' with measurable targets: stream responses targeting [TARGET_LATENCY_MS], ground answers in retrieved context, and state uncertainty when unsure.",
        ))
        tech_line = f"- Stack: {', '.join(stated_tech)}" if stated_tech else "- Provider & stack: [LLM_PROVIDER_AND_BACKEND_STACK]"
        blocks.append(("technical_specs", tech_line))
        blocks.append((
            "constraints",
            "- Add prompt-injection guardrails, rate limiting, and timeout fallback handling.\n"
            f"- {NO_FABRICATION_CONSTRAINT}",
        ))
        blocks.append(("output_format", _expected_output_by_scope("fullstack", domain, stated_tech)))
        blocks.append((
            "quality_criteria",
            "- Validate streaming latency, groundedness against source documents, and out-of-scope refusal.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": "Converted subjective 'fast and smart' goals into measurable latency, grounding, guardrails, and evaluation criteria.",
        })

    elif domain == "enterprise_system":
        is_hospital = "hospital" in lower or "clinic" in lower
        role_hint = "User roles & permissions (e.g., Admin, Doctor, Receptionist, Patient): [USER_ROLES_AND_PERMISSIONS]" if is_hospital else "User roles & permissions: [USER_ROLES_AND_PERMISSIONS]"
        blocks.append(("context", role_hint))
        blocks.append(("requirements", "- Core modules & workflows: [CORE_SYSTEM_MODULES]"))
        stack_str = ", ".join(stated_tech) if stated_tech else "Java Spring Boot"
        blocks.append((
            "technical_specs",
            f"- Backend Stack: {stack_str} (preserved from prompt)\n"
            "- Database Engine: [DATABASE_ENGINE]\n"
            "- API & Client Scope: [API_AND_FRONTEND_SCOPE]",
        ))
        privacy_line = (
            "- Enforce role-based access control (RBAC), DTO validation, centralized exception handling, audit logging, and strict patient/PII privacy."
            if is_hospital
            else "- Enforce role-based access control (RBAC), input validation, centralized exception handling, and audit logging."
        )
        blocks.append((
            "constraints",
            f"{privacy_line}\n"
            "- Do not fabricate compliance certifications or production credentials.",
        ))
        blocks.append(("output_format", _expected_output_by_scope("fullstack", domain, stated_tech)))
        test_hint = "JUnit 5 and Mockito" if "Java" in stated_tech or "Spring Boot" in stated_tech else "automated unit and integration tests"
        blocks.append((
            "quality_criteria",
            f"- Include {test_hint} covering validation errors, unauthorized access (401/403), and core workflows.",
        ))
        changes.append({
            "type": "domain_tailoring",
            "description": f"Preserved {stack_str} and structured RBAC, domain modules, database, privacy safeguards, and {test_hint} validation.",
        })


def improve_prompt_rule_based(
    prompt: str,
    category: str = "general",
    orig_eval: Dict[str, Any] = None,
    target_model: str = "general",
) -> Dict[str, Any]:
    """
    Intelligent, deterministic prompt improvement engine.
    Adapts missing-info detection, minimal explained placeholders, and proportional structure to the prompt's actual intent.
    """
    if orig_eval is None:
        orig_eval = evaluate_prompt(prompt, category=category, target_model=target_model)

    normalized_task = normalize_task_text(prompt)
    lower = prompt.strip().lower()
    domain = orig_eval.get("detected_intent") or detect_domain(prompt, category)
    stated_tech = extract_stated_technologies(prompt)
    deliverable_scope = detect_deliverable_scope(prompt, stated_tech)
    conflicts = orig_eval.get("conflicts", [])

    changes: List[Dict[str, str]] = []
    blocks: List[Tuple[str, str]] = []

    specialized_domains = {
        "business_website",
        "restaurant_website",
        "ecommerce_website",
        "portfolio_website",
        "startup_landing_page",
        "service_website",
        "ai_chatbot",
        "enterprise_system",
    }

    if domain in specialized_domains and target_model != "image":
        _add_specialized_domain_blocks(
            domain=domain,
            prompt=prompt,
            lower=lower,
            stated_tech=stated_tech,
            deliverable_scope=deliverable_scope,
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

        blocks.append(("task", normalized_task))

        clarity_missed_ids = [s["id"] for s in clarity_res["missed"]]
        if "dangling_reference" in clarity_missed_ids:
            blocks.append(("input", "[PASTE_THE_TEXT_OR_CODE_HERE]"))
            changes.append({
                "type": "added_placeholder",
                "description": "Added [PASTE_THE_TEXT_OR_CODE_HERE] so 'it'/'this' has explicit input material.",
            })

        if ctx_res["score"] < 70 and target_model != "image":
            blocks.append(("context", "[PROJECT_BACKGROUND_AND_GOAL]"))
            changes.append({
                "type": "added_placeholder",
                "description": "Added [PROJECT_BACKGROUND_AND_GOAL] to clarify purpose.",
            })

        has_audience = "audience_stated" in [s["id"] for s in spec_res["matched"]]
        if not has_audience and not is_image_mode:
            blocks.append(("target_audience", "[INTENDED_AUDIENCE]"))
            changes.append({
                "type": "added_placeholder",
                "description": "Added [INTENDED_AUDIENCE] so tone and depth match the reader.",
            })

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
