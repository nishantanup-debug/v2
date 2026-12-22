import re
from recon_tools import (
    tool_domain,
    tool_github,
    tool_username,
    tool_gravatar,
    tool_search,
    tool_webinfo,
    tool_local_ports,
    tool_phone_number,
)
from dev_tools import vibe_code

HELP_TEXT = (
    "ACTIVE DIRECTIVES:\n"
    "• /domain <site> — IP, RDAP & Subdomains\n"
    "• /web <site> — HTTP Headers & robots.txt\n"
    "• /user <handle> — Fast Maigret Scan (300 sites)\n"
    "• /userdeep <handle> — Deep Maigret Scan (2,500+ sites)\n"
    "• /gh <user> — GitHub Profile & Repos\n"
    "• /email <addr> — Gravatar OSINT\n"
    "• /phone <+country-code number> — Local phone-number validation and numbering metadata\n"
    "• /search <query> — Live Web Search\n"
    "• /localports — Check common TCP ports on this computer only\n"
    "• /code <task> — Generate & Run Python Script\n"
    "• /clear — Purge Memory"
)

def route_intent(text: str):
    t = text.strip()
    low = t.lower()

    if low in {"/help", "help", "commands"}:
        return "SYSTEM HELP", HELP_TEXT
    if low == "/localports":
        return "LOCAL PORT CHECK", tool_local_ports()
    if low in {"check local ports", "show local ports"}:
        return "LOCAL PORT CHECK", tool_local_ports()
    if low.startswith("/domain "):
        return "DOMAIN RECON", tool_domain(t.split(" ", 1)[1])
    if low.startswith("/userdeep "):
        return "DEEP USERNAME INTEL", tool_username(t.split(" ", 1)[1], deep=True)
    if low.startswith("/user "):
        return "USERNAME SCAN", tool_username(t.split(" ", 1)[1], deep=False)
    if low.startswith("/gh "):
        return "GITHUB INTEL", tool_github(t.split(" ", 1)[1])
    if low.startswith("/email "):
        return "EMAIL OSINT", tool_gravatar(t.split(" ", 1)[1])
    if low.startswith("/phone "):
        return "PHONE NUMBER CHECK", tool_phone_number(t.split(" ", 1)[1])
    if low.startswith("/search "):
        return "WEB SEARCH", tool_search(t.split(" ", 1)[1])
    if low.startswith("/web "):
        return "WEB INFO", tool_webinfo(t.split(" ", 1)[1])
    if low.startswith("/code "):
        return "VIBE CODER", vibe_code(t.split(" ", 1)[1])

    # Natural voice triggers
    domain_match = re.search(r"(?:scan|recon|check|lookup)\s+(?:domain|site|website)\s+([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", low)
    if domain_match:
        return "DOMAIN RECON", tool_domain(domain_match.group(1))

    gh_match = re.search(r"(?:github|gh)\s+(?:user|profile|lookup|for)?\s*@?([a-zA-Z0-9-]+)", low)
    if gh_match:
        return "GITHUB INTEL", tool_github(gh_match.group(1))

    user_match = re.search(r"(?:username|handle)\s+(?:check|scan|for)?\s*@?([a-zA-Z0-9_.-]+)", low)
    if user_match:
        return "USERNAME SCAN", tool_username(user_match.group(1), deep="deep" in low)

    email_match = re.search(r"([a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+)", low)
    if email_match and any(w in low for w in ["check", "scan", "gravatar", "email", "osint", "lookup"]):
        return "EMAIL OSINT", tool_gravatar(email_match.group(1))

    phone_match = re.search(
        r"(?:check|validate|recon)\s+(?:this\s+)?(?:phone|telephone|mobile)\s*(?:number)?\s*(?::|is)?\s*(\+\d[\d\s().-]{5,})",
        t,
        flags=re.IGNORECASE,
    )
    if phone_match:
        return "PHONE NUMBER CHECK", tool_phone_number(phone_match.group(1).strip())

    if any(low.startswith(p) for p in ["search ", "search for ", "look up ", "latest news on "]):
        q = re.sub(r"^(search for|search|look up|latest news on)\s+", "", t, flags=re.IGNORECASE)
        return "WEB SEARCH", tool_search(q)

    if any(low.startswith(p) for p in ["write a python script", "write code", "vibe code", "create a script"]):
        return "VIBE CODER", vibe_code(t)

    return None, None
