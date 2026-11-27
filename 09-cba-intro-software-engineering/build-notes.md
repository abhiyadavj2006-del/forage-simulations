# Commonwealth Bank "Introduction to Software Engineering" — Build Notes

Simulation: Forage Commonwealth Bank — Introduction to Software Engineering (introductory, 6–7 hrs, 4 tasks, sequential unlock).
Series: builds a "Tips for Financial Cybersecurity" website.
Working folder: ~/workspace/forage-cba-intro/

## Task 1 — Create a Website ✅
- index.html: <title> and <h1> "Tips for Financial Cybersecurity", placeholder <p> "This is placeholder text for now...".
- index.css: the task's example CSS (h1 centered, #1E1E1E, 70pt, Gill Sans / Lucida Sans).
- Verified: served locally with python3 http.server; HTML and CSS both HTTP 200.
- Deliverable: task1-website.zip (599 bytes) — index.html (278 B) + index.css (121 B).

## Task 2 — Financial Cybersecurity ✅
- Replaced the placeholder <p> with 8 original tips, each an <h2> + explanatory <p>:
  strong unique passwords; password manager; multi-factor authentication; spotting phishing;
  keeping software up to date; public Wi-Fi safety; social media protection; beware of scams.
- Word count (h2 + p text, counted programmatically): **369 words** (headings 36 + bodies 333) — inside the 300–400 range. Page title adds 4 more words (373 total visible).
- All writing is original; Task 1 CSS unchanged.
- Deliverable: task2-website.zip (1,688 bytes) — updated index.html (2,557 B) + index.css (121 B).

## Task 3 — Stylize Your Website ✅
- index.css updated to the Commonwealth Bank style guidelines:
  - Primary colours: Primary yellow #FFCC00 (h1 background), Beacon yellow #FFFF00 (h2 background).
  - Neutral colours: Gray #BEBEB9 (h2 left border), Light gray #EBEBEB (page background),
    Black #1E1E1E (all text), White #FFFFFF (paragraph cards).
  - Single sans-serif font: "Gill Sans", "Lucida Sans" throughout.
  - Title 70pt, subheading 38pt, body text 18pt. Text black on light backgrounds.
  - Uses both primary colours and neutral colours in the design.
- Verified: served locally; HTML and CSS both HTTP 200; all 6 palette colours and all 3 sizes confirmed present in the CSS; Task 2 content unchanged (final tip "Beware of Scams" confirmed served).
- Deliverable: task3-website.zip (2,015 bytes) — final index.html (2,557 B) + index.css (1,076 B).

## Task 4 — Write a Web Hosting Proposal ✅
- Original proposal (not copied from any example/model text), saved as plain text for pasting into the Forage text box.
- Covers: reputable managed hosting provider; shared hosting to start with room to scale;
  SSL certificate; daily automated backups (off-server copies); web application firewall;
  scheduled malware scanning; prompt software/plugin updates; strong admin password + MFA
  with least-privilege access; clear privacy/terms pages and cookie policy.
- Challenges covered: cost, complexity (ongoing checks despite managed hosting), keeping up with new threats.
- Word count (wc -w): **343 words** including the title line (334 without it) — inside the 300–400 range.
- Deliverable: task4-proposal.txt (2,117 bytes).

## Verification summary
- Every zip was listed with unzip -l and contains exactly two files: index.html + index.css.
- task1-website.zip 599 B | task2-website.zip 1,688 B | task3-website.zip 2,015 B | task4-proposal.txt 2,117 B.
- Nothing was uploaded to Forage — uploads are handled separately afterwards.
