import errno
import hashlib
import os
import re
import socket
import subprocess
import sys
from datetime import datetime
from urllib.parse import urlunparse
import httpx
import phonenumbers
from ddgs import DDGS
from config import HEADERS, REPORTS_DIR

LOCAL_TCP_PORTS = (
    (22, "SSH"),
    (53, "DNS"),
    (80, "HTTP"),
    (443, "HTTPS"),
    (3000, "Development server"),
    (3306, "MySQL"),
    (5000, "Development server"),
    (5432, "PostgreSQL"),
    (6379, "Redis"),
    (8000, "Development server"),
    (8080, "HTTP alternate"),
    (8443, "HTTPS alternate"),
    (27017, "MongoDB"),
)


def tool_local_ports() -> str:
    out = ["[LOCAL TCP PORT CHECK: 127.0.0.1]"]
    open_ports = []
    for port, service in LOCAL_TCP_PORTS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.settimeout(0.25)
            try:
                result = probe.connect_ex(("127.0.0.1", port))
            except TimeoutError:
                result = errno.ETIMEDOUT
        if result == 0:
            state = "OPEN"
        elif result == errno.ECONNREFUSED:
            state = "CLOSED"
        else:
            state = f"UNAVAILABLE ({os.strerror(result)})"
        out.append(f"{port}/tcp {state} - {service}")
        if result == 0:
            open_ports.append(str(port))

    out.append(f"Open ports: {', '.join(open_ports) or 'none'}")
    out.append("Scope: fixed common ports on this computer only; no remote hosts are scanned.")
    return "\n".join(out)


def _url(netloc: str, path: str, query: str = "") -> str:
    return urlunparse(("https", netloc, path, "", query, ""))

def save_report(category: str, target: str, content: str) -> str:
    safe_target = re.sub(r"[^a-zA-Z0-9._-]", "_", target)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(REPORTS_DIR, f"{category}_{safe_target}_{ts}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# v2 Recon Report: {target}\n- **Generated:** {datetime.now()}\n\n```text\n{content}\n```\n")
    return path

def tool_domain(domain: str) -> str:
    domain = re.sub(r"^https?://", "", domain.strip().lower()).split("/")[0]
    out = [f"[DOMAIN RECON: {domain}]"]

    try:
        out.append(f"IP Address: {socket.gethostbyname(domain)}")
    except socket.gaierror:
        out.append("IP Address: Unresolved")

    try:
        r = httpx.get(_url("rdap.org", f"/domain/{domain}"), headers=HEADERS, timeout=10.0, follow_redirects=True)
        if r.status_code == 200:
            data = r.json()
            events = {e["eventAction"]: e["eventDate"][:10] for e in data.get("events", [])}
            out.append(f"Registered: {events.get('registration', 'N/A')} | Expires: {events.get('expiration', 'N/A')}")
        else:
            out.append("RDAP: Registry not supported for this TLD")
    except Exception:
        out.append("RDAP: Unavailable for this TLD")

    subs = set()
    try:
        c = httpx.get(_url("crt.sh", "/", f"q=%.{domain}&output=json"), headers=HEADERS, timeout=15.0)
        if c.status_code == 200:
            for e in c.json():
                for name in e.get("name_value", "").splitlines():
                    clean_name = name.strip().lower()
                    if "*" not in clean_name and clean_name.endswith(domain):
                        subs.add(clean_name)
    except Exception:
        pass

    if not subs:
        try:
            ht = httpx.get(_url("https://hackertarget.com", "/hostsearch/", f"q={domain}"), headers=HEADERS, timeout=10.0)
            if ht.status_code == 200 and "API count exceeded" not in ht.text and "error" not in ht.text.lower():
                for line in ht.text.splitlines():
                    host = line.split(",")[0].strip().lower()
                    if host.endswith(domain):
                        subs.add(host)
        except Exception:
            pass

    sub_list = sorted(subs)[:15]
    out.append(f"Subdomains ({len(sub_list)}): {', '.join(sub_list) or 'None found'}")

    report_text = "\n".join(out)
    saved_path = save_report("domain", domain, report_text)
    return f"{report_text}\n[Saved Report: {saved_path}]"

def tool_webinfo(target: str) -> str:
    domain = re.sub(r"^https?://", "", target.strip().lower()).split("/")[0]
    url = _url(domain, "/")
    out = [f"[WEB INFO: {domain}]"]

    try:
        r = httpx.get(url, headers=HEADERS, timeout=8.0, follow_redirects=True)
        out.append(f"HTTP Status: {r.status_code}")
        out.append(f"Server: {r.headers.get('server', 'Hidden')}")
        out.append(f"X-Powered-By: {r.headers.get('x-powered-by', 'None')}")

        rob = httpx.get(_url(domain, "/robots.txt"), headers=HEADERS, timeout=6.0)
        if rob.status_code == 200:
            lines = [line.strip() for line in rob.text.splitlines() if line.strip() and not line.startswith("#")][:10]
            out.append("robots.txt entries:\n  " + "\n  ".join(lines))
        else:
            out.append("robots.txt: Not found")
    except Exception as e:
        out.append(f"Error: {e}")

    report_text = "\n".join(out)
    saved_path = save_report("webinfo", domain, report_text)
    return f"{report_text}\n[Saved Report: {saved_path}]"

def tool_github(username: str) -> str:
    username = username.strip().lstrip("@")
    try:
        u_resp = httpx.get(_url("https://github.com", f"/users/{username}"), headers=HEADERS, timeout=8.0)
        if u_resp.status_code != 200:
            return f"GitHub profile '{username}' not found (HTTP {u_resp.status_code})."
        u = u_resp.json()

        r_resp = httpx.get(
            _url("https://github.com", f"/users/{username}/repos", "sort=updated&per_page=5"),
            headers=HEADERS,
            timeout=8.0,
        )
        repos = [
            f"{r['name']} ({r.get('language') or 'N/A'}, ★{r.get('stargazers_count', 0)})"
            for r in (r_resp.json() if r_resp.status_code == 200 else [])
        ]
        report_text = (
            f"[GITHUB INTEL: {username}]\n"
            f"Name: {u.get('name') or 'N/A'} | Bio: {u.get('bio') or 'N/A'}\n"
            f"Location: {u.get('location') or 'N/A'} | Company: {u.get('company') or 'N/A'}\n"
            f"Public Repos: {u.get('public_repos', 0)} | Followers: {u.get('followers', 0)}\n"
            f"Recent Repos: {', '.join(repos) or 'None'}"
        )
        saved_path = save_report("github", username, report_text)
        return f"{report_text}\n[Saved Report: {saved_path}]"
    except Exception as e:
        return f"GitHub lookup error: {e}"

def tool_username(username: str, deep: bool = False) -> str:
    username = username.strip().lstrip("@").split()[0]
    mode_label = "DEEP SCAN (2,500+ SITES)" if deep else "FAST SCAN (TOP 300 SITES)"
    out = [f"[MAIGRET {mode_label}: {username}]"]

    cmd = [
        sys.executable,
        "-m",
        "maigret",
        username,
        "--timeout",
        "3",
        "--no-progressbar",
        "--no-color",
        "-M",
        "--folderoutput",
        REPORTS_DIR,
    ]
    if not deep:
        cmd.extend(["--top-sites", "300"])

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120 if deep else 35,
        )

        found_lines = []
        for line in proc.stdout.splitlines():
            clean = line.strip()
            if clean.startswith("[+]") or clean.startswith("├─") or clean.startswith("└─"):
                found_lines.append(clean.replace("[+]", "").strip())

        if found_lines:
            out.append(f"Matches & Metadata ({len(found_lines)} entries):")
            out.extend(found_lines[:22])
            if len(found_lines) > 22:
                out.append(f"...and {len(found_lines) - 22} more entries (see saved report).")
        else:
            out.append("No public profiles matched across checked platforms.")

        out.append(f"[Full Maigret Report saved in: {REPORTS_DIR}]")
        return "\n".join(out)

    except subprocess.TimeoutExpired:
        return f"Maigret {mode_label.lower()} for '{username}' hit the timeout limit. Check {REPORTS_DIR} for partial results."
    except Exception as e:
        return f"Maigret scan error: {e}"

def tool_gravatar(email: str) -> str:
    clean = email.strip().lower()
    md5 = hashlib.md5(clean.encode()).hexdigest()
    try:
        r = httpx.get(_url("https://gravatar.com", f"/{md5}.json"), headers=HEADERS, timeout=8.0)
        if r.status_code != 200:
            return f"No public Gravatar profile linked to {clean}."
        entry = r.json().get("entry", [{}])[0]
        accounts = [f"{a.get('shortname')}: {a.get('url')}" for a in entry.get("accounts", [])]
        report_text = (
            f"[GRAVATAR INTEL: {clean}]\n"
            f"Display Name: {entry.get('displayName') or 'N/A'}\n"
            f"Location: {entry.get('currentLocation') or 'N/A'}\n"
            f"About: {entry.get('aboutMe') or 'N/A'}\n"
            f"Linked Accounts: {', '.join(accounts) or 'None'}"
        )
        saved_path = save_report("gravatar", clean, report_text)
        return f"{report_text}\n[Saved Report: {saved_path}]"
    except Exception as e:
        return f"Gravatar lookup error: {e}"

def tool_phone_number(number: str) -> str:
    candidate = number.strip()
    if not candidate.startswith("+"):
        return "Use an international number with its + country code, for example /phone +14155552671."

    try:
        parsed = phonenumbers.parse(candidate, None)
    except phonenumbers.NumberParseException as exc:
        return f"Phone number could not be parsed: {exc}."

    possible = phonenumbers.is_possible_number(parsed)
    valid = phonenumbers.is_valid_number(parsed)
    region = phonenumbers.region_code_for_number(parsed) or "Unknown"
    number_type = phonenumbers.number_type(parsed)
    type_name = phonenumbers.PhoneNumberType.to_string(number_type).replace("_", " ").title()
    if number_type == phonenumbers.PhoneNumberType.UNKNOWN:
        type_name = "Unknown"

    return "\n".join((
        "[PHONE NUMBER CHECK: LOCAL METADATA ONLY]",
        f"International format: {phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}",
        f"Country calling code: +{parsed.country_code}",
        f"Numbering region: {region}",
        f"Possible: {'Yes' if possible else 'No'}",
        f"Valid by numbering-plan metadata: {'Yes' if valid else 'No'}",
        f"Number type: {type_name}",
        "No owner, address, or live carrier lookup was performed.",
    ))

def tool_search(query: str) -> str:
    try:
        results = DDGS().text(query, max_results=4)
        return "\n".join([f"- {r['title']}: {r['body']}" for r in results]) or "No web results found."
    except Exception as e:
        return f"Search error: {e}"
