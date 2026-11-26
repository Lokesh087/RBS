# SIPOC — Process Analysis
# Restaurant Billing System | TQM Project Q09

## Purpose
Map the **end-to-end process** from supplier inputs to customer outputs to understand quality boundaries.

---

## SIPOC Table

| **SUPPLIER** | **INPUT** | **PROCESS** | **OUTPUT** | **CUSTOMER** |
|:---:|:---:|:---:|:---:|:---:|
| Kitchen Staff | Raw ingredient list | Chef updates kitchen inventory | Real-time stock levels | Kitchen Manager |
| Waiter | Table order (items + qty) | System validates & creates order | Saved order record | Counter Staff |
| Menu DB | Available food items | Display filtered menu | Menu listing | Waiter / Counter |
| Counter Staff | Order ID | Calculate bill + GST | Invoice (PDF/print) | Customer |
| Developer | Bug report | Bug tracked, root-caused, fixed | Bug resolved + test added | All system users |
| System | All user inputs | Input validation (Poka-Yoke) | Valid data / error message | Database |
| Flask Routes | HTTP requests | Route processing + RBAC check | HTML response | Browser |
| error_logger | Runtime exceptions | Log to DB + file | Error record | Developer / Admin |

---

## Process Steps Detail

```
SUPPLIER        INPUT              PROCESS                   OUTPUT           CUSTOMER
─────────       ─────────────      ────────────────────      ───────────      ────────────
Waiter    →   [Order details]  → 1. Create order             Order #ID   →   Counter Staff
                               → 2. Add items (validated)
                               → 3. Set quantities

Counter   →   [Order #ID]      → 4. Open billing page        Calculated  →   Customer
                               → 5. Auto-calculate GST        Invoice
                               → 6. Generate & save bill

Chef      →   [Usage qty]      → 7. Mark items used          Updated     →   Manager
                               → 8. Check vs threshold        stock level

Developer →   [Bug report]     → 9. Log in bug tracker       Fixed code  →   All users
                               → 10. PDCA: fix + test        + test proof
                               → 11. Close bug
```

---

## Quality Boundaries (CTQ from SIPOC)

| Step | Quality Requirement | Measurement | Q09 Control |
|------|--------------------|-----------|----|
| 2 | Items must be valid | qty > 0, item exists | F1 validator |
| 5 | GST must be exact 5% | ± ₹0 tolerance | F3 test |
| 6 | Bill must not be empty | items count > 0 | F1+F2 guard |
| 8 | Stock must not go negative | qty ≥ 0 always | F1 validator |
| 11 | All bugs must be logged | Bug count tracked | F4 tracker |
