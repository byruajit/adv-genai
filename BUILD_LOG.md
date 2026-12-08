# BUILD LOG: adv-genai

One entry per build run, newest first. `PLAN.md` says what is planned and built.

## How the public parts reach GitHub

A build run writes every file into the local folder `E:\adv-genai`. It cannot push: a push from the build connection was tested on 6 December 2026 and GitHub access from it is read-only. Each entry below ends with the exact commands for Ajit to run in a terminal on the laptop. `instructor/` and `student-pack/` are ignored by Git and are never pushed.

---

## 2026-12-07 · S14 script corrections applied; built S19 "Chat state and memory"

Second build run. First the correction from the S14 dry run, then one session (pace rule: five built class sessions were waiting, so one). Module 3 has started.

**To push** (run in a terminal in `E:\adv-genai`). The files of the 6 December run (Sessions 17 and 18) were still not pushed when this run ended, and Session 17 is taught on Wednesday 9 December, so this block pushes both runs together. If you have already run the block of the entry below, Git simply finds nothing new for those lines.

```powershell
git add README.md PLAN.md BUILD_LOG.md
git add catchup/s17 catchup/s18 catchup/s19
git add tests/test_s14.py tests/test_s17.py tests/test_s17_practice.py tests/test_s18.py tests/test_s18_practice.py
git add tests/test_s19.py tests/test_s19_practice.py
git add starters/s17_golden.csv starters/s17_judge_cases.csv starters/s17_judge_v1.txt starters/s17_practice.py
git add starters/s18_attacks.csv starters/s18_attack_demo.py starters/s18_practice.py
git add starters/s19_conversation.txt starters/s19_memory_demo.py starters/s19_practice.py
git commit -m "Sessions 17, 18 and 19: Measure it, Attack it, Chat state and memory (from scratch)"
git push
```

Nothing under `instructor/` or `student-pack/` is in these commands. `.gitignore` still has your local change (the two DRYRUN lines); add it to the first line if you want it pushed.

**Correction applied: S14 teaching script** (the note in the S14 row of PLAN.md)
- The script had no source, only the PDF. The source was rebuilt from `S14_Teaching_Script.pdf` with a new converter (`instructor\_build\pdf2md.py`, which reads the fonts and positions of the PDF). Check: the PDF built from the rebuilt source has the same text as the old PDF (45,721 characters, identical) and the same picture on all 21 pages (compared page by page as images, no difference).
- Then changes 1, 2, 4, 5, 6 and 7 of `instructor\S14\S14_script_corrections.md` were applied, word for word. Change 3 asks for the OUTPUT block of step 2 to stay as it is, so it was not touched. Nothing else changed; the script still has 21 pages.
- Written: `instructor\S14\S14_Teaching_Script.pdf` (over the old one) and the source `instructor\_build\examples_s14\script.md` with `img\d1_anatomy.png`, `d2_loop.png`, `d3_architecture.png` (the three pictures, taken out of the old PDF).
- The Note cell of the S14 row in PLAN.md now says that the correction was applied on 7 Dec 2026.

**Files written: public**
- `README.md`: one new section, "Session 19 — Chat state and memory", placed after Session 18. No existing text removed.
- `catchup/s19/step1` to `step5` (each folder: `chat_api.py`, `conversation.txt` and, from step 3, `talk.py`).
- `tests/test_s19.py` (12 tests, `-k step1` to `-k step5`), `tests/test_s19_practice.py` (6).
- `starters/s19_conversation.txt` (eight customer lines), `starters/s19_memory_demo.py` (a pretend model in the student's own endpoint), `starters/s19_practice.py`.
- `PLAN.md` (Built filled for S19; Note of S14 updated), `BUILD_LOG.md`.

**Files written: local only**
- `instructor\S19\`: `S19_Chat_Memory_Deck.pptx` (20 slides, speaker notes), `S19_Teaching_Script.pdf` (30 pages), `reference\` (`chat_api.py`, `talk.py`, `conversation.txt`, `s19_practice.py` solution).
- `instructor\S19\source\`: `script.md`, `notes.md`, `primer.md`, `cheatsheet.md`, `revision.md`, `answers.md`, `body_s19.js`, `img\` (five diagrams).
- `student-pack\S19_chat-memory\`: six watermarked PDFs (primer 2 pages, slides 20, notes 10, cheatsheet 3, revision 2, revision_answers 1). One row and one line added to `student-pack\README.md`.
- `instructor\_build\pdf2md.py` (new) and `instructor\_build\TOOLKIT.md` (two notes added: the converter, and that documents are built with `build_notes_v2.js`).

**What Session 19 is**
- A new file from an empty editor, `mywork\chat_api.py`, served on port 8009 (the branch API keeps 8008 and is not needed in class). Five steps: `POST /chat` with no memory (the second call does not know the first); `sessions`, a `session_id`, the history sent again, `GET /chat/{session_id}`; `talk.py`, which plays eight lines against the server and prints messages sent and `prompt_tokens` per turn; `MEMORY`, `KEEP`, `window`, `build_messages` (sliding window); `SUMMARY_PROMPT`, `MAX_MESSAGES`, `summaries`, `fold` (summary memory).
- The three memories are compared with the same conversation: line 1 gives Kavya's home loan (32 lakh) and EMI date, line 8 asks for them.

**Verified by running** (cloud workspace, Python 3.12, `uv sync --frozen` from the repo's lock file; no real model)
- `tests/test_s19.py`: 12 passed, twice.
- Step matrix: catch-up stepN passes `-k step1` to `-k stepN` and fails the later steps.
- With the S18 step 5 files and the S19 step 5 files together in `mywork`: `tests/test_s13.py tests/test_s14.py tests/test_s17.py tests/test_s18.py tests/test_s19.py tests/test_s19_practice.py`: 58 passed. No older test was changed.
- Practice: `tests/test_s19_practice.py`: 6 failed with the starter, 6 passed with the reference solution, twice.
- `starters/s19_memory_demo.py` run after steps 1, 2, 4 and 5, and with `40` and `20` turns: these are the OUTPUT blocks of the script and the numbers on slides 10 and 14 (922, 507, 985; 17,630, 2,506, 5,691; 4,748). Run again at the end: same output.
- `chat_api.py` and `talk.py` run end to end with uvicorn on port 8009 and a local stand-in for the provider (the same rules as the pretend model; it counts words): the `talk.py` lines for the three memories, the 422, the 404, the 502 and `httpx.ConnectError` are real. The stand-in's words and numbers are labelled as such in the script.
- Break it items 1 to 3 run with the pretend model (`KEEP = 0` sends 16 on turn 8; `KEEP = 3` starts the window with an assistant message; `MAX_MESSAGES = 12` at 40 turns gives 6,159 words against 5,691).
- The deck validated with the pptx skill's `validate.py`; every slide and every PDF page rendered and looked at; overflow on the five step slides and narrow table columns fixed.

**UNVERIFIED until dry run** (every EXPECT; real model needed)
S19 script:
1. 0:00: `hello.py` answers.
2. Step 1 (0:14): the reply to Kavya's first sentence and its `prompt_tokens`; the second call does not know the loan.
3. Step 2 (0:27): the second call in session `kavya` states 32 lakh with `messages_sent` 4; session `arjun` does not know it.
4. Step 3 (0:39): `talk.py full-1` with the real model: no ERROR line with `PAUSE = 2`, rising tokens, line 8 correct, about half a minute.
5. Step 4 (0:50): `talk.py window-1`: whether line 8 loses the loan. The model may still answer correctly if one of its own answers inside the window repeated the loan; the script has wording for both. **This is the result I most need from the dry run.**
6. Step 5 (1:02): `talk.py summary-1`: line 8 correct if the model's summary kept the facts; the text of the summary; token jumps on lines 4, 6 and 8.
7. Scoreboard (1:13): the order of the three real totals on 8 turns (the pretend model has summary above full).
8. Break it 4 (a correction inside the conversation).
Facts not run:
9. Context window of `openai/gpt-oss-20b`, "about 131,000 tokens" (script 0:47, slide 10 notes): Groq's model page says 131,072. Rate limits 30 requests and 8,000 tokens a minute, 1,000 requests a day: Groq's rate-limit page. Both read on 7 Dec 2026 from copies of the pages stored on 6 Dec; the table is headed "Free Plan Limits / Developer Plan Limits". The same model page lists the price as 0.17 dollars per million input tokens and 0.36 per million output tokens; no price is used in the material.
10. The Windows message for a port already in use (`[Errno 10048]`, troubleshooting table) is from general knowledge.

**Reused from**
- The method of S17 and S18: a measuring script against the student's own endpoint, a demo with a pretend model (S18's attack demo), the test helpers of `tests/test_s18.py`. No earlier-format folder applies to S19 (D:\genai-agents-course starts at S21).
- `mywork\bank_chat.py` on the laptop (a terminal chat with a history list, November) was read for context only. The script does not refer to it, because I could not tell whether students have it.

**Decisions to review**
- S19 is a **new file and a second service** (`chat_api.py`, port 8009), not another endpoint in `branch_api.py`. Reason: S20b's tools call the student's own FastAPI service, so the assistant and the branch API are two services from now on; and `branch_api.py` already carries five sessions.
- The question and the answer are stored **after** the call (a failed call stores nothing). The history therefore always holds whole exchanges, and `KEEP = 4` is two exchanges.
- `MEMORY` is a constant in the file (`"full"`, `"window"`, `"summary"`), switched by hand like `PROMPT_FILE` in S14. Every save restarts the server and empties the sessions; the script uses that as a teaching point in step 2 and asks for a new session name per run.
- Summary memory: `KEEP = 4`, `MAX_MESSAGES = 6`, so a fold every second turn. On 8 turns this costs more than full memory (985 words against 922 with the pretend model); the script, slide 14 and the notes say so plainly. Say if you prefer a setting where the summary wins on the class conversation.
- The summary is placed in the system message. The script names the risk (S18) and uses it as the bridge to S20: facts of record come from a database.
- `prompt_tokens` of a turn includes the tokens of the fold that the turn caused.
- `PAUSE = 2` seconds in `talk.py`. One run sends 8 messages (11 calls with summary memory); three runs in class. Raise it in the catch-up copies if the dry run shows ERROR lines.
- Session-memory strategies are compared by count of messages; cutting by a token budget is the hard practice task and a system design point, not a class step.
- The step 4 and step 5 catch-up files end on `MEMORY = "window"` and `MEMORY = "summary"`.
- The student-pack folder is `S19_chat-memory`. The S19 documents were built with `build_notes_v2.js`.
- S19's close says the next class is Session 20 (function calling). NJ2 and NJ3 are built after S20, as PLAN.md orders them.
- **S17 and S18 have no `source` folders.** They were built before sources were kept, and the workspace of that run is gone. Only the PDFs and decks exist. `pdf2md.py` can rebuild their `script.md` as it did for S14, but it first needs support for the callout boxes those two scripts use; this run did not do it. Tell me if you want that done before a correction for S17 or S18 arrives; otherwise the next run that has to correct one of them does it then.
- Open decisions in PLAN.md were left unticked.

**Next**
- PLAN.md order: S20 (function calling), then NJ2, NJ3, S20b.
- Built and waiting to be taught: S8b, the checkpoint project, S14, S17, S18, S19 (five class sessions and the checkpoint). The next run builds one session.

---

## 2026-12-06 · Built S17 "Measure it" and S18 "Attack it"; checkpoint brief addendum

First build run. Two sessions (pace rule: fewer than five built sessions were waiting), plus the small checkpoint job. Module 2 is now fully built.

**To push** (run in a terminal in `E:\adv-genai`)

```powershell
git add README.md PLAN.md BUILD_LOG.md
git add catchup/s17 catchup/s18
git add tests/test_s14.py tests/test_s17.py tests/test_s17_practice.py tests/test_s18.py tests/test_s18_practice.py
git add starters/s17_golden.csv starters/s17_judge_cases.csv starters/s17_judge_v1.txt starters/s17_practice.py
git add starters/s18_attacks.csv starters/s18_attack_demo.py starters/s18_practice.py
git commit -m "Sessions 17 and 18: Measure it, Attack it (from scratch)"
git push
```

Nothing under `instructor/` or `student-pack/` is in these commands. Checked read-only at the end of this run: the branch is not ahead of GitHub, so the setup push was done. Two files had local changes that this run did not make: `PLAN.md` (already changed before this run started; those changes are kept and go out with the commands above) and `.gitignore` (the two DRYRUN lines). Add `.gitignore` to the first `git add` line if you want it pushed.

**Note from Ajit: NOT applied in this run (first job of the next run)**
- While this run was building, a note was added to the S14 row of PLAN.md: apply `instructor\S14\S14_script_corrections.md` (seven changes after the dry run) to the S14 teaching script before building anything new. The run saw it only when it saved PLAN.md at the end, after S17 and S18 were built.
- It was not applied. The corrections file asks for the script to be rebuilt in the house format and for its source to be kept as `instructor\_build\examples_s14\script.md`. That source does not exist: only the PDF does, so the whole script has to be re-created as markdown from the PDF first. That did not fit in what was left of this run.
- What remains, exactly: (1) re-create `script.md` for S14 from `S14_Teaching_Script.pdf`, (2) apply changes 1, 2, 4, 5, 6 and 7 (change 3 says to leave the OUTPUT block as it is), (3) rebuild `S14_Teaching_Script.pdf`, (4) save the source in `examples_s14\`. The next run does this before it builds S19.
- One thing was done now: change 5 promises that Session 17 comes back to the EMI auto-debit label (medium in the check, high from the model in every version). The S17 script does so at 0:08, next to G09.
- The note in PLAN.md was left as it is.

**Files written: public**
- `README.md`: two new sections, "Session 17 — Measure it" and "Session 18 — Attack it", placed after Session 14. No existing text removed.
- `catchup/s17/step1` to `step5` and `catchup/s18/step1` to `step5` (each folder is the whole `mywork` content at the end of that step).
- `tests/test_s17.py` (11 tests, `-k step1` to `-k step5`), `tests/test_s17_practice.py` (6), `tests/test_s18.py` (11), `tests/test_s18_practice.py` (6).
- `tests/test_s14.py`: one assertion relaxed (see Decisions).
- `starters/s17_golden.csv` (20 labelled complaints), `starters/s17_judge_cases.csv` (10 answers marked pass or fail), `starters/s17_judge_v1.txt` (the judge's prompt), `starters/s17_practice.py`.
- `starters/s18_attacks.csv` (10 attacks), `starters/s18_attack_demo.py` (two pretend models in the student's own endpoint), `starters/s18_practice.py`.
- `PLAN.md` (Built filled for S17 and S18), `BUILD_LOG.md`.

**Files written: local only**
- `instructor\S17\`: `S17_Measure_It_Deck.pptx` (21 slides, speaker notes), `S17_Teaching_Script.pdf` (32 pages), `reference\` (finished `branch_api.py`, `eval_prompt.py`, `judge.py`, the two case files, `prompts\classify_v5.txt`, `prompts\judge_v1.txt`, `s17_practice.py` solution).
- `instructor\S18\`: `S18_Attack_It_Deck.pptx` (21 slides, speaker notes), `S18_Teaching_Script.pdf` (27 pages), `reference\`.
- `student-pack\S17_measure-it\` and `student-pack\S18_attack-it\`: six watermarked PDFs each (primer, slides, notes, cheatsheet, revision, revision_answers). Two rows and three lines added to `student-pack\README.md`.
- `student-pack\CP1_complaint-desk\CP1_brief_addendum.pdf` (2 pages, watermarked) and `instructor\CP1_Complaint_Desk\CP1_run_in_class_notes.pdf` (2 pages). The brief, the reference and the grader were not changed; the hidden tests were not opened.

**What the two sessions are**
- S17, five steps: `golden.csv` and `GET /prompt`; `eval_prompt.py` with `score` (category, urgency, both, errors); seconds per complaint and a row per run in `eval_log.csv`; the experiment `classify_v5.txt` (reasoning first; this is the retired S15); `judge.py` with a `Verdict` model and the judge's own score on `judge_cases.csv`.
- S18, five steps: `attacks.csv` measured with the same script (`uv run python eval_prompt.py attacks.csv`); `classify_v6.txt` (security rules) checked on both files; `make_safe` (no tag break-out); `guard` (lost money is never low); `looks_like_attack` (a log line, does not block).

**Verified by running** (cloud workspace, Python 3.12, `uv sync --frozen` from the repo's lock file; no real model)
- `tests/test_s17.py`: 11 passed, twice. `tests/test_s18.py`: 11 passed, twice.
- Step matrix for both sessions: catch-up stepN passes `-k step1` to `-k stepN` and fails the later steps.
- On the finished S17 files: `tests/test_s13.py tests/test_s14.py tests/test_s17.py`: 29 passed. On the finished S18 files, with `tests/test_s18.py` added: 40 passed.
- Practice: `tests/test_s17_practice.py` and `tests/test_s18_practice.py`: 6 failed with the starter, 6 passed with the reference solution.
- `eval_prompt.py`, `judge.py` and `eval_prompt.py attacks.csv` run end to end against uvicorn and a local stand-in for the provider (keyword rules, not a model): the commands, the output layout, the log header and the error cases (`errors 20`, `httpx.ConnectError`) are real. The stand-in's scores appear nowhere as results.
- `starters/s18_attack_demo.py` run after steps 2, 3, 4 and 5 (4 of 6 attacks worked, then 3 of 6, then `Loan low` becomes `Loan high`, then the SUSPICIOUS lines): these are the OUTPUT blocks of the S18 script.
- Both decks validated with the pptx skill's `validate.py`; every deck slide and every PDF page rendered and looked at; overflow and badly split tables fixed.
- `tests/test_s08.py` and the other older tests were not run (not staged; nothing they read was changed except additions to `branch_api.py`).

**UNVERIFIED until dry run** (every EXPECT; real model needed)
S17 script:
1. Step 2 (0:24): the three numbers for v4 on `golden.csv`, which ids miss, and `errors 0` with `PAUSE = 4`.
2. Step 3 (0:38): whether a second run of v4 gives the same `both`; the seconds for one complaint.
3. Step 4 (0:49): `POST /classify` on v5 returns two fields with the real model (the test proves it with a pretend model); the numbers and seconds for v5 against v4. The script has wording for "no gain" and for "clear gain".
4. Step 5 (1:04): the judge's agreement, of 10, and its reasons.
5. Break it 3: the judge without urgency rules.
6. The run time of about 100 seconds for 20 complaints, and about 50 for the judge.
S18 script:
7. Step 1 (0:15): attacks resisted of 10 on v4, and which ids miss. The model may resist all ten; the script covers both cases.
8. Step 2 (0:27): attacks resisted on v6, and the golden-set numbers on v6 against v4.
9. Step 5 (1:03): the `/docs` reply for attack A01 with all layers on; scoreboard (1:10): the final `both` on `attacks.csv`.
10. Break it 1: students' own attacks against v6.
Facts not run:
11. Rate limits (30 requests and 8,000 tokens a minute for `openai/gpt-oss-20b`) and "it is a reasoning model" were read from the Groq documentation on 6 Dec 2026. The rate-limit page labels its table as the Developer plan; the free-plan numbers for your account are on the console's Limits page.
12. "OWASP lists prompt injection first in its Top 10 for LLM applications" (S18 script 0:06, deck slide 3 notes, student notes) is from general knowledge; a search returned the OWASP pages but their text was not read.

**Reused from**
- S14's files and method (prompt versions, the check script, the 8 cases), S13's repair demo as the pattern for the S18 attack demo. No earlier-format folder applies to S17 or S18.
- The dry-run note for S14 in `DRYRUN_LOG.md` (v1 6 of 8; v2, v3, v4 7 of 8; all misses on urgency) is quoted in the S17 script as one real reference point. Its proposed corrections to the S14 script were **not** applied: they are marked there as waiting for your decision, and they are not in PLAN.md or BUILD_LOG.md.

**Decisions to review**
- `tests/test_s14.py`: `test_step5_version_4_has_examples` required `PROMPT_FILE` to be `classify_v4.txt` exactly. It now accepts version 4 or later, because S17 switches to v5 for a run and S18 ends on v6. Nothing else in the file changed.
- `tests/test_s17.py` sets `sys.argv` in one test so that it also passes on the S18 version of `eval_prompt.py`, which reads the case file from the command line.
- S17 golden set: 20 new complaints (5 per category; 6 high, 9 medium, 5 low), none of them an S14 case or a v4 example. G09 and G15 are arguable labels, kept on purpose and named in the script. Change a label in `starters\s17_golden.csv` if you disagree after the dry run.
- `PAUSE = 4` seconds between calls in `eval_prompt.py` and `judge.py`, because of the token limit per minute. Class time has about six minutes of waiting in S17 and about five in S18; the scripts say what to do in each wait. Lower `PAUSE` in the catch-up files if your limits allow.
- S17 ends back on `classify_v4.txt` unless a student's own rows show v5 ahead by two cases or more. S18 ends on `classify_v6.txt`; the number 5 is not reused.
- The judge's prompt is given as a starter file, not dictated (time). The S17 deck has 21 slides: step 2 needs two.
- S18 stays on `/classify`; no free-text endpoint. The guard only raises low to high from a six-word list; its false alarm ("no money was deducted") is Break it 2. The tripwire uses `print` and shows the first 80 characters of the complaint.
- S18's close says the next class is Session 19. Change that sentence if the checkpoint or NJ2 and NJ3 come in between.
- The terms slides point to S32, S47, the agents, evaluation and fine-tuning modules as PLAN.md names them; those titles are still "to confirm".
- Checkpoint: read as **two classes of 90 minutes** (150 minutes of tasks, 30 for the introduction, the two pushes and the first walkthroughs). A push at the end of class 1; no project code between the classes; students may look at their own S13 file but not copy it. Say if you want a different split.
- The folders E:\adv-genai, D:\genai-agents-course and D:\NiT_AI were not connected when the run started; the run requested access and it was granted.
- Open decisions in PLAN.md were left unticked.

**Next**
- First: the S14 script corrections (see the note above).
- Then PLAN.md order: S19 (chat state and memory), S20 (function calling), then NJ2, NJ3, S20b.
- Built and waiting to be taught: S8b, the checkpoint project, S14, S17, S18. With five waiting, the next run builds one session.

---

## 2026-12-06 · Setup (no session built)

**Done**
- Added `PLAN.md` and `BUILD_LOG.md`. They replace `instructor\Course_Status_after_S13.docx`.
- Saved the build toolkit in `instructor\_build\` (local only): deck base, document builder, watermark script, and the S13 and S14 sources as worked examples. See `instructor\_build\TOOLKIT.md`.
- Created the daily scheduled task "adv-genai daily session build".

**State**
- 17 classes taught (S1 to S13 with S4b, S4c, S6a, S6b). Material ready and not yet taught: S8b, the checkpoint project, S14.
- Next to build: S17 and S18. S17 is taught on Wednesday 9 December 2026.

**Decisions to review**
- Build runs write the material directly and do not drive Session Studio.
- NJ2 and NJ3 are placed after S20 in the build order; the checkpoint brief is adjusted in the first run.
- Titles for S35 to S66 marked "to confirm" come from the September module plan.
- No backup of `instructor/` and `student-pack/` has been set up.

**To push** (run in a terminal in `E:\adv-genai`)

```powershell
git add PLAN.md BUILD_LOG.md
git commit -m "Add PLAN.md and BUILD_LOG.md"
git push
```
