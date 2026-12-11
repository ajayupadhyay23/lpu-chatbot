# MISSING DATA & SAMPLE VALUE DISCLOSURE
**Lovely Professional University (LPU) Helpdesk 3D – Admissions & Enquiry System**

> **Note for Evaluators and Viva:**
> This project operates on a declarative symbolic knowledge base. While key information (such as B.Tech CSE fee structure, LPUNEST details, major scholarship brackets, and campus landmarks) aligns with standard public LPU admissions disclosures, certain operational numbers, specific hostel fee updates, exact room vacancy numbers, and internal contact extensions are flagged with `"_sample": true` in `data/knowledge_base.json` and `data/faq.json`.
>
> All sample values can be modified in real-time in `data/knowledge_base.json` and `data/faq.json` without recompilation or ML retraining.

---

## 1. Flagged Sample Fields in Knowledge Base (`data/knowledge_base.json`)

| Domain | Field | Sample Value | Official Source to Verify |
| :--- | :--- | :--- | :--- |
| **Admission Deadlines** | `phase_1_deadline`, `phase_2_deadline` | 31 May 2026, 30 June 2026 | [lpu.in/admission](https://www.lpu.in) |
| **Transport** | `annual_bus_fee` | ₹34,000 to ₹48,000 depending on route distance | LPU Division of Student Welfare |
| **Refund Policy** | `registration_deduction` | ₹1,000 processing fee before session start | UGC Guidelines & LPU Refund Policy |
| **Hostel Fees** | `electricity_allowance_units` | 150 units/month per room | LPU Residential Services Division |
| **Attendance Rules** | `mandatory_threshold` | 75% minimum aggregate (65% on medical approval) | LPU Academic Regulation Handbook |
| **Lateral Entry** | `seats_btech_le` | 10% supernumerary seats | AICTE / LPU Regulations |
| **International Students** | `visa_frro_support_fee` | Included in international administrative charge | LPU International Affairs Division |

---

## 2. Dynamic Update Guide
To substitute any sample figure with live university figures:
1. Open `data/knowledge_base.json` or `data/faq.json`.
2. Locate the key or FAQ entry.
3. Replace the value and change `"_sample": true` to `"_sample": false`.
4. Refresh your browser or call `/chat`; updates apply immediately.
