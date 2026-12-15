# SIPOC — Restaurant Order, Billing, and Improvement Processes
# Restaurant Billing System | TQM Goal Q09

SIPOC defines the process boundary and its customers. The system's quality scope includes the restaurant guest and staff who use the order and billing workflows, plus the software defect-improvement loop.

## Guest order and billing process

| Supplier | Input | Process | Output | Customer |
|---|---|---|---|---|
| Guest | Order and optional contact details | Waiter records order; system validates menu item and quantity | Saved order | Guest, waiter, counter staff |
| Menu manager | Menu items, prices, availability | System displays available items and stores order-time prices | Menu and priced order lines | Guest, waiter, billing staff |
| Counter staff / billing rules | Completed order, applicable tax settings | System calculates, saves, and prints bill | Itemized invoice | Guest, owner, accounting staff |
| Guest | Experience of food, order, billing, and service | Guest may submit one post-bill feedback response | Ratings, issue category, optional comment | Restaurant manager and improvement team |
| Chef / stock process | Ingredient receipt and usage quantities | Staff records stock and monitors minimum level | Current stock and low-stock signal | Kitchen and restaurant manager |

## Software quality-improvement process

| Supplier | Input | Process | Output | Customer |
|---|---|---|---|---|
| Guest or staff member | Defect report, impact, reproduction details | Register defect, assign owner, investigate cause | Traceable defect and owner | Restaurant users and development team |
| Development team | Root cause and evidence | Correct defect, prevent recurrence, verify fix | Corrective-action record and release evidence | Restaurant users |
| Quality reviewer | Defect, feedback, and error trends | Pareto review, FMEA update, and PDCA review | Prioritized improvement action | Guests, staff, and project owner |

## Quality checks at process boundaries

| Process step | Requirement | Measure | Control / evidence |
|---|---|---|---|
| Order entry | Selected item exists and quantity is positive | Invalid order lines reaching storage | Application validation and database constraints |
| Bill generation | Bill matches order lines and configured tax | Audited bill error rate | Billing calculation and calculation tests; operational audit still needs a baseline |
| Guest feedback | One valid response per completed bill | Response count and response rate against billed orders | `customer_feedback` record with rating checks and unique order reference |
| Defect closure | Root cause, correction, prevention, and verification recorded | Complete corrective-action coverage | Closure guard and status history |
| Improvement review | Actions are based on observed data | Trend by defined period and denominator | Exclude seeded examples from project defect analytics |
