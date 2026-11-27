# Tata Data Visualisation — Task 4: Video Presentation Script (~5 minutes)

**Audience:** CEO and CMO of the London-based online retail store.
**Task requirement (verified from Forage task description):** develop a script and record a video presenting findings based on the four questions they asked (Task 1) and the visuals created in Task 3. Speak about the entire process, including the initial data load and clean-up, so leaders know due diligence was done. Focus on the information most important to them — not just a read-out of the visuals. Video approximately 5 minutes. Record in the browser or upload a video from your device. The script itself is NOT submitted.
**Visuals to show on screen while speaking:** `data-visuals.xlsx` tabs Q1–Q4 (in `~/workspace/forage-tata-viz/`).
**All numbers below are real, from the cleaned dataset** — see `task3-findings.md` and `dataset_findings.md`. Nothing invented.

---

## The script (~680 words, ~5 min at a normal speaking pace)

**[0:00–0:30 — Introduction, show title / Q1 chart]**
"Good afternoon. I'm Abhi Yadav, data intern at Tata iQ, and today I'll present what the store's own transaction data says about revenue, customers, and where to grow next. I worked with the Online Retail dataset — 541,909 transactions from December 2010 to December 2011, covering 38 countries — and built four visuals around the eight questions you asked in Task 1: four from the CEO, four from the CMO."

**[0:30–1:10 — Process and due diligence, show cleaning summary]**
"First, the process, so you know these numbers are trustworthy. I cleaned the data before analysing anything: I removed cancelled and returned lines, where quantity was below one, and price adjustments, where unit price was below zero. That took the dataset from 541,909 rows to 531,283 rows. Total revenue on the cleaned data is £10.67 million. Two caveats I want to flag honestly: December 2011 is only nine days of data, so it is not a full month, and a quarter of transactions — 25.11% — have no Customer ID, so customer-level figures exclude those sales. I kept those limits visible on the charts rather than hiding them."

**[1:10–2:15 — CEO: revenue trend and concentration, show Q1]**
"For the CEO's first questions — how revenue moves through the year, and how concentrated it is. Revenue in 2011 was £9.84 million. The pattern is a clear pre-Christmas surge: revenue climbs from September's £1.06 million through October's £1.15 million to a November peak of £1.51 million — nearly three times February, the weakest full month at £524,000. So the business is strongly seasonal, and September to November is where the year is won.
"On concentration: the UK alone is £9.03 million — 84.6% of all revenue. That is the store's strength and its biggest risk in one number. Everything outside the UK combined is only about 15%."

**[2:15–3:15 — CMO: repeat customers, show Q3]**
"For the CMO's questions — who the customers really are. Repeat customers are only 65.6% of customers, but they generate 93.1% of revenue. That is the most important number in this whole analysis: the business runs on people who come back. The top 10 customers alone account for £1.54 million — 14.4% of revenue — led by customer 14646 at £280,000. But remember the caveat: a quarter of transactions have no Customer ID at all, so we cannot even see those buyers. Finding a way to identify them — at checkout, through accounts or loyalty — is the cheapest growth lever we have, because right now we cannot market to a quarter of our sales."

**[3:15–4:15 — Countries and products, show Q2 and Q4]**
"Outside the UK, the opportunity is narrow but clear. The Netherlands leads at £285,000, essentially tied with Ireland at £283,000, then Germany at £229,000 and France at £210,000. Australia is the only other market above £100,000. On products, the Regency Cakestand 3 Tier is the top seller overall at £174,000, and the Rabbit Night Light leads in four of the top ten countries — the Netherlands, France, Australia and Japan. So the same few products win almost everywhere, which makes stock and promotion decisions simpler than they look."

**[4:15–5:00 — Recommendations and close]**
"So, three recommendations. One: protect the repeat customer — they are 93% of revenue, so retention, not acquisition, is the priority. Two: plan stock, staffing and marketing around the September-to-November surge, and do not read December's lower number as a collapse — it is nine days of data. Three: grow the Netherlands and Ireland first, with the products already proven there, and start identifying the quarter of buyers we currently cannot see. Thank you — I'm happy to take your questions."

---

## Recording checklist (for Abhi only)
- [ ] Task 3 CSV upload confirmed complete on Forage first — Task 4 builds on it.
- [ ] Open `data-visuals.xlsx` (Q1–Q4 tabs) to share/show on screen while recording.
- [ ] Record in the Forage browser recorder, or record on your device and upload — either is accepted.
- [ ] Aim for ~5 minutes; do a practice run and time it.
- [ ] Script is NOT submitted — only the video is the deliverable.
- [ ] After upload: post-completion survey (approved pattern: heard via Forage, build skills + know more, Neutral, 18+ Yes), then defer the 10-question completion quiz via "Remind me later" (quiz is Abhi's, not the assistant's), then download the certificate.
