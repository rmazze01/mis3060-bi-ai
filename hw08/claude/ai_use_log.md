# AI Use Log: HW8 Wildcat Capital Insights

**Student:** Rose Mazzeo · MIS3060 · Dec 3, 2026

**Tools:** Claude Desktop (a chat linked to my `hw06`, `hw07`, `hw08` and `ice13_w2` folders) for planning, drafting code and text, and testing logic before saving; Claude Code in VS Code for the review (Part F.2); VS Code + PowerShell to run everything myself.

**How I worked:** ICE 13 style, **describe → run → check → understand → save**, one Part at a time (A → F). Claude wrote and tested each file against my Assignment 6 numbers first, explained it in plain English, and **asked before saving anything** into my folders. I ran every command myself, one at a time, and pasted the output back. I committed after each step from Part E on.

---

## Prompt 1: Planning (Claude Desktop, the class chat where ICE 13's `app.py` was built)

**Prompt (summary):** I attached the HW8 assignment and asked: read it, tell me if I should keep working in this chat, whether my ICE 13 app is the right starting place, and a rough time estimate.

**What I used:**
- Start a new chat for HW8, with my folders connected.
- Build from `ice13_w2`, not `ice13_2`, because only the Clean data has the `is_return_suspect` column that weighted alpha needs.
- Claude checked my `wildcat_data.py` against the ICE 13 checkpoints (2024: $12.73B, $48.7M (+15.0%), $77.5M, 45.5 bps; HNW, Northeast and 2022 rows). All matched, so those became my test targets.
- The five-part starter prompt for the new chat, and the time estimate (about 14–19 hours).

**What I changed:** I kept the plan.

**Error caught:** That chat mentioned 45 transactions whose client IDs were not in the client table. When I wanted to use that as a data limitation, Claude checked the hw08 Clean data first and found **0** such transactions (they were in the older files), so I left it out of my summary and the About page.

---

## Prompt 2: Starter prompt and Part A spec from my Power BI screenshots (Claude Desktop)

**Prompt:**
> Who I am: Business student, new to Python, MIS3060. Goal: Build HW8, a multi-page Streamlit app from my ICE 13 project (`C:\MIS3060\mis3060-bi-ai\ice13_w2`: `wildcat_data.py`, `app.py`, Clean data). Data: the assignment is attached. Rules: AUM is a balance, flows and fees are summed, rates are recomputed from sums, and net flows are Deposits − Withdrawals only. How to work with me: Go one Part at a time (A to F), explain in plain English, test before saving, and tell me when to rerun. Don't change a file without asking first.

I also asked for **one command at a time**, so I could show my output before going on.

**What I used:** Claude read my Assignment 7 page screenshots (`hw07/dashboard/page1.png`, `page2.png`) and my Assignment 6/7 reconciliation files, then drafted `spec.md`. That spec covers the users and questions per page, a visual-by-visual Power BI → Streamlit map (Keep / Add / Change), balances vs flows, and shared vs page filters. This is the screenshot-to-page prompt, as in ICE 13 Task 7. It also copied the two screenshots into `design/`.

**What I changed:** I approved the spec. Later, after seeing the real 2024 numbers, I changed the advisor "gap vs firm" flag from **±5 bps to ±2 bps**. The 2024 gaps only run from −3.4 to +8.2 bps, so 5 bps flagged just one advisor out of 25.

**Error caught (Claude's):** Claude's first command was written for Git Bash (`cd ... && python --version`), but my VS Code terminal is **PowerShell**, which rejected `&&` with a `ParserError`. Claude switched every command after that to PowerShell syntax.

---

## Prompt 3: Parts B and C (data layer, metrics and the four pages; Claude Desktop)

**Prompt (summary):** "Sounds good, let's get started", then "yes go ahead" after each draft. Claude split `wildcat_data.py` into `wildcat/data.py` and `wildcat/metrics.py` and built `streamlit_app.py` plus the four pages.

**What I used:** Almost all of it. Claude tested `metrics.py` against **26 of my Assignment 6/7 values** before saving (all matched). It then ran every page with a stand-in for Streamlit under several filter combinations (2020, 2022, Retail only, UHNW + Midwest, no tier selected, an empty AUM range) before I ran the real app.

**What I changed / checked myself:**
- I ran the check command on my own computer: `(4500, 13) $12.73B $2.01B 0.73% 2325`, the same as Claude's run.
- I ran the app locally and confirmed the cards match my Power BI report ($12.73B, +19.6%, $77.5M, $2.01B, 0.73%).
- The ±2 bps flag change (Prompt 2).

**Not Claude's error, but a fix it walked me through:** my `.venv` packages were built for Python 3.12 while the environment now runs 3.14 (`numpy … cp312` import error). It was fixed with `python -m pip install --force-reinstall streamlit pandas plotly`.

---

## Prompt 4: Part D tests (Claude Desktop)

**Prompt (summary):** "ok looks good lets keep going" after checking the local app.

**What I used:** `tests/test_metrics.py` (21 tests: firm 2024 KPIs, growth split, Retail and Northeast segments, the trap test, the first-year test, suspect returns, labels and formatting) and the empty `conftest.py`. On my computer, `pytest -q` gave **21 passed**.

**How we know the tests work:** Claude temporarily broke `ending_aum()` so it summed every month; **6 tests failed**, including the trap test. With the correct code restored, all 21 passed.

**What I changed:** I kept my screenshots uncropped. The taskbar date and time and the `localhost:8501` address show when and where I ran the app.

---

## Prompt 5: Part E deployment and git (Claude Desktop)

**What I used:** Claude's `requirements.txt`, `.gitignore` and README; the steps to deploy on Streamlit Community Cloud (main file `hw08/streamlit_app.py`); and the incognito test, where all four pages loaded without signing in.

**What I changed / caught:**
- `git status` showed many untracked files, including duplicate CSVs in hw04 and hw05 and a duplicate `.pbix`. I added **only** `hw08` and the root `.streamlit/config.toml` by name, not `git add .`, so no duplicates were committed.
- The six CSVs were missing from the staged list. `git check-ignore -v` showed my repo's `.gitignore` line 30 (`*.csv`) was hiding them, so I force-added just those six files (`git add -f`).

**Error caught (Claude's):** Claude saved an **old copy of `README.md`** to my computer, without the app URL. My `git commit` output said **4 files changed** where Claude had said to expect 5. Claude checked the file on my computer, found the old placeholder, re-saved the right version, and I committed it separately.

---

## Prompt 6: Audited summary for the About page (Claude Desktop, Part F.3)

**Prompt (summary):** Claude drafted a 120–150-word summary from my verified 2024 numbers. Then I asked: "can you add anything you think is relevant from this chat from class where I started working on this assignment? … once you make another draft I'll make it mine."

**What I used:** Draft 2, which added "Fees rose 15.0%" (an ICE 13 checkpoint value; Claude checked it: 14.96%).

**What I changed:** I rewrote the Retail sentence as "However Retail differs from HNW and UHNW as new money drove 51.6% of its growth" and tightened the Northeast sentence. Claude checked that my new comparison is true (new money was 6.0% of HNW growth and 0.5% of UHNW growth). It is shown on the About page under an "AI-assisted and audited" label, with an 11-row audit table: number → metric function → test or reconciliation row.

---

## Prompt 7: Claude Code review of the whole `hw08/` folder (Claude Code, Part F.2)

**Prompt (summary, five-part recipe):** Review only, no file changes. Check balances vs flows, caching, empty states, deployment readiness and anything misleading, and give a file:line, severity and suggested fix for each finding.

**Findings and decisions** (also in the README):

| # | Finding | Decision |
|---|---|---|
| 1 | **Client Explorer 2023 total was wrong:** it kept each client's own last month, so 162 clients who left during 2023 were counted "at the end of 2023" ($11.00B / 2,487 clients vs the correct $10.64B / 2,325) | **Fixed:** uses the year's last month, plus a note that 162 clients left |
| 2 | Region chart title said "Northeast grew AUM by -$341.1M in 2022"; "% of growth" could go over 100% when regions had mixed signs | **Fixed:** title says grew or fell; "% of growth" only when every region grew |
| 3 | README listed `claude/ai_use_log.md` (not created yet) and the review section was a placeholder | **Fixed:** this log and the README section |
| 4 | Optional: pin exact package versions | **Won't fix:** the assignment asks for minimum versions, and Community Cloud built and ran the app fine. Noted as a known limitation |

**Error caught (Claude's):** Finding 1 was a bug in code Claude wrote in Part C. Claude's own page tests covered 2020, 2022 and 2024 but **never 2023**, the only year in which clients left partway through. After the fix, 2023 shows 2,325 clients and $10.64B (with suspect returns included), the same as the Growth Overview and Assignment 6, and all 21 tests still pass.

---

## What I learned

- **Tests and checks catch what reading the code doesn't.** Three of Claude's errors were caught by a terminal error, a git file count and a second AI review, not by me reading code.
- **Balance vs flow is easy to get wrong in new places.** The KPI functions were right, but a page that built its own client list slipped back into "each client's last month".
- **Give AI the verified numbers and audit what it writes.** Every number in the About summary maps to a function and a test.
