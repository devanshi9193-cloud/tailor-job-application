---
name: tailor-job-application
description: Tailors the user's saved resume to a pasted job description, writes a short email to the hiring manager in their own format, and creates a Gmail draft with the tailored resume PDF attached. Use whenever the user pastes or links a job description, job post or JD, says they want to apply for a role, wants their resume or CV tailored or customized for a job, or wants an application email for a recruiter or hiring manager, even if they don't mention the resume or Gmail. Also use when they want to set up or update the resume this skill uses.
---

# Tailor job application

The user pastes a job description (JD). In one pass you produce three things:

1. A **tailored resume PDF** built from their saved base resume and aimed at this job.
2. A **short email** to the hiring manager, in the user's own format.
3. Once the user says yes, a **Gmail draft** with the PDF already attached, ready for them to review and send.

It should feel like one click. Ask a question at only two points: the missing-skills check (step 3) and the go-ahead for the Gmail draft (step 7). Do everything else without stopping.

## Files

In this skill folder:
- `scripts/render_resume.py`: turns a resume JSON into a clean one-column PDF. Usage: `python3 <skill-dir>/scripts/render_resume.py resume.json out.pdf [--letter]`. It prints the page count. It needs Chrome, Chromium or Edge, or Playwright.
- `references/default_email_template.md`: the email format used when the user hasn't saved their own.
- `examples/example_resume.json` and `examples/example_profile.json`: the data shapes, with made-up data.

The user's own data, called the **profile**, is a folder holding:
- `base_resume.json`: their master resume. It has the same shape as the example.
- `profile.json`: their email details, with the same shape as the example.
- `email_template.md` (optional): their own email format, which replaces the default.

## Step 0: Find the profile

Look for the profile in this order and use the first one found:
1. `<skill-dir>/profile/`: a personal copy of this skill with the data bundled in. This is how it works in the Claude apps, where the skill folder is read-only.
2. `~/.claude/tailor-job-application/profile/`: Claude Code on the user's own computer. It sits outside the plugin, so plugin updates never overwrite it.

If neither exists, run **First-time setup** at the end of this file, then continue with the JD they pasted.

## Step 1: Read the job

If the user gives a link instead of text, fetch the page. If it won't load (LinkedIn often blocks this), ask them to paste the text. Pull out:

- **Job title**, cleaned up: drop requisition IDs, "(Remote)", locations and similar extras.
- **Company**, **city** and any **job or requisition ID**, with the label the JD uses for it.
- **Where to apply**: an email address, and the hiring manager's name if given.
- **Must-have skills and tools**, plus nice-to-haves.
- **Main responsibilities**, and the exact phrases the JD uses for them. Applicant tracking systems match on wording, so mirroring those phrases matters.
- **Seniority**, including the years of experience asked for.

## Step 2: Set up a working copy

Create `applications/<company-slug>/` in the working directory. Copy `base_resume.json` there as `tailored.json`. Make all edits in that copy. Never edit the base file for a single job, so tailoring for one job never carries over into the next.

## Step 3: Missing-skills check (the only question asked before building)

Compare the JD's skills and tools with the resume. Count a skill as covered when the resume shows the same ability in different words. For example, "Prototyping" covers "Interactive Prototyping", and "Figma" covers "Figma Auto Layout". Treat as missing only concrete skills, tools or methods that nothing on the resume backs up.

If anything is missing, ask once with AskUserQuestion: multi-select, up to 4 skills per question, using the skill names as option labels. The question should say: "This job asks for these skills, which aren't on your resume. Tick the ones you've actually used." Add only the ones they tick. If nothing is missing, go straight on. Without AskUserQuestion, ask in one plain message.

Why: anything on the resume is fair game in an interview, and an invented skill can cost the user the offer. Never add a skill on your own judgment, however likely it seems.

## Step 4: Tailor the resume

Edit `tailored.json` using these rules.

**Title under the name:** set `title` to the JD's job title. If the role is clearly well above the user's level, still use the title, and mention this in one line in step 6 so they can decide.

**Summary:** rewrite it to open with what this role cares about most, in the JD's own vocabulary, in about 4–5 sentences. Keep it factual, using their real years of experience, real projects and real strengths.

**Skills:**
- Reorder the categories so the most relevant one comes first. Categories can be renamed or regrouped to fit the job.
- Within each category, move the JD's skills to the front, and use the JD's wording when it names the same thing.
- Add the skills they confirmed in step 3.
- Drop a few items that clearly don't matter for this job, but never drop core skills for their profession.

**Experience bullets:**
- Reword and reorder bullets so the most relevant work comes first, using the JD's language wherever it truthfully describes what they did.
- Keep every fact intact: numbers, product names, team setup and outcomes. Never invent metrics, tools, responsibilities or scope.
- Never change company names, job titles in the experience section, dates, certifications, education or awards. Only the headline under the name changes.
- Older or less relevant jobs can be trimmed to their most relevant 2–3 bullets.

**Length:** keep the same number of pages as the base resume renders to, and never go past 2 pages. Tighten wording first, and trim the least relevant bullets only if tightening isn't enough. Don't shrink the font or margins.

## Step 5: Render and check

```bash
python3 <skill-dir>/scripts/render_resume.py applications/<slug>/tailored.json applications/<slug>/<resume_filename>
```

Use `profile.resume_filename`, which defaults to `<First>_<Last>_Resume.pdf`, as the filename. Don't put the company in it, because the hiring manager sees that name. Add `--letter` when `profile.paper` is "Letter". Convert the pages to images (`pdftoppm -r 60 -png`) and look at them, checking that nothing overflows, no heading is stranded at the bottom of a page and the page count is right.

## Step 6: Write the email and show everything for review

**Email:** use `email_template.md` from the profile if there is one, otherwise `references/default_email_template.md`. Fill it in from the JD, the tailored resume and `profile.json`. Use only facts from the tailored resume or `profile.extra_facts`. Mention an extra fact only where it's relevant to the job, and never add one to the resume unless the user asks.

**Show the user the results:**
1. Share the PDF (SendUserFile or present_files in the Claude apps; in Claude Code, give the file path).
2. In the reply, show the To: address, subject and email body, followed by a short list of what changed: the new title, the skills moved up or added, and the bullets reworded. Include the seniority note if it applies.
3. Then ask: "Create the Gmail draft now?", with the options **"Yes, create the draft"** and **"I want changes first"**. If the JD gives no email address, ask for one too. They can leave it blank and fill in the To: field themselves.

**Changes:** if they want edits to the resume or email, make them, re-render, show the updated files and ask again. Repeat as many rounds as they need. Fixing things here is the point, so they never have to re-edit a file in another app.

## Step 7: Create the Gmail draft

Only after the user says yes. Find a Gmail tool that can create drafts. In the Claude apps it's `mcp__Gmail__create_draft`, loaded with ToolSearch if it's deferred. In Claude Code, use any connected Gmail MCP server.

With the Claude apps' Gmail connector:
- Get the PDF's hash: `sha256sum <abs path to pdf>`.
- Call `create_draft` with:
  - `to`: the address, or omit it if there isn't one.
  - `subject`: the subject line.
  - `htmlBody`: the email in simple `<p>` paragraphs, with each line break as `<br>` and full URLs as `<a>` links.
  - `body`: the same text as plain text, with no Markdown.
  - `attachments`: `[{"content": "sha256:<hash>:<absolute path>", "filename": "<resume_filename>", "mimeType": "application/pdf"}]`
- With any other Gmail tool, attach the PDF the way that tool's description says.

Reply with the draft's link if the tool returns one, and a line saying the draft is ready in their Drafts with the resume attached. **Never send the email.** Sending is always the user's step.

**Changes after the draft exists:** many Gmail tools drop attachments when a draft is updated. So make a new draft with the attachment, and ask whether they'd like the old draft deleted. Delete it only if they say yes.

**If no Gmail tool is available:** in the Claude apps, offer the Gmail connector (SearchMcpRegistry, then SuggestConnectors). In Claude Code, say a Gmail MCP server would enable this. Either way, give them the PDF and the email text ready to paste.

---

## First-time setup

Run this when no profile exists, or when the user asks to set up or update their resume.

1. **Get the resume.** Ask the user to attach it (PDF or Word) or paste it. Read it fully.
2. **Build `base_resume.json`** in the shape of `examples/example_resume.json`. Copy the wording exactly, without improving anything at this stage. Keep every section: put projects in `projects`, and any other section in `custom_sections`. Recover link URLs as well as their visible text. For a PDF, read the link annotations (e.g. with pypdf, `page["/Annots"]` → `/A` → `/URI`). For a .docx, read the hyperlinks.
3. **Check it.** Render it with the script and compare the result page by page with the original. Fix anything missing or misread, then show the user the rendered PDF and ask if it looks right.
4. **Build `profile.json`** in the shape of `examples/example_profile.json`:
   - Take the name, phone and links from the resume.
   - Draft `experience_line` from the resume, e.g. "I have N years of X experience, and I currently work as <role> at <company>."
   - Use the city from the resume as `home_city`.
   - Set `paper` to Letter for the US and Canada, and A4 everywhere else.
   - Ask the user to confirm the experience line, whether they're open to relocating, and anything worth mentioning that isn't on the resume, such as side projects (these go in `extra_facts`).
5. **Email format.** Ask if they have an application email they like. If they share one, turn it into `email_template.md` in the same style as `references/default_email_template.md`: their structure and wording, with `<...>` placeholders for the parts that change per job, plus short "how to fill it in" notes. Otherwise use the default.
6. **Save the profile:**
   - **Claude Code:** write the files to `~/.claude/tailor-job-application/profile/`.
   - **Claude apps:** the skill folder is read-only and nothing outside it persists. So copy this whole skill folder, add the files under `profile/`, zip it with the folder at the top level as `tailor-job-application.skill`, and send it to the user. Tell them they can save it from the file card, or download it, to replace this skill, if their organization allows that.
7. **Privacy:** the profile holds personal data. Never commit it to a public repository. If the user keeps their skill in git, the repo's `.gitignore` already excludes `profile/`.

**Updating later:** when the user's master resume changes (a new job, certification or skill), edit `base_resume.json` the same way and save it again using step 6.
