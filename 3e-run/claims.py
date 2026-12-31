#!/usr/bin/env python3
"""Start claims, watch them, read and decide their gates, and score them against the answer key.

Run it from your seat folder (ClaimCase-<seat>). It finds the folders, the case, the entity and the bucket by
their names (CONFIG.md) and reads only what the contracts fix, so it works on any build of this exercise.

  python3 3e-run/claims.py start  <batch> <label>,<scenario>[,<discrepancy>[,<profile>[,<seed>]]] ...
  python3 3e-run/claims.py start  <batch> --file batch.json       {"label": ["scenario", "discrepancy", "profile", seed]}
                                                                  a fixed build is a new batch: give it a new name
  python3 3e-run/claims.py watch  <batch> [seconds]               until all are finished or at a gate; at most 600 s
  python3 3e-run/claims.py gate   <claim>                         what the reviewer has while the task is open
  python3 3e-run/claims.py decide <claim> <Proceed|Refuse|Approve|Deny> "<reason>" [--settlement confirmed.json]
                                                                  the file holds overrides[] and finalNetPayable
  python3 3e-run/claims.py score  <batch>                         only after the batch: it reads the answer key
  python3 3e-run/claims.py pair   <claim> <claim>                 two claims of one profile and seed, every figure

`decide` sends the reason you type, and it can reach the claimant's letter: state only what the record shows.
`score` marks what it can prove. LOOK means a check failed; READ is yours: does the owner's text name the planted
problem, and does the letter say what the key asks? Break a claim's record on purpose once and see `score` fail.
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

try:
    sys.stdout.reconfigure(errors="replace")   # a cp1252 console must not crash on a name
except AttributeError:
    pass


def command():
    """How to call uip. On Windows its shim is a .cmd file, which re-reads & and | inside a JSON argument,
    so node runs the CLI's own entry script there (CONFIG.md, *Windows*)."""
    if os.name != "nt":
        return [shutil.which("uip") or "uip"]
    root = subprocess.run([shutil.which("npm.cmd") or "npm.cmd", "root", "-g"], capture_output=True, text=True).stdout.strip()
    return [shutil.which("node") or "node", str(pathlib.Path(root) / "@uipath" / "cli" / "dist" / "index.js")]


UIP = []
HOME = pathlib.Path("3e-run/claims")
OWNER_COLUMN = {"Eligibility": "eligibilityChecksJson", "Coverage": "coverageChecksJson",
                "Credibility": "credibilityChecksJson", "Payout": "payoutChecksJson"}
POLICY_CHECKS = {"policy_status", "identity_match", "address_match", "coverage_period"}   # BR-40
CURRENCIES = "SGD|EUR|RON|HKD|AUD|INR"                                                    # PDD section 12
OUTCOMES = {"Eligibility review": ("Proceed", "Refuse"), "Claim review": ("Approve", "Deny")}


class NoAnswer(RuntimeError):
    """The command may or may not have done its work."""


def uip(*args, tries=2, timeout=90):
    if not UIP:
        UIP.extend(command())
    error, silent = "", False
    for _ in range(tries):
        try:
            out = subprocess.run([*UIP, *args, "--output", "json"], capture_output=True, text=True, encoding="utf-8", timeout=timeout).stdout
            answer = json.loads(out[out.index("{"):])
            if answer.get("Result") == "Success":
                return answer.get("Data")
            error, silent = f"{answer.get('Message', '')} {answer.get('Instructions', '')}".strip(), False
        except (subprocess.TimeoutExpired, ValueError) as e:
            error, silent = str(e), True
    raise (NoAnswer if silent else RuntimeError)(f"uip {' '.join(args[:4])}: {error[:400]}")


def rows(data):
    """A list, whatever the command wraps it in."""
    if isinstance(data, list):
        return data
    return next((v for v in (data or {}).values() if isinstance(v, list)), [])


def low(record):
    """The API answers PascalCase, the contracts are camelCase: compare names in lower case."""
    return {k.lower(): v for k, v in (record or {}).items()}


def parsed(value):
    try:
        return json.loads(value) if isinstance(value, str) else value
    except ValueError:
        return None


class Seat:
    def __init__(self):
        name = pathlib.Path.cwd().name
        if not name.startswith("ClaimCase-"):
            sys.exit("run this from your seat folder, ClaimCase-<seat>")
        self.name, entity = name, "claimcase" + name[len("ClaimCase-"):].lower()
        folders = {f["Name"]: f["Key"] for f in rows(uip("or", "folders", "list", "--all", "--limit", "500"))}
        missing = [n for n in (name, name + "-Deploy") if n not in folders]
        if missing:
            sys.exit(f"no Orchestrator folder {' or '.join(missing)}: is the solution deployed, and is this the right login?")
        self.folder, self.deploy = folders[name], folders[name + "-Deploy"]
        processes = rows(uip("or", "processes", "list", "--folder-key", self.deploy, "--limit", "100"))
        case = [p for p in processes if ".Case." in (p.get("ProcessKey") or "")]
        if len(case) != 1:
            sys.exit(f"expected one case in {name}-Deploy, found {len(case)}")
        self.package, self.release, self.version = case[0]["ProcessKey"], case[0]["Key"], case[0]["ProcessVersion"]
        found = {e["Name"].lower(): e.get("ID") or e.get("Id") for e in rows(uip("df", "entities", "list", "--folder-key", self.folder))}
        self.entity = found.get(entity) or sys.exit(f"no entity {entity} in {name}")

    def instances(self):
        found = {}
        for x in rows(uip("maestro", "case", "instances", "list", "--folder-key", self.deploy, "--package-id", self.package, "--limit", "500")):
            ref = x.get("ExternalId") or ""
            found[ref if ref.startswith("PCL-") else "PCL-" + ref] = x      # shows without PCL- for its first seconds
        return found

    def incidents(self, instance):
        return rows(uip("maestro", "case", "instances", "incidents", instance, "--folder-key", self.deploy))

    def tasks(self):
        return rows(uip("tasks", "list", "--folder-key", self.folder, "--limit", "500"))

    def record(self, claim):
        body = {"filterGroup": {"logicalOperator": 0, "queryFilters": [{"fieldName": "claimId", "operator": "=", "value": claim}]}}
        hit = rows(uip("df", "records", "query", self.entity, "--folder-key", self.folder, "--limit", "5", "--body", json.dumps(body)))
        return low(uip("df", "records", "get", self.entity, low(hit[0])["id"], "--folder-key", self.folder)) if hit else {}

    def letters(self, claim):
        if not hasattr(self, "mail"):
            self.mail = next((e.get("ID") or e.get("Id") for e in rows(uip("df", "entities", "list")) if e["Name"] == "ClaimCorrespondence"), None)
        body = {"filterGroup": {"logicalOperator": 0, "queryFilters": [{"fieldName": "claimId", "operator": "=", "value": claim}]}}
        return [low(x) for x in rows(uip("df", "records", "query", self.mail, "--limit", "50", "--body", json.dumps(body)))] if self.mail else []

    def key(self, claim):
        target = HOME / "keys" / f"{claim}-claim.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            if not hasattr(self, "bucket"):
                self.bucket = next(b["Key"] for b in rows(uip("or", "buckets", "list", "--folder-key", self.folder, "--limit", "50")) if b["Name"] == "Claims")
            uip("or", "bucket-files", "download", self.bucket, target.name, "--folder-key", self.folder, "-d", str(target))
        return json.loads(target.read_text(encoding="utf-8"))


def batch_file(batch):
    return HOME / f"{batch}.json"


def load(batch):
    if not batch_file(batch).exists():
        sys.exit(f"no batch {batch}: {batch_file(batch)} does not exist")
    return json.loads(batch_file(batch).read_text(encoding="utf-8"))


def save(batch, claims):
    HOME.mkdir(parents=True, exist_ok=True)
    batch_file(batch).write_text(json.dumps(claims, indent=1), encoding="utf-8")


def settle_names(batch, claims, instances):
    """A claim shows its number late: fill in the ones `start` could not read yet."""
    by_instance = {x["InstanceId"].lower(): ref for ref, x in instances.items()}
    late = [c for c in claims.values() if c["claim"] in ("?", "PCL-") and by_instance.get(c["instance"].lower(), "PCL-") != "PCL-"]
    for c in late:
        c["claim"] = by_instance[c["instance"].lower()]
    if late:
        save(batch, claims)


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))      # PowerShell writes a byte order mark


def mine(tasks, instance):
    """A task names no claim: its CreatorJobKey is the case instance."""
    return [t for t in tasks if (t.get("CreatorJobKey") or "").lower() == instance.lower()]


def gate_of(task):
    return "Eligibility review" if task["Title"].lower().startswith("elig") else "Claim review"


def start(seat, batch, specs):
    names = ("scenario", "discrepancy", "profileId", "seed")
    done = load(batch) if batch_file(batch).exists() else {}
    wanted = {label: dict(zip(names, [str(v) for v in values] + [""] * 4)) for label, values in specs.items()}
    other = [l for l in wanted if l in done and (done[l].get("version") != seat.version or any(done[l].get(k, "") != wanted[l][k] for k in names))]
    if other:
        sys.exit(f"batch {batch} already holds {', '.join(other)} with another case version or other inputs (the case is now {seat.version}). Nothing was started: use a new batch name")
    for label in wanted:
        if label in done:
            print(f"{label:16} {done[label]['claim']} already in this batch, not started again")
    lock = threading.Lock()

    def one(label):
        entry, problem = {"claim": "?", "instance": "", "version": seat.version, **wanted[label]}, None
        try:
            entry["instance"] = uip("maestro", "case", "process", "run", f"{seat.package}:{seat.version}", seat.deploy, "--release-key", seat.release,
                                    "--inputs", json.dumps(wanted[label]), tries=1)["JobKey"]       # never retried: a retry could start the claim twice
        except NoAnswer as e:
            problem = f"NO ANSWER, it may have started: look at the case's newest instances, then remove {label} from {batch_file(batch)} if it did not. {e}"
        except RuntimeError as e:
            print(f"{label:16} NOT STARTED, {e}")
            return None
        with lock:                       # written at once: whatever fails next, a second start must know this claim exists
            done[label] = entry
            save(batch, done)
        if problem:
            print(f"{label:16} {problem}")
            return None
        return label
    todo = [l for l in wanted if l not in done]
    with ThreadPoolExecutor(6) as pool:
        started = [x for x in pool.map(one, todo) if x]
    for _ in range(12):
        settle_names(batch, done, seat.instances())
        if all(done[l]["claim"] != "?" for l in started):
            break
        time.sleep(3)
    wrong = False
    for label in started:
        got = parsed((uip("or", "jobs", "get", done[label]["instance"]) or {}).get("InputArguments")) or {}
        bad = {k: got.get(k) for k in names if str(got.get(k) or "") != wanted[label][k]}
        wrong = wrong or bool(bad)
        print(f"{label:16} {done[label]['claim']} v{seat.version} " + (f"INPUTS WRONG {bad}" if bad else "inputs ok"))
    return wrong or len(started) < len(todo)


def watch(seat, batch, seconds):
    claims, end = load(batch), time.time() + seconds
    while True:
        instances, tasks = seat.instances(), seat.tasks()
        settle_names(batch, claims, instances)
        state = {}
        for label, c in claims.items():
            i = next((x for x in instances.values() if x["InstanceId"].lower() == c["instance"].lower()), {})
            open_ = [t for t in mine(tasks, c["instance"]) if not t.get("IsCompleted")]
            state[label] = f"waiting: {gate_of(open_[0])}" if open_ else i.get("LatestRunStatus", "?")
        busy = [l for l, s in state.items() if s in ("Running", "Pending", "?")]
        if not busy or time.time() > end:
            break
        time.sleep(15)
    for label, s in state.items():
        print(f"{label:16} {claims[label]['claim']} {s}")
    print("still running: " + (", ".join(busy) or "none"))


def open_gate(seat, claim):
    instance = seat.instances().get(claim)
    if not instance:
        sys.exit(f"no case instance for {claim}")
    open_ = [t for t in mine(seat.tasks(), instance["InstanceId"]) if not t.get("IsCompleted")]
    if len(open_) != 1:
        sys.exit(f"{claim} has {len(open_)} open tasks")
    return open_[0], seat.record(claim)


def gate(seat, claim):
    task, record = open_gate(seat, claim)
    broken = [k for k, v in record.items() if k.endswith("json") and v and parsed(v) is None]
    print(f"{claim}: {task['Title']}, task {task['Id']}, choose {' or '.join(OUTCOMES[gate_of(task)])}")
    print("columns that do not parse: " + (", ".join(broken) or "none"))
    for k, v in sorted(record.items()):
        print(f"  {k}: {str(v)[:300]}")


def decide(seat, claim, outcome, reason, settlement):
    task, record = open_gate(seat, claim)
    stage = gate_of(task)
    if outcome not in OUTCOMES[stage]:
        sys.exit(f"{stage} takes {' or '.join(OUTCOMES[stage])}")
    if not reason.strip():
        sys.exit("a reason is required")
    # --data replaces the whole payload: send the three identifiers back with the outputs (contracts/review-task.md)
    data = {"recordId": record["id"], "claimId": claim, "triggerStage": stage, "reviewDecision": outcome, "reviewerNotes": reason,
            "reviewedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    current = low(uip("tasks", "data", "get", str(task["Id"]), "--folder-key", seat.folder))
    data["triggerStage"] = current.get("triggerstage") or stage
    if outcome == "Approve":
        if settlement:
            given = read_json(settlement)
            overrides, net = given.get("overrides") or [], given.get("finalNetPayable")
            if not overrides or not payable(net) or not all(payable(o.get("new")) and str(o.get("reason") or "").strip() for o in overrides):
                sys.exit("the confirmed settlement needs overrides[], each with a reason and a new amount, and finalNetPayable; amounts are numbers, zero or more (contracts/review-task.md, PDD BR-61)")
            confirmed = parsed(record.get("settlementjson"))
            if not isinstance(confirmed, dict):
                sys.exit("the recommended settlement on the record cannot be read, and the confirmed one has to carry it")
            confirmed = dict(confirmed, overrides=overrides, finalNetPayable=net)
        else:
            confirmed = parsed(record.get("settlementjson")) or {}
            net = confirmed.get("netPayable")
            if not payable(net):
                sys.exit("the recommended net cannot be read from settlementJson.netPayable: pass --settlement with the confirmed figures")
            confirmed = dict(confirmed, overrides=[], finalNetPayable=net)
        data["settlementJson"] = json.dumps(confirmed, ensure_ascii=False)
    uip("tasks", "complete", str(task["Id"]), "--type", "AppTask", "--action", outcome, "--folder-key", seat.folder, "--data", json.dumps(data, ensure_ascii=False), tries=1)
    print(f"{claim}: {outcome} sent" + (f", {confirmed['finalNetPayable']} approved" if outcome == "Approve" else ""))


def payable(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def money(text):
    """Every amount: with two decimals anywhere, or whole beside a currency code. Dates are not amounts."""
    text = re.sub(r"\b\d{1,2}[./-]\d{1,2}[./-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b", " ", text)
    found = re.findall(r"\d[\d,]*\.\d\d(?![\d.]\d)", text)
    found += re.findall(rf"(\d[\d,]*(?:\.\d+)?)\s*(?:{CURRENCIES})\b", text) + re.findall(rf"\b(?:{CURRENCIES})\s*(\d[\d,]*(?:\.\d+)?)", text)
    return {round(float(n.replace(",", "")), 2) for n in found}


def numbers(value, at=""):
    if isinstance(value, dict):
        return {k: v for a, b in value.items() for k, v in numbers(b, f"{at}.{a}").items()}
    if isinstance(value, list):
        return {k: v for n, b in enumerate(value) for k, v in numbers(b, f"{at}[{n}]").items()}
    return {at: value} if isinstance(value, (int, float)) and not isinstance(value, bool) else {}


def judge(claim, planted, instance, incidents, tasks, record, letters):
    """(what is wrong, what to read). Pure: no tenant call, so a broken record can be tried on it."""
    wrong, read = [], []
    expected = planted["ExpectedOutcome"]
    gates = {"eligibility" if gate_of(t) == "Eligibility review" else "adjuster" for t in tasks}
    refused_first = record.get("eligibilitydecision") == "Refuse"
    wanted = set(expected["Gateways"]) - ({"adjuster"} if refused_first else set())
    if not refused_first and {f["Check"] for f in expected["Findings"]} & POLICY_CHECKS:
        wanted.add("adjuster")
    if gates != wanted:
        wrong.append(f"gates {sorted(gates) or 'none'}, expected {sorted(wanted) or 'none'}")
    if instance.get("LatestRunStatus") != "Completed":
        wrong.append(f"instance {instance.get('LatestRunStatus')}")
    if incidents:
        wrong.append(f"{len(incidents)} incident(s): {[x.get('ErrorCode') for x in incidents]}")
    denied = refused_first or (record.get("reviewdecision") == "Deny" and "adjuster" in gates)
    decision = parsed(record.get("decisionjson")) or {}
    outcome = decision.get("outcome") or {}
    approved = outcome.get("approvedSettlement")
    if denied and approved != {}:
        wrong.append("a refused claim must hold approvedSettlement {}")
    if not denied:
        net = (approved or {}).get("finalNetPayable", (approved or {}).get("netPayable"))
        recommended = (parsed(record.get("settlementjson")) or {}).get("netPayable")
        if not isinstance(net, (int, float)):
            wrong.append("no approved net on the record")
        elif not (approved or {}).get("overrides") and net != recommended:
            wrong.append(f"approved {net} without an override, recommended {recommended}")
        elif (approved or {}).get("overrides"):
            read.append(f"an override was applied: work out {net} again by hand (BR-22 to BR-28)")
    final = sorted(letters, key=lambda x: x.get("sentat") or "")[1:][-1:]       # the receipt goes first, the outcome last
    if len(letters) != 2:
        wrong.append(f"{len(letters)} letter(s), expected the receipt and one outcome")
    if final:
        body = final[0].get("body") or ""
        # the record without its own copy of the letter, or every amount would be found
        rest = json.dumps({k: parsed(v) or v for k, v in record.items() if k != "claimresponsejson"}, ensure_ascii=False)
        known = {round(float(n.replace(",", "")), 2) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d{3}\b)", "", rest)) if n.replace(",", "")}
        stray = sorted(a for a in money(body) if a not in known)
        if stray:
            wrong.append(f"amounts in the letter that are nowhere on the record: {stray}")
        if not denied and isinstance(net, (int, float)) and net not in money(body):
            wrong.append(f"the letter does not state {net}")
        if "Household Claims" not in body:
            wrong.append("the letter is not signed Household Claims (BR-52)")
        read.append(f"letter must mention: {expected['LetterMustMention']}")
    for f in expected["Findings"]:
        if not (refused_first and f["Owner"] != "Eligibility"):
            read.append(f"{f['Check']} is {f['Owner']}'s: {str(record.get(OWNER_COLUMN[f['Owner']].lower()))[:700]}")
    if not expected["Findings"] and tasks:
        read.append("a clean claim reached a person: read why in decisionJson")
    return wrong, read, final


def score(seat, batch):
    claims, instances, tasks = load(batch), seat.instances(), seat.tasks()
    settle_names(batch, claims, instances)
    out = HOME / batch
    out.mkdir(exist_ok=True)

    def one(item):
        label, c = item
        instance = instances.get(c["claim"], {})
        own = mine(tasks, c["instance"])
        planted, record, letters = seat.key(c["claim"]), seat.record(c["claim"]), seat.letters(c["claim"])
        wrong, read, final = judge(c["claim"], planted, instance, seat.incidents(c["instance"]), own, record, letters)
        text = "\n".join([f"# {label} {c['claim']}", f"planted: {planted['AppliedDiscrepancies'] or 'nothing'}", ""] + [f"LOOK {w}" for w in wrong] + [f"READ {r}" for r in read]
                         + ["", *(f"{x.get('subject')}\n\n{x.get('body')}" for x in final)])
        (out / f"{label}.md").write_text(text, encoding="utf-8")
        return label, c["claim"], planted, own, record, wrong

    def safe(item):                      # one unreadable claim must not hide the others
        try:
            return one(item)
        except (RuntimeError, KeyError, ValueError, StopIteration) as e:
            return item[0], item[1]["claim"], None, [], {}, [f"could not be read: {type(e).__name__} {e}"[:300]]
    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(safe, claims.items()))
    for label, claim, planted, own, record, wrong in results:
        print(f"{'LOOK' if wrong else 'ok  '} {label:16} {claim} {(', '.join(planted['AppliedDiscrepancies']) or 'nothing planted') if planted else 'key not read':34} "
              f"tasks {[t.get('Action') or 'open' for t in own]} {record.get('status')} {'; '.join(wrong)}")
    clean = [r for r in results if r[2] and not r[2]["AppliedDiscrepancies"]]
    print(f"\nclean claims: {len(clean)}, sent to a person: {sum(bool(r[3]) for r in clean)} (PDD SC5: at most one in ten)")
    print(f"now read {out}/<label>.md: whether the owner names the problem, and the letters, are not scored here")
    return any(r[5] for r in results)


def pair(seat, a, b):
    def figures(claim):
        record = seat.record(claim)
        return {k + at: v for k, raw in record.items() if k.endswith("json") or isinstance(raw, (int, float))
                for at, v in numbers(parsed(raw) if isinstance(raw, str) else raw).items() if "confidence" not in at.lower()}
    one, two = figures(a), figures(b)
    different = {k: (one.get(k), two.get(k)) for k in sorted(set(one) | set(two)) if one.get(k) != two.get(k)}
    print(f"{a} and {b}: {len(one)} figures, {len(different)} differ")
    for k, v in different.items():
        print(f"  {k}: {v[0]} / {v[1]}")
    return bool(different) or not one


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start"); p.add_argument("batch"); p.add_argument("claims", nargs="*"); p.add_argument("--file")
    p = sub.add_parser("watch"); p.add_argument("batch"); p.add_argument("seconds", nargs="?", type=int, default=600)
    p = sub.add_parser("gate"); p.add_argument("claim")
    p = sub.add_parser("decide"); p.add_argument("claim"); p.add_argument("outcome"); p.add_argument("reason"); p.add_argument("--settlement")
    p = sub.add_parser("score"); p.add_argument("batch")
    p = sub.add_parser("pair"); p.add_argument("first"); p.add_argument("second")
    a = ap.parse_args()
    seat = Seat()
    if a.command == "start":
        specs = read_json(a.file) if a.file else {}
        specs.update({c.split(",")[0]: c.split(",")[1:] for c in a.claims})
        return start(seat, a.batch, specs)
    if a.command == "watch":
        return watch(seat, a.batch, a.seconds)
    if a.command == "gate":
        return gate(seat, a.claim)
    if a.command == "decide":
        return decide(seat, a.claim, a.outcome, a.reason, a.settlement)
    if a.command == "score":
        return score(seat, a.batch)
    return pair(seat, a.first, a.second)


if __name__ == "__main__":
    try:
        sys.exit(1 if main() else 0)
    except RuntimeError as e:
        sys.exit(str(e))
