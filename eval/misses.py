"""Show missed items per label.  Usage: python eval/misses.py GOLD PRED"""
import sys
from collections import Counter, defaultdict

from score import IGNORED, load

count, examples = Counter(), defaultdict(list)
for row, p in zip(load(sys.argv[1]), load(sys.argv[2]), strict=True):
    hidden = {i for s, e in p["pred"] for i in range(s, e)}
    text = row["text"]
    for g in row["spans"]:
        s, e = g["start"], g["end"]
        if g["label"] in IGNORED:
            continue
        if all(i in hidden or text[i].isspace() for i in range(s, e)):
            continue
        count[g["label"]] += 1
        if len(examples[g["label"]]) < 3:
            examples[g["label"]].append(f"{text[max(0, s - 40):s]}>>{text[s:e]}<<")

wanted = ("password api_key pin cvv http_cookie account_number bank_routing_number "
          "customer_id employee_id medical_record_number phone_number ipv6").split()
for label in sorted(wanted, key=lambda x: -count[x]):
    print(f"\n{label}: {count[label]} missed")
    for ex in examples[label]:
        print("  ", repr(ex))
