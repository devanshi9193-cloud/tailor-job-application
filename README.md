# Tailor Job Application: a Claude skill and plugin

Paste a job description into Claude and get back:

1. **A tailored resume PDF.** The headline under your name becomes the job title, your summary and experience points are reworded in the job's own language, and your skills are reordered so the ones it asks for come first.
2. **A short application email** to the hiring manager, in your own format.
3. **A Gmail draft** with the resume already attached, created only after you say yes. You review it and hit Send yourself.

You can ask for changes in the chat before the draft is made, as many times as you like.

### What it will never do

- **Invent skills.** If the job asks for something that isn't on your resume, Claude asks which of those you've actually used and adds only those.
- **Change your facts.** Numbers, company names, job titles, dates, education and certifications stay exactly as they are. Only the headline under your name changes.
- **Send email.** It only creates a draft.

---

## Install

### Claude Code

```
/plugin marketplace add devanshi9193-cloud/tailor-job-application
/plugin install tailor-job-application@devanshi-job-tools
```

Your resume and settings are saved in `~/.claude/tailor-job-application/profile/`, outside the plugin, so updates never overwrite them. To create Gmail drafts, connect a Gmail MCP server. Without one, you get the PDF and the email text ready to paste.

### Claude on the web, desktop or mobile

1. Download this repo (**Code → Download ZIP**) and unzip it.
2. Zip the folder `plugins/tailor-job-application/skills/tailor-job-application`.
3. Upload that zip as a skill in Claude's settings, where you manage skills (if your plan or organization allows custom skills).
4. Connect **Gmail** in Claude's connectors so it can create drafts.

## First use

Paste any job description. The first time, Claude asks for your resume (PDF or Word), converts it, and shows you a rendered copy to check. It then asks a few quick questions: how many years of experience to mention, whether you'd relocate, and anything worth mentioning that isn't on your resume. You can also share an application email you like, and Claude will copy its format.

- **In Claude Code**, this is saved automatically.
- **In the Claude apps**, Claude sends you a personal copy of the skill with your resume inside, to save in place of the generic one.

After that, just paste a job description each time.

## What's inside

```
.claude-plugin/marketplace.json           # marketplace catalog
plugins/tailor-job-application/
  .claude-plugin/plugin.json              # plugin manifest
  skills/tailor-job-application/
    SKILL.md                              # the workflow Claude follows
    scripts/render_resume.py              # resume JSON → PDF (uses Chrome/Chromium/Edge or Playwright)
    references/default_email_template.md  # default email format
    examples/                             # example resume and profile (made-up data)
```

## Privacy

Your resume and contact details live only in your `profile/` folder: on your computer in Claude Code, or inside your personal copy of the skill in the Claude apps. `.gitignore` excludes `profile/`, so they won't be committed if you fork this repo.

## License

MIT
