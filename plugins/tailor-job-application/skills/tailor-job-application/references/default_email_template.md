# Default email template

Use this when the user's profile has no `email_template.md` of its own. Fill the `<...>` parts from the job description, the tailored resume and `profile.json`. Keep the body to about 130–180 words. The tone is plain, direct and factual, with no sales language ("strong match", "passionate", "I am writing to express my interest").

Subject: `Application for <Job Title> – <Name>`. Add ` (<Job ID>)` at the end if the job description gives one.

```
<greeting from profile, default "Dear Hiring Team,">

I'd like to apply for the <Job Title> role with <Company> in <City> (<Job ID label>: <Job ID>). <experience_line from profile> <Optional: one credential that clearly relates to this company or role.>

My work covers <the 2–3 areas of their work this job cares about most>. <1–2 sentences naming concrete projects from the tailored resume that match the job.> <One sentence on the tools the job asks for that they have.> <Optional: one sentence on a relevant strength, e.g. a research or testing background.>

I'm currently based in <home_city> and open to relocating to <City>.

My updated resume is attached, and you can view my work here:
<label>: <full url>
<label>: <full url>

Thank you for your time. I look forward to hearing from you.

<sign_off>
<name>
<phone>
```

## How to fill it in

- **Opening paragraph:** leave out `in <City>` if the job is remote or no location is given. Leave out the brackets if there's no job ID, and use the job description's own label for it ("JP ID", "Req ID" and so on).
- **"My work covers" paragraph:** describe the work in words and leave the metrics to the resume. Use only facts from the tailored resume or the profile's `extra_facts`, and only tools the user has.
- **Relocation line:** include it only when `open_to_relocate` is true and the job is somewhere other than `home_city` and the places in `no_relocation_line_for`. Otherwise leave the line out.
- **Links:** one per line, with the full URL written out, in the order given in `profile.links`.
