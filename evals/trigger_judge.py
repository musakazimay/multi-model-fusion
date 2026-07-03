import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor

desc = open(sys.argv[1], encoding="utf-8").read().strip()
evals = json.load(open(sys.argv[2], encoding="utf-8"))
model = sys.argv[3]
runs = int(sys.argv[4]) if len(sys.argv) > 4 else 3

PROMPT = """You are testing a Claude skill's trigger description. Below is the skill's description, then a user query. Based ONLY on the description, would Claude activate/consult this skill for this query? Skills should trigger for tasks matching the description but NOT for superficially-similar queries that actually need something else. Answer with EXACTLY one word: TRIGGER or NO_TRIGGER.

SKILL DESCRIPTION:
{desc}

USER QUERY:
{query}

Answer (one word):"""

def one_call(query):
    p = subprocess.run(
        ["claude", "-p", PROMPT.format(desc=desc, query=query), "--model", model],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={k: v for k, v in os.environ.items() if k != "CLAUDECODE"},
    )
    out = (p.stdout or "").strip().upper()
    return "NO_TRIGGER" not in out and "TRIGGER" in out

def judge(item):
    votes = [one_call(item["query"]) for _ in range(runs)]
    triggered = sum(votes) > runs / 2
    return {"query": item["query"], "should": item["should_trigger"], "got": triggered, "rate": f"{sum(votes)}/{runs}"}

with ThreadPoolExecutor(max_workers=6) as ex:
    results = list(ex.map(judge, evals))

correct = sum(1 for r in results if r["should"] == r["got"])
fp = [r for r in results if r["got"] and not r["should"]]
fn = [r for r in results if not r["got"] and r["should"]]
print(f"ACCURACY: {correct}/{len(results)}")
print(f"False positives (fazla tetikleme): {len(fp)}")
print(f"False negatives (kacirma): {len(fn)}")
print()
for r in results:
    mark = "OK" if r["should"] == r["got"] else "!!"
    print(f"{mark} should={str(r['should']):5} got={str(r['got']):5} [{r['rate']}] {r['query'][:72]}")
