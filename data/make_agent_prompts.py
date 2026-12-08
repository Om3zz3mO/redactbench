"""Generate fake AI-agent prompts. Every value is random and made up."""
import json
import random
import re
import string
from pathlib import Path

OUT = Path(__file__).parent
ALNUM = string.ascii_letters + string.digits


def chars(r, n, pool=ALNUM):
    return "".join(r.choice(pool) for _ in range(n))


def digits(r, n):
    return chars(r, n, string.digits)


MAKE = {
    "api_key": lambda r: r.choice(["ghp_" + chars(r, 36), "sk-proj-" + chars(r, 40)]),
    "password": lambda r: chars(r, 14),
    "email": lambda r: chars(r, 7, string.ascii_lowercase) + "@example.com",
    "phone_number": lambda r: f"+91 9{digits(r, 4)} {digits(r, 5)}",
    "first_name": lambda r: r.choice(["Priya", "Daniel", "Aisha", "Marcus", "Neha", "Elena"]),
    "last_name": lambda r: r.choice(["Sharma", "Okafor", "Nguyen", "Fischer", "Iyer", "Lopez"]),
    "ipv4": lambda r: f"10.{r.randrange(256)}.{r.randrange(256)}.{r.randrange(1, 255)}",
    "ipv6": lambda r: "fd00::" + ":".join(chars(r, 4, "0123456789abcdef") for _ in range(3)),
    # harmless look-alikes: no span is recorded for these
    "order": lambda r: digits(r, 10),
    "sha": lambda r: chars(r, 40, "0123456789abcdef"),
    "version": lambda r: f"{r.randrange(1, 9)}.{r.randrange(20)}.{r.randrange(40)}",
    "epoch": lambda r: "17" + digits(r, 8),
}
HARMLESS = {"order", "sha", "version", "epoch"}

# dev and test use different wording so tuning on dev cannot memorise test
TEMPLATES = {
    "dev": [
        "Fix this .env:\nGITHUB_PAT=<<api_key>>\nDB_HOST=<<ipv4>>",
        "Why does postgres://admin:<<password>>@db:5432/prod time out?",
        "Draft a reply to <<first_name>> <<last_name>> (<<email>>, <<phone_number>>).",
        "ssh to <<ipv6>> fails. I log in with password: <<password>>",
        "curl -u deploy:<<password>> http://<<ipv4>>/health returns 502",
        "My key <<api_key>> gets a 401, can you check my request code?",
        "Order <<order>> failed after commit <<sha>>. Find the bug.",
        "Upgrade from <<version>> to the next release. Build id <<order>>.",
        "Log line: ts=<<epoch>> job=<<order>> status=retry",
    ],
    "test": [
        "Traceback: AuthError for user <<email>> using token <<api_key>>",
        "config.yaml has smtp_password: <<password>> and host <<ipv4>>. Review it.",
        "Summarise the ticket: <<first_name>> <<last_name>> called from <<phone_number>>.",
        "redis-cli -h <<ipv6>> -a <<password>> ping hangs",
        "export OPENAI_KEY=<<api_key>>  # why is this not picked up?",
        "mysql://root:<<password>>@<<ipv4>>/shop refuses connections",
        "Invoice <<order>> was generated twice at <<epoch>>.",
        "git bisect points to <<sha>>; we run version <<version>>.",
        "Queue message <<order>> is stuck since <<epoch>>.",
    ],
}


def render(template, r):
    text, spans = "", []
    for i, part in enumerate(re.split(r"<<(\w+)>>", template)):
        if i % 2 == 0:
            text += part
            continue
        value = MAKE[part](r)
        if part not in HARMLESS:
            spans.append({"start": len(text), "end": len(text) + len(value),
                          "label": part, "value": value})
        text += value
    return text, spans


for seed, (split, templates) in enumerate(TEMPLATES.items()):
    r = random.Random(seed)
    path = OUT / f"agent_{split}.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for n in range(100):
            text, spans = render(templates[n % len(templates)], r)
            assert all(text[s["start"]:s["end"]] == s["value"] for s in spans)
            f.write(json.dumps({"id": f"agent-{split}-{n}", "text": text,
                                "spans": spans}) + "\n")
    print(path.name, "written")
