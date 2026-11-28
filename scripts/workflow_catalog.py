"""Worked launch process; groups run in order, tasks within a group may run in parallel."""

WORKFLOW = {
    "title": "Launch a B2B product.",
    "scenario": "An AI-assisted onboarding workspace, from an untested idea to a controlled private beta.",
    "brief": (
        "Launch a private beta of an AI-assisted onboarding workspace for small B2B teams. "
        "The intended outcome is less time to first successful setup, not more announcement reach. "
        "Use synthetic data until data handling is approved. The segment, baseline, target, "
        "budget, technical constraints, pilot accounts, and dates still need confirmation."
    ),
    "fit": "Best when a product launch crosses product, engineering, marketing, and customer delivery. Start with evidence, narrow the bet, then widen only after a controlled pilot.",
    "avoid": "For a small bug fix or release-note-only change, skip this full process. Use implementation-planning, test-driven-development, and completion-verification directly.",
    "phases": [
        {
            "id": "discover", "title": "Discover", "goal": "Prove the problem before funding the solution.",
            "input": "The idea, a target segment, existing workarounds, and real interview or usage evidence.",
            "output": "An evidence-backed build / stop / next-test decision.",
            "gate": "The product owner names the riskiest assumption and a failing threshold before testing. No evidence means another test, not permission to build.",
            "works": "Past behavior and workarounds beat hypothetical enthusiasm. Keep findings traceable to evidence.",
            "pitfall": "Do not ask whether people like your proposed product and treat politeness as demand.",
            "groups": [
                {"title": "Gather the evidence", "tasks": [
                    {"skill": "marketing:customer-research", "mission": "Recruit the right segment and synthesize what people actually did.", "deliverable": "A research brief, interview plan, and findings separated into said / did / inferred."}
                ]},
                {"title": "Make the first decision", "tasks": [
                    {"skill": "product:product-discovery", "mission": "Identify the assumption that would sink the idea and design its cheapest useful test.", "deliverable": "An assumption log, a predefined failure threshold, and a build / stop / next-test recommendation."}
                ]},
            ],
        },
        {
            "id": "design", "title": "Shape the bet", "goal": "Turn evidence into a bounded, defensible design.",
            "input": "The approved discovery decision and its evidence; confirmed constraints and an explicit out-of-scope list.",
            "output": "A scoped specification, architecture decision, cost model, and resolved design-review findings.",
            "gate": "The product owner approves scope and measurable acceptance criteria. Security and legal-risk blockers are resolved or escalated to executive authority; builders cannot waive them. Material legal questions need qualified counsel.",
            "works": "Agree the success measure before building. Review the data flow while changing it is still cheap.",
            "pitfall": "A beautiful diagram with no quantified constraints, cost model, or data inventory is not an approved design.",
            "groups": [
                {"title": "Specify the outcome", "tasks": [
                    {"skill": "product:product-requirements", "mission": "Describe user-visible behavior, exclusions, edge states, and testable acceptance criteria.", "deliverable": "A PRD with a baseline, target, owner, exclusions, and unresolved questions."}
                ]},
                {"title": "Design the system and measurement in parallel", "tasks": [
                    {"skill": "technology:solution-architecture", "mission": "Compare viable architectures against the PRD and draw the actual data flow.", "deliverable": "An architecture decision record, data-flow diagram, and operating-cost assumptions."},
                    {"skill": "data-analytics:business-intelligence", "mission": "Define adoption and time-to-value metrics before implementation and propose minimal telemetry.", "deliverable": "Metric definitions, a baseline plan, required events, and measurement guardrails for the PRD."},
                ]},
                {"title": "Review the same design in parallel", "tasks": [
                    {"skill": "security:threat-modeling", "mission": "Review assets, trust boundaries, tenant isolation, and realistic threats before implementation.", "deliverable": "Prioritized threats, control owners, and explicit unresolved blockers."},
                    {"skill": "legal-risk:privacy-and-data-protection", "mission": "Assess collection, vendors, retention, transfers, and jurisdiction from the data map.", "deliverable": "A privacy assessment, required agreements, deletion obligations, and counsel escalations."},
                    {"skill": "finance:unit-economics", "mission": "Define the account or seat as the unit and include AI usage, hosting, support, and acquisition costs.", "deliverable": "A contribution-margin and payback model with assumptions labeled; no invented retention history."},
                ]},
            ],
        },
        {
            "id": "build", "title": "Build & prove", "goal": "Produce a tested implementation, not a claim of completion.",
            "input": "The approved specification, architecture, control requirements, cost constraints, and review resolutions.",
            "output": "A verified release candidate with command evidence and an independent security finding log.",
            "gate": "The engineering owner confirms the real project checks and acceptance tests pass on the current candidate. Independent security blockers are fixed and re-reviewed before exposure. Changed data flows or vendors return to Shape the bet for renewed privacy review.",
            "works": "Work in small verified increments. Give the reviewer the actual change and test evidence, not just the design.",
            "pitfall": "Do not weaken a failing test, review stale code, or call an unrun check a pass.",
            "groups": [
                {"title": "Make the work executable", "tasks": [
                    {"skill": "technology:implementation-planning", "mission": "Turn the approved design into bounded steps with exact proof commands and checkpoints.", "deliverable": "An executable implementation plan with file surfaces, dependencies, proof commands, and human checkpoints."}
                ]},
                {"title": "Implement against behavior", "tasks": [
                    {"skill": "technology:test-driven-development", "mission": "Execute the plan with red / green / refactor loops and boundary-focused tests.", "deliverable": "Working code, regression tests, and actual failing-then-passing command evidence."}
                ]},
                {"title": "Verify the complete request", "tasks": [
                    {"skill": "technology:completion-verification", "mission": "Run the real gates on the current tree and check the original acceptance criteria.", "deliverable": "A verification record with commands, outputs, remaining gaps, and the exact candidate revision."}
                ]},
                {"title": "Review independently", "tasks": [
                    {"skill": "security:security-architecture-review", "mission": "Review the actual candidate for authorization, tenant isolation, data handling, secrets, and dependencies.", "deliverable": "Read-only findings by severity, attack path, release-blocking status, and required fixes."}
                ]},
            ],
        },
        {
            "id": "launch", "title": "Launch safely", "goal": "Prepare the people before exposing the product.",
            "input": "The verified candidate, approved claims, data-handling decisions, target accounts, and agreed success measure.",
            "output": "A ready pilot, customer go-live plan, support briefing, and controlled rollout runbook.",
            "gate": "The launch owner confirms documentation, support and sales readiness, customer-side owners, first-run testing, and named rollback / abort criteria. Human approval precedes rollout or announcement.",
            "works": "Positioning and onboarding can proceed in parallel once the product and target segment are stable. Deployment and exposure are separate decisions.",
            "pitfall": "Do not announce before support can answer the obvious questions, or expose every account in the first rollout.",
            "groups": [
                {"title": "Prepare the promise and the experience in parallel", "tasks": [
                    {"skill": "marketing:positioning-and-messaging", "mission": "Define the buyer, alternative, differentiated value, and proof behind each claim.", "deliverable": "A tested one-liner, three evidence-backed pillars, objections, and explicit poor-fit segments."},
                    {"skill": "customer-experience:customer-onboarding-and-implementation", "mission": "Define what live means and get one customer team to first useful value.", "deliverable": "A go-live checklist, customer-side owner, task training, and deliberate support handover."},
                ]},
                {"title": "Set the readiness gate", "tasks": [
                    {"skill": "marketing:product-launch", "mission": "Right-size the launch tier, sequence internal readiness, and plan adoption follow-through.", "deliverable": "A launch-readiness plan, support and sales briefing, pilot audience, and post-launch adoption checkpoints."}
                ]},
                {"title": "Prepare and execute an approved rollout", "tasks": [
                    {"skill": "technology:release-and-deployment", "mission": "Separate deploy from exposure, promote the tested artifact, and define a small controlled rollout.", "deliverable": "A flag and rollout runbook, named abort thresholds, rollback procedure, and explicit approval checkpoint."}
                ]},
            ],
        },
        {
            "id": "learn", "title": "Learn & decide", "goal": "Measure customer value and decide the next bet.",
            "input": "Consented pilot usage, the pre-launch baseline and target, support contacts, and customer feedback.",
            "output": "An adoption review and a scale / change / stop decision feeding the next discovery cycle.",
            "gate": "The product owner compares cohorts against the agreed outcome and guardrails. Missing or untrustworthy data means uncertainty, not success. Changes return to Discover; scaling needs a new approval.",
            "works": "Combine behavior with feedback, normalize support themes per active account, and close the loop with customers.",
            "pitfall": "Impressions, an overall satisfaction score, or one loud account cannot prove the product worked.",
            "groups": [
                {"title": "Read behavior and feedback in parallel", "tasks": [
                    {"skill": "data-analytics:business-intelligence", "mission": "Define trusted adoption and time-to-value metrics that answer a specific decision.", "deliverable": "A cohort comparison, metric definitions, freshness checks, and an explicit recommendation."},
                    {"skill": "customer-experience:voice-of-customer", "mission": "Triangulate support, churn, and interviews; route recurring problems to named owners.", "deliverable": "Evidence-linked, normalized feedback themes, owners, and a customer follow-up plan."},
                ]},
                {"title": "Decide the next experiment", "tasks": [
                    {"skill": "product:product-discovery", "mission": "Revisit the original assumption using pilot evidence and choose the next bounded test.", "deliverable": "A scale / change / stop recommendation, remaining uncertainty, and the next discovery test."}
                ]},
            ],
        },
    ],
}


def validate_workflow(departments):
    catalog = {f"{d['slug']}:{s['name']}" for d in departments for s in d["skills"]}
    for phase in WORKFLOW["phases"]:
        for group in phase["groups"]:
            for task in group["tasks"]:
                if task["skill"] not in catalog:
                    raise ValueError(f"Workflow skill does not exist: {task['skill']}")
