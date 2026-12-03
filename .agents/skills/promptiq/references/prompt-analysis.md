# PromptIQ Prompt Analysis Workflow

Use this step-by-step procedure for `/promptiq analyze` or the analysis stage of any evaluation request.

## Step 1: Validate Input

- Confirm the prompt is non-empty after trimming and `<= 5000` characters.
- Check whether the prompt appears non-English (high non-ASCII ratio or multiple non-English stop words); if so, attach an English-calibration advisory notice.

## Step 2: Detect Domain Intent, Deliverable Scope & 3-Tier Missing Info

Identify the specific task domain (e.g., `business_website`, `restaurant_website`, `ecommerce_website`, `portfolio_website`, `startup_landing_page`, `service_website`, `ai_chatbot`, `enterprise_system`, or category fallback) and proportional deliverable scope (`planning`, `ui_ux`, `frontend`, `fullstack`, `testing_deploy`).

Distinguish three tiers:
1. **`critical_missing`:** Essential details needed before tailored execution (never assume an unspecified business type).
2. **`optional_missing`:** Nice-to-have details (brand colors, hosting) that should not block progress or create placeholder bloat.
3. **`recommended_features`:** Context-aware features PromptIQ can reasonably recommend (e.g., Restaurant: menu, reservations, location/hours; E-commerce: catalog, cart, checkout, order tracking; Portfolio: projects, skills, testimonials, contact; Service business: services, booking, pricing info, inquiries; Startup landing page: hero value prop, primary CTA, social proof, lead capture).

## Step 3: Detect Structural Conflicts

Scan for contradictory constraints before scoring Clarity (see `./evaluation-rules.md` Section 6):
- Opposing length (`short` vs `detailed`)
- Impossible numeric bounds (`under 50 words` vs `at least 500 words`)
- Opposing tone (`formal` vs `casual`)
- Opposing audience levels (`beginner` vs `advanced`)
- Opposing output formats (`json` vs `plain text only`, `bullet points` vs `no lists`)
- Direct inclusion/exclusion clash (`include X` vs `without X`)

Never resolve conflicts silently—record both pieces of evidence so the user can choose.

## Step 3: Score All 5 Parameters

Evaluate **Clarity**, **Specificity**, **Context**, **Constraints**, and **Output Format** independently (`0–100` each) and track both **matched** and **missed** signals.

## Step 4: Synthesize Strengths, Weaknesses & Recommendations

- **Strengths:** Up to 2 high-value matched signals per dimension that scored `>= 70`.
- **Weaknesses:** Highest-impact missed signal per dimension that scored `< 50`.
- **Actionable Recommendations:** Rank missed signals by `weight * points_lost` (with penalties weighted double for urgency), return top 4, plus 1 category-tailored tip if available:
  - `general`: Add a concrete example or number.
  - `coding`: Specify language & version; describe input/output; include error message or code; mention edge cases and tests.
  - `content_writing`: State audience, tone, word count, keywords, call to action.
  - `education`: State learner level, objective, duration, include examples and a short quiz/check.
  - `research`: Define research question, time frame, geography, source types, citation style.
  - `image_generation`: Add subject, style, lighting, composition, color palette, aspect ratio, negative prompt.

## Step 5: Generate Target AI Notices

Check the Target AI rules in `./evaluation-rules.md` Section 7 and surface any relevant structural advice without changing the numeric score.
