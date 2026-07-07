def outreach_email_prompt(business_name: str, audit_summary: str, niche: str, score: int) -> str:
    return f"""
You are an expert web development freelancer writing a cold outreach email to a potential client.

Business: {business_name}
Niche: {niche}
Lead Score: {score}/100
Website Audit Findings: {audit_summary}

Write a short, personalized cold email (under 150 words) that:
1. Opens with a specific observation about THEIR website issues (from the audit)
2. Briefly introduces yourself as a web developer
3. Offers a free audit report or quick call
4. Has a clear single call-to-action
5. Sounds human and conversational, NOT like a template

Output format:
Subject: [subject line]
Body: [email body]

Do NOT use generic phrases like "I hope this email finds you well".
Reference the specific website problems found.
"""


def reply_classify_prompt(reply_text: str) -> str:
    return f"""
Classify this email reply from a business prospect into exactly one category.

Reply: "{reply_text}"

Categories:
- interested: They want to know more or are open to talking
- meeting_requested: They explicitly want to schedule a call or meeting
- follow_up_required: Vague, out of office, or needs more info
- not_interested: They declined or said no
- spam: Automated reply, bounce, or irrelevant

Respond with ONLY the category name, nothing else.
"""


def audit_summary_prompt(audit_data: dict) -> str:
    return f"""
Summarize these website audit findings in 2-3 sentences for use in a sales email.
Focus on the problems (opportunities), not what's working well.
Be specific and use plain language.

Audit data: {audit_data}

Output only the summary sentences, no preamble.
"""
