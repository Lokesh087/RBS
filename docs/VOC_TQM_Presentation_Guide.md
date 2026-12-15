# Voice of Customer and Stakeholder Quality — Presentation Guide

This guide accompanies the expanded presentation with speaker notes, definitions, diagrams, and chart instructions. It describes the TQM design implemented in the restaurant billing system. It does not claim that the example measurements are real operating results.

## 1. What VOC means in this project

Voice of Customer (VOC) is the structured collection and use of customer needs, expectations, complaints, and experience feedback. It is more than a rating form: the signal must be connected to an order or process, classified, assigned, acted on, checked, and communicated back where practical.

For a restaurant, the direct customer is the guest who orders or consumes the food. Capture feedback from dine-in, takeaway, and delivery guests; first-time and repeat guests; and guests with accessibility, dietary, or service-recovery needs. Avoid collecting personal details that are not needed to resolve the issue or analyze experience.

TQM also benefits from related stakeholder voices. Staff and suppliers are not technically the end customer, so present their input as **Voice of Employee (VOE)** and **Voice of Supplier (VOS)**. Those voices reveal process barriers that can cause customer defects. Management and the system developer provide governance and technical quality signals. Together, they create a stakeholder quality system around the customer outcome.

### Recommended stakeholder set and access

| Stakeholder | Why their voice matters | Portal or feature | TQM responsibility |
|---|---|---|---|
| System administrator | Maintains who can access each role and keeps accounts current | Admin-only Login Accounts screen in web and desktop | Provision named access, assign least privilege, reset passwords, disable leavers, and audit account changes |
| Customer / guest | Experiences taste, temperature, accuracy, wait, service, and billing | Customer login; place and view own orders; submit order-linked feedback after billing | Describe needs and failures; optionally confirm service recovery |
| Waiter / front of house | Sees request clarity, order hand-offs, service recovery, and guest requests | Role-restricted order creation and menu viewing | Capture requests correctly; identify hand-off failure modes |
| Counter / cashier | Sees queues, payment friction, invoice correction, and price disputes | Order and billing workflow; bill history | Prevent and record billing defects; retain correction evidence |
| Chef / kitchen | Sees preparation variation, availability constraints, rework, and ticket clarity | Kitchen inventory and assigned kitchen workflow | Follow standard work; report defects and constraints promptly |
| Manager | Sees cross-functional patterns and owns day-to-day follow-up | Quality dashboard, VOC review, supplier review, CAPA ownership | Triage, assign owners/due dates, coordinate recovery, verify action |
| Owner / leadership | Owns policy, resources, objectives, and management review | Quality and operational reports, quality goals, settings | Set measurable goals and resources; review risks and effectiveness |
| Supplier / partner | Experiences ordering, delivery coordination, receiving, and payment communication | Supplier login; submit and view own partnership feedback | Raise friction and improvement suggestions; agree process changes |
| Developer / system support | Sees validation gaps, system usability problems, data defects, and release risk | Defect tracker, technical administration, audit trail | Correct software causes, test changes, and preserve traceable releases |

**Scope note:** Supplier feedback measures the restaurant-supplier process. It does not replace supplier performance records, incoming-goods inspection, allergen controls, or food-safety checks. A supplier may report that receiving communication is poor while the receiving inspection independently finds that a delivery meets specification; these are separate facts.

## 2. Role based login design

The shared login window accepts an assigned username and password; it does not show role shortcuts or demo passwords. After authentication, each user lands in a suitable workspace. Server-side permission checks protect routes; hiding a navigation link by itself is not security. Customer and supplier sessions are restricted to records linked to their own account. Manager access is operational and quality focused; it should not include developer logs or privileged technical administration. Owner and developer responsibilities are separate.

| Role | Landing page and core features | Quality goal it supports | Access boundary |
|---|---|---|---|
| Customer | Customer portal; order from available menu; see own order status, items, bill link/status, feedback history | Collect direct, order-linked VOC at a useful moment | No internal dashboard, other customers' orders, staff records, supplier comments, or CAPA controls |
| Supplier | Supplier portal; rate restaurant process by topic; leave a note; view own response status | Improve the partnership process that enables reliable service | No customer data, internal performance dashboard, other suppliers' reports, or staff functions |
| Waiter | Create/view service orders and view menu | Improve order completeness and front-of-house hand-offs | No customer administration, internal quality reports, or system settings |
| Counter | Order and billing workflow, invoice history | Improve first-time billing accuracy and service time | No customer administration, CAPA review, or system settings |
| Chef | Kitchen inventory and kitchen work | Reduce availability-related disruption and preparation rework | No billing, guest data administration, supplier review, or system settings |
| Manager | Operational workflows, quality dashboard, customer records, supplier feedback review, CAPA follow-up | Turn signals into coordinated improvement and service recovery | No developer-only logs; owner/developer retain privileged settings as configured |
| Owner | Management review, quality goals, settings, reports, backup/restore | Set direction, fund improvements, and review the quality system | No developer-only technical log access |
| Developer | Technical support, defect analysis, error logs, administration | Reduce software-caused defects and protect data integrity | Full technical access; actions should remain auditable |

Seed accounts are for a classroom/demo environment. The login page does not publish their credentials, and the database stores password hashes rather than clear-text passwords. The `admin` login is migrated to a distinct `admin` role; it can create an individual login, assign a role, reset a temporary password, and disable access. Role/access/password changes revoke web sessions immediately and desktop sessions on their next access check. The system protects the last active administrator and prevents the signed-in administrator from disabling their own access. Before public or production use, replace seed credentials with named accounts and add account recovery and controlled user provisioning.

## 3. Suggested capture questions

### Customer survey (keep it short)

Ask after the bill or service completion, and let the customer skip. Use a consistent 1–5 scale with a clear label at both ends.

1. Overall, how satisfied were you with this visit/order?
2. Was your order correct?
3. Was the bill accurate and easy to understand?
4. How would you rate the service speed?
5. If something needs attention, which area was it: food, order accuracy, wait, service, billing, cleanliness, accessibility, or other?
6. What is one thing we could improve? (Optional free text.)

Store the order link, submission time, ratings, category, and optional comment. Do not treat a missing response as a positive response. Report the number of responses next to averages, and distinguish public/anonymous feedback from authenticated customer feedback.

### Staff issue capture

Record date/time, shift, process step, item/order reference where appropriate, defect category, impact, immediate containment, reporter, and whether a customer recovery is needed. Keep the description factual and avoid blame. A defect record should allow a manager to see whether a trend is isolated or recurring.

### Supplier feedback

Ask the partner to choose a process topic (order information, delivery coordination, receiving process, payment communication, other), give a 1–5 partnership rating, and describe one concrete example. Internally record response owner, status, response note, and review date. Keep ratings separate from incoming-goods acceptance records.

## 4. CTQ tree and metric definitions

CTQ means Critical to Quality: a measurable characteristic that must be controlled to meet an important need. The CTQ tree in the presentation uses a broad guest need, “a reliable meal experience,” and breaks it into practical drivers.

| Need / driver | Operational definition | Data source | Cautions |
|---|---|---|---|
| Correct order | Correct order lines ÷ total order lines checked × 100 | Order audit, corrected tickets, customer feedback | Define how modifications/substitutions count; sample across shifts |
| Timely service | Minutes from order acceptance to ready/served; show median and 90th percentile | Order timestamps or a timed observation sample | The app may not capture the true ready/served time yet; do not infer from bill time |
| Accurate bill | Bills correct first time ÷ bills checked × 100; show corrections separately | Bills, adjustment/refund record, sampled bill-to-order audit | Do not combine unrelated discounts or voids without a rule |
| Safe, consistent food | Completion of required receiving, temperature, recipe, and preparation checks | Food-safety logs and kitchen standard work | These controls require their own operational fields and review; customer ratings cannot prove food safety |
| Customer satisfaction | Mean and distribution of overall rating on 1–5 scale; include n | Customer feedback records | Report response rate if invitations are counted; low response can bias the mean |
| Supplier process experience | Rating distribution and themes by partnership topic | Supplier feedback records | Partner-reported process perception, not a delivery quality score |
| CAPA effectiveness | Corrective actions verified by due date ÷ actions due; show overdue/open count | CAPA/bug tracker with evidence and timestamps | A status marked “Fixed” is not evidence that a change worked |

Targets should follow a measured baseline, risk assessment, and discussion with people doing the work. The deck deliberately does not claim numeric targets have been achieved. A project can state a proposed target only if it is visibly labeled as proposed and approved by the accountable owner.

## 5. Diagrams to use in the deck

### Closed-loop VOC

```mermaid
flowchart LR
    A[Listen: guest, staff, supplier, system] --> B[Record: who, when, process, rating, category]
    B --> C[Triage: safety, impact, recurrence, priority]
    C --> D[Analyze: Pareto + root cause]
    D --> E[Act: owner, due date, corrective and preventive action]
    E --> F[Verify: measure after change and check side effects]
    F --> G[Respond: explain outcome to stakeholder]
    G --> A
```

Use this diagram to explain that a survey is only the listening step. The improvement loop is complete only when a change has been checked and the stakeholder can see a response where possible.

### CTQ tree

```mermaid
flowchart LR
    N[Guest need: reliable meal experience]
    N --> A[Correct order]
    N --> B[Timely service]
    N --> C[Accurate bill]
    N --> D[Safe, consistent food]
    A --> A1[Correct lines / lines audited]
    B --> B1[Order-to-ready minutes: median + P90]
    C --> C1[First-time-correct bills / bills checked]
    D --> D1[Documented receiving + temperature + recipe checks]
```

### SIPOC boundary

```mermaid
flowchart LR
    S[Suppliers: food partners, guest, teams] --> I[Inputs: ingredients, menu, order, capacity]
    I --> P[Capture → confirm → prepare → check → serve → bill]
    P --> O[Correct meal, accurate bill, status, VOC record]
    O --> C[Guest, staff, manager, owner, supplier partner]
```

The SIPOC describes a boundary, not every task. Use separate detailed process maps when analyzing a failure at a hand-off.

### PDCA cycle

```mermaid
flowchart LR
    P[PLAN: define gap, baseline, cause, owner, test] --> D[DO: try the change at controlled scope]
    D --> C[CHECK: compare measure and feedback]
    C --> A[ACT: standardize, revise, or reverse]
    A --> P
```

## 6. Chart instructions and data rules

### VOC Pareto chart

Use a horizontal or vertical bar chart sorted from most frequent to least frequent issue category. Include the date range, total reports (`n`), and source (customer, staff, supplier). For a full Pareto, add cumulative percentage as a line on a right-side 0–100% axis. The example chart in the deck is synthetic teaching data (18, 12, 8, 5, 3 reports) and must be replaced before presenting project performance.

Do not apply the 80/20 rule as a promise that the top categories will always account for 80% of issues. Use it as a prioritization lens. Read comments, verify categories, and investigate root causes before selecting an action.

### Time-series run chart

Plot weekly customer accuracy or median order-to-ready time against a clearly defined date/week. Keep a stable definition and show the number of observations. Mark policy or process changes so a reader can interpret timing. Do not use trend arrows or percent changes until the comparison has a valid baseline and enough observations.

### KPI scorecard

Show each measure with its definition, unit, data source, sample size, review frequency, owner, baseline, proposed goal (if approved), and current status. A red/amber/green color without a rule or underlying count is not enough evidence. Show both the measure and the count of cases when possible.

### Supplier voice chart

Display response count and rating distribution by topic or supplier, not just an average. Add a clear note that the chart reflects supplier-reported process experience. Do not rank food safety or product conformity using this survey.

## 7. CAPA and service recovery explanation

When a serious or repeated issue is identified, first contain immediate customer impact (for example, correct the order or bill, replace an item, or escalate a food-safety concern through the approved process). Then:

1. Define the problem with evidence and scope.
2. Identify the process step and likely cause; use a fishbone or 5 Whys where useful.
3. Assign an owner and due date.
4. Record the correction and the action that prevents recurrence.
5. Select a verification measure before implementation.
6. Review post-change evidence and side effects.
7. Close only when verification is recorded; otherwise revise or reopen.
8. Tell the customer/supplier what was done where contact and policy allow.

Correcting one order is immediate containment. Changing a standard, training, validation, layout, or supplier coordination process can address recurrence. Keep those purposes distinct in the CAPA record.

## 8. Presenter notes for the original 12 slides

1. **Voice of Customer & Stakeholder Quality:** Frame the presentation as a practical operating model for a restaurant, not a claim of certification or achieved performance.
2. **Who should have a voice?** Explain direct customer VOC plus staff and supplier voices that expose process barriers. Supplier process feedback is separate from food inspection.
3. **Login roles and responsibilities:** Walk through role needs and least-privilege access. Explain that the manager owns cross-functional follow-up while process owners do corrective work.
4. **VOC capture and response flow:** Emphasize traceability and closure evidence. A rating without a follow-up process does not improve quality.
5. **CTQ tree:** Show how “good service” becomes measurable order accuracy, time, billing accuracy, and controlled food checks. State that a baseline is needed before setting a numeric target.
6. **SIPOC:** Establish the order-to-feedback boundary and the quality checks at hand-offs.
7. **PDCA:** Explain how a team learns whether a change worked and what to do if it did not.
8. **Responsibility matrix:** Explain R/A/C/I and give each action one accountable owner.
9. **Pareto:** State out loud that the plotted values are synthetic. Demonstrate sorting and prioritization, then say project data must replace them.
10. **VOC scorecard:** Define each KPI before discussing targets; show sample size and data period with the result.
11. **Rollout:** Pilot, baseline, improve, then standardize. Keep demo data separate from live observations.
12. **Presentation storyline:** Close with the evidence still needed: real baseline, resolved causes, verified actions, and stakeholder response.

### Notes for the detailed project slides

13. **Project scope and system layers:** Explain the two interfaces and shared data/business rules. Mention mirrored folders as implementation copies, not separate quality systems.
14. **Order-to-feedback service journey:** Walk across hand-offs and identify where a defect can originate. Do not treat billing time as service-ready time.
15. **Customer and guest responsibilities:** Describe a short, optional, order-linked survey and explain the account privacy boundary.
16. **Waiter and front-of-house responsibilities:** Emphasize accurate capture, clarification of modifications, and fast escalation of unclear requests.
17. **Counter and cashier responsibilities:** Demonstrate order confirmation and itemized bill review. Define correction and audit records before publishing a bill-accuracy KPI.
18. **Chef and kitchen responsibilities:** Explain standard work and early reporting of availability constraints. Food safety checks need their own controlled records.
19. **Manager responsibilities:** The manager coordinates triage and verification. A manager's quality view does not imply access to developer logs or technical administration.
20. **Owner and leadership responsibilities:** Leadership sets policy and objectives, allocates resources, and reviews system effectiveness. Goals follow a baseline.
21. **Supplier and partner responsibilities:** Use supplier feedback to improve the partnership process; do not substitute it for product inspection or food-safety records.
22. **Developer and system support responsibilities:** Show how validation and transaction controls prevent software-caused defects. Describe technical logs as restricted operational evidence.
23. **Role permissions and decision boundaries:** The role design uses least privilege. A user sees the screens and records required for their work, while the project presentation can explain all roles for governance learning.
24. **TQM information and control model:** Trace one signal from capture to learning, keeping source categories separate and preserving an owner and verification evidence.
25. **KPI definitions and evidence rules:** Explain denominator, sampling, timestamp meaning, and response count before discussing any result or target.
26. **FMEA example:** This is an illustrative failure-mode discussion, not a scored risk analysis. Replace it with a cross-functional severity/occurrence/detection assessment if formal prioritization is needed.
27–28. **Defects fixed and billing integrity:** Explain each root cause and preventive control. The GST settings issue concerned application behavior, not a tax-law conclusion.
29. **Test strategy and audit evidence:** State the dated 222-pass suite result. Clarify that automated tests do not prove real service improvement and that manual acceptance remains a rollout activity.
30. **Project limitations and next evidence:** Close with the unmeasured process facts, privacy/security tasks, baseline, and pilot needed before performance claims are made.
31. **System administrator and account lifecycle:** Explain that account admin is a separate role from developer and manager. Demonstrate account creation, role assignment, password reset, disable/reactivate, linked-record selection, and the safeguards that preserve at least one administrator.

## 9. Data quality and governance checklist

- Use stable categories and a short definition for each.
- Keep one issue per record where possible; preserve the original comment for context.
- Record source, timestamp, process/order reference, and action status.
- Separate sample/demo defects from real defects in every query and chart.
- Do not mix customer feedback, supplier feedback, staff issues, and software defects into one unlabeled score.
- Limit customer and supplier access to their own linked records.
- Set retention and access rules for free-text comments because they may contain personal information.
- Review missing data, duplicates, unusual rating patterns, and response volume before interpreting trends.
- Track invitations if response rate is needed; the denominator cannot be guessed from submitted surveys.
- Keep actions auditable: owner, due date, cause, action, verification, and closure time.

## 10. Recommended next implementation steps

1. Replace the demo customer and supplier names/accounts with controlled, named accounts for the intended audience.
2. Add role-specific dashboards for waiter, counter, and chef only when the underlying event data exists (service timestamps, billing corrections, kitchen checks).
3. Replace seed accounts with named user provisioning and account recovery before any deployment beyond a local demonstration. Password hashes are stored in the database.
4. Add customer notification/invitation tracking if response rate is a required KPI.
5. Add CAPA owner, due date, evidence attachment, and follow-up result fields if the project needs auditable corrective action beyond the defect tracker.
6. Collect a dated baseline, verify data quality, approve practical targets, and then use real charts in the final presentation.

## 11. Project implementation details

The project has two user interfaces over a Python application: a Flask web interface in `app/` and a CustomTkinter desktop interface in `gui/`. Shared business logic lives in `modules/`; SQLite tables and initialization are in `database/`; TQM analysis and feedback logic live in `quality/` and `reports/`. The `frontend/` and `backend/` folders contain mirrored project copies and should be kept aligned when files are changed. Automated checks use pytest under `tests/` and `backend/tests/`.

The main user workflows are login and role routing; admin account provisioning; menu and order handling; billing and invoice history; customer order/feedback; supplier feedback and internal review; inventory; defect/CAPA tracking; quality reports; and administration. The customer and supplier portals are scoped to their linked records. Operational records should provide the process evidence for quality review; charts must not imply that a software screen alone proves food quality or service performance.

## 12. Defects corrected and regression result

The latest audit found and corrected these code defects:

- Login accepted protocol-relative paths such as `//example.test` as local redirects. Redirect validation now rejects external/protocol-relative targets and backslash variants.
- Order creation accepted a client-submitted unit price. The server now reads the menu price and checks item availability.
- Billed/closed orders could still be edited through some item operations. Mutations and deletion now require an open, unbilled order.
- Item removal did not always confirm that the item belonged to the order in the URL. Both identifiers are now checked together.
- Duplicate bill submission could recalculate a bill, and bill calculation/closure were not one atomic operation. Billing now serializes the operation, preserves an existing bill, and closes the order in the same transaction.
- GST configuration on the settings screen was ignored by billing. Billing now uses the enabled flag and saved rate, with validation and a safe default for invalid settings.
- Supplier follow-up returned success when the target feedback record did not exist. The route now returns a not-found result.
- Seeded passwords were stored and queried in plain text. Seed users now receive password hashes, and database initialization upgrades legacy plaintext credentials in place.

Regression command: `python -m pytest -q`. On 15 December 2026, the complete root and mirrored-backend suite completed with **222 passed**. This confirms the tested code paths; it does not measure live customer outcomes or replace manual acceptance of each desktop/web role flow.

## 13. System administrator account controls

The system administrator is now distinct from the developer. The seeded `admin` account upgrades to the `admin` role during database initialization. It has application-wide operational/technical access plus the user-management capability. The developer retains technical support and logs but cannot provision or disable accounts. Managers can coordinate operational quality work but cannot open the account-management screen.

The account screen supports creating logins across all nine roles, linking customer/supplier roles to the correct records, changing names and roles, disabling/reactivating access, and setting a temporary password. Passwords are stored as hashes and never rendered back to the page. Account-management POST requests require a session CSRF token. A role/status/password change increments the account session version; the web app checks account state on each protected request, and the desktop client polls for changes. At least one active administrator must remain, and an administrator cannot disable or demote their own access.

For a real deployment, use one named account per person, communicate temporary passwords privately, and add a first-login password change, account recovery, stronger MFA, retention rules for audit logs, and a formal joiner/mover/leaver review. Never use a shared administrator login for routine counter, kitchen, or service work.

