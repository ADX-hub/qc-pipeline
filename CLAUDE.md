# Project rules for Claude Code

- Each SOP rule is one function in the client's QC script, listed in CHECKS.
- Every finding must include rule, order_id, va, severity and a specific message.
- Never edit files in clients/*/ data folders.
- Secrets (webhook URLs, DB passwords) live in .env, never in code.
- After any change, run `python run_all.py` and show the output.
