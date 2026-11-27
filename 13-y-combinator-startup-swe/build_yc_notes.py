"""Build the YC Task 4 document (three personalised notes to YC startups) as a .docx.

Startups verified via ycombinator.com / workatastartup.com listings (27 Nov 2026):
- Crustdata (YC F24) — SWE Intern (Forward Deployed), Summer 2026; APIs for AI agents.
- Contrario (YC W25) — SWE Intern (Fullstack); AI-powered recruiting marketplace.
- Browser Use (YC W25) — Summer SWE Intern; AI controlling the browser, open source.
All claims about Abhi use only his real skills and projects (no Django, no invented experience).
"""
from docx import Document
from docx.shared import Pt

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

doc.add_heading("Notes to Y Combinator Startups", level=1)
doc.add_paragraph(
    "Abhi Yadav — BTech Computer Science and Engineering (2nd year), "
    "Goel Institute of Technology and Management, Lucknow, India. "
    "Full-stack developer: React and TypeScript, Node.js and Express, Python and Flask, "
    "SQL and Supabase, Google Cloud. Founder of Hackathon Rivals, a hackathon community "
    "platform, and builder of a public DSA practice API serving 45 problems. "
    "GitHub: github.com/abhiyadavj2006-del. "
    "The notes below are for startups listed on Y Combinator's Work at a Startup board "
    "with open software engineering intern roles."
)

notes = [
    (
        "1. Crustdata (YC F24) — Software Engineering Intern (Forward Deployed), Summer 2026",
        "Hi Crustdata team — I want to work on the gateway you are building for AI agents. "
        "Real-time, targeted crawling from sources of truth is exactly the kind of data problem I "
        "have been working on: in the BCG GenAI simulation I built a rule-based financial chatbot "
        "in Python that pulls figures from SEC EDGAR 10-K filings for Microsoft, Tesla and Apple, "
        "and I ship a Flask API that serves 45 DSA problems with live stats. Your intern role asks "
        "for Python and JavaScript, and I work in both every week. I would love to help forward-deployed "
        "customers wire Crustdata's APIs into their agents, and to learn how you keep data fresh and "
        "reliable at the scale of 300+ customers.",
    ),
    (
        "2. Contrario (YC W25) — Software Engineering Intern (Fullstack)",
        "Hi Contrario team — your AI-powered recruiting marketplace is a product I would enjoy building. "
        "Matching recruiters to companies with AI, and giving them operational tools that actually get used, "
        "is a full-stack problem through and through. I have built full-stack features end to end with "
        "React and TypeScript (a ten-step loan application form with 26 unit tests and 18 end-to-end tests) "
        "and with Supabase as the database behind Hackathon Rivals, the hackathon platform I founded — so "
        "your stack of Next.js, TypeScript and Supabase is familiar ground. I would love to ship features "
        "your recruiters feel in their daily work, and to learn how a three-person team moves as fast as "
        "yours does.",
    ),
    (
        "3. Browser Use (YC W25) — Summer Software Engineering Intern",
        "Hi Browser Use team — I want to help AI control the browser. Your open-source project is the "
        "biggest in this space, and the open problems you list — boosting accuracy on the LLM and browser "
        "side, scaling infrastructure to millions of agents, and rerunning agent workflows deterministically — "
        "are the problems I most want to work on. I write Python daily, I have shipped a Flask API on Vercel "
        "and a Node.js live-tracker on Railway, and my GitHub is where all of my work lives: "
        "github.com/abhiyadavj2006-del. I would love to contribute to the open-source core and to learn how "
        "you make agent browsing reliable enough for production.",
    ),
]

for title, body in notes:
    doc.add_heading(title, level=2)
    doc.add_paragraph(body)

out = "/home/hatch/workspace/forage-yc/yc-startup-notes.docx"
doc.save(out)
print(f"wrote {out}")
