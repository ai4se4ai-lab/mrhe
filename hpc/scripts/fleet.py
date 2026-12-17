#!/usr/bin/env python3
"""paper-orchestra-hpc fleet controller for Alliance (Compute Canada) clusters.

Installed into <project>/hpc/scripts/fleet.py by paper-orchestra-hpc. Standard
library only. It never handles credentials: every SSH/rsync call reuses the
ControlMaster sockets opened by hpc/scripts/ssh-session.sh, where the user
completes MFA once per cluster.

Layout (local, inside the project repo):
  hpc/config/clusters.json   username, accounts, enabled clusters, modules, sync rules
  hpc/experiments/*.json     job specs (command template + matrix + resources + smoke overrides)
  hpc/runs/<run_id>/         locally built run dirs (run.json, tasks/<i>.sh, env/<site>.env)
  hpc/ledger/jobs.jsonl      one line per sbatch submission (append-only)
  hpc/fetched/<site>/...     raw outputs/logs pulled back from each cluster
  hpc/results/               index.csv, summary.json, accounting.json (built by `collect`/`accounting`)

Remote layout (per cluster), WORK = clusters.<site>.work:
  WORK/code/<snapshot>/ and WORK/code/latest -> snapshot   (deploy)
  WORK/venv/                                               (setup-env)
  WORK/data/                                               (deploy --data)
  WORK/runs/<run_id>/tasks/<i>/{out/,stdout.log,stderr.log,meta.json}

Typical session:
  python hpc/scripts/fleet.py doctor
  python hpc/scripts/fleet.py probe
  python hpc/scripts/fleet.py deploy --sites narval,rorqual
  python hpc/scripts/fleet.py setup-env --sites narval,rorqual
  python hpc/scripts/fleet.py submit --spec hpc/experiments/main.json --tag smoke --smoke --sites narval
  python hpc/scripts/fleet.py watch --tag smoke --interval 120 --max-hours 1
  python hpc/scripts/fleet.py efficiency --tag smoke
  python hpc/scripts/fleet.py submit --spec hpc/experiments/main.json --tag full --sites narval,rorqual
  python hpc/scripts/fleet.py watch --tag full
  python hpc/scripts/fleet.py retry --run <run_id>
  python hpc/scripts/fleet.py accounting
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("PO_PROJECT_ROOT") or Path(__file__).resolve().parents[2])
HPC = ROOT / "hpc"
CFG_PATH = HPC / "config" / "clusters.json"
LEDGER = HPC / "ledger" / "jobs.jsonl"
FETCHED = HPC / "fetched"
RESULTS = HPC / "results"
RUNS = HPC / "runs"
SBATCH_TEMPLATE = HPC / "slurm" / "po_task.sbatch"
KNOWN_SITES = ("nibi", "fir", "narval", "rorqual")
ACTIVE_STATES = {"PENDING", "RUNNING", "REQUEUED", "RESIZING", "SUSPENDED", "CONFIGURING", "COMPLETING"}
DRY_RUN = False


class FleetError(RuntimeError):
    pass


# --------------------------------------------------------------------------- config

def load_cfg() -> dict:
    if not CFG_PATH.exists():
        raise FleetError(f"missing {CFG_PATH}; run paper-orchestra-hpc init first")
    cfg = json.loads(CFG_PATH.read_text())
    user = os.environ.get("ALLIANCE_USER") or cfg.get("username", "")
    if not user or "CHANGE_ME" in user:
        raise FleetError("set 'username' in hpc/config/clusters.json (your Alliance username) "
                         "or export ALLIANCE_USER")
    cfg["username"] = user
    project = cfg.get("project") or ROOT.name
    for site, c in cfg.get("clusters", {}).items():
        c.setdefault("host", f"{site}.alliancecan.ca")
        c["work"] = c.get("work", "/scratch/{username}/{project}").format(username=user, project=project)
        acct = c.get("account") or cfg.get("default_account", "")
        c["account"] = acct.format(username=user) if acct else ""
    return cfg


def enabled_sites(cfg: dict) -> list[str]:
    return [s for s, c in cfg["clusters"].items() if c.get("enabled", True)]


def pick_sites(cfg: dict, arg: str | None) -> list[str]:
    if not arg or arg == "all":
        return enabled_sites(cfg)
    out = [s.strip() for s in arg.split(",") if s.strip()]
    bad = [s for s in out if s not in cfg["clusters"]]
    if bad:
        raise FleetError(f"unknown site(s) {bad}; configured: {list(cfg['clusters'])}")
    return out


def require_account(cfg: dict, site: str) -> str:
    acct = cfg["clusters"][site]["account"]
    if not acct or "CHANGE_ME" in acct:
        raise FleetError(f"{site}: set 'default_account' (e.g. def-yourpi) or clusters.{site}.account "
                         "in hpc/config/clusters.json")
    return acct


# --------------------------------------------------------------------------- transport

def socket_path(cfg: dict, site: str) -> Path:
    base = Path(os.environ.get("PO_SSH_SOCKET_DIR", "~/.ssh/cm")).expanduser()
    sock = base / f"{cfg['username']}@{cfg['clusters'][site]['host']}"
    if len(str(sock)) > 100:  # unix socket paths are limited to ~104-108 bytes
        raise FleetError(f"SSH socket path too long ({sock}); set PO_SSH_SOCKET_DIR to a short directory")
    return sock


def ssh_opts(cfg: dict, site: str) -> list[str]:
    return ["-o", f"ControlPath={socket_path(cfg, site)}", "-o", "ControlMaster=no",
            "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=30"]


def target(cfg: dict, site: str) -> str:
    return f"{cfg['username']}@{cfg['clusters'][site]['host']}"


def _connection_hint(site: str) -> str:
    return (f"{site}: no live SSH session. Ask the user to run (interactive, MFA):\n"
            f"    bash hpc/scripts/ssh-session.sh connect {site}")


def rsh(cfg: dict, site: str, cmd: str, timeout: int = 180, check: bool = False) -> tuple[int, str]:
    """Run `cmd` in a remote login shell (modules available) over the existing socket."""
    argv = ["ssh", *ssh_opts(cfg, site), target(cfg, site), "bash -lc " + shlex.quote(cmd)]
    if DRY_RUN:
        print("[dry-run] ssh", site, "::", cmd)
        return 0, "DRYRUN"
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s"
    out = (r.stdout + r.stderr).strip()
    if r.returncode == 255 and ("Control socket" in out or "Permission denied" in out
                                or "No such file" in out or "Connection" in out):
        raise FleetError(_connection_hint(site) + f"\n    ssh said: {out[-300:]}")
    if check and r.returncode != 0:
        raise FleetError(f"{site}: remote command failed rc={r.returncode}: {out[-800:]}")
    return r.returncode, out


def rsync(cfg: dict, site: str, src: str, dst: str, extra: list[str] | None = None,
          timeout: int = 3600) -> int:
    e = "ssh " + " ".join(shlex.quote(x) for x in ssh_opts(cfg, site))
    argv = ["rsync", "-az", "--partial", "-e", e, *(extra or []), src, dst]
    if DRY_RUN:
        print("[dry-run] rsync", " ".join(extra or []), src, dst)
        return 0
    try:
        r = subprocess.run(argv, timeout=timeout, capture_output=True, text=True)
    except subprocess.TimeoutExpired:
        print(f"{site}: rsync timeout", file=sys.stderr)
        return 124
    if r.returncode == 255:
        raise FleetError(_connection_hint(site) + f"\n    rsync said: {r.stderr.strip()[-300:]}")
    if r.returncode != 0:
        print(f"{site}: rsync rc={r.returncode}: {r.stderr.strip()[-500:]}", file=sys.stderr)
    return r.returncode


def remote(cfg: dict, site: str, path: str) -> str:
    return f"{target(cfg, site)}:{path}"


# --------------------------------------------------------------------------- ledger

def ledger_rows() -> list[dict]:
    if not LEDGER.exists():
        return []
    rows = []
    for line in LEDGER.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def ledger_append(rec: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


def select_rows(rows: list[dict], tag: str | None = None, run: str | None = None,
                sites: list[str] | None = None) -> list[dict]:
    out = []
    for r in rows:
        if not r.get("job_id") or str(r.get("rc")) != "0":
            continue
        if tag and r.get("tag") != tag:
            continue
        if run and r.get("run_id") != run:
            continue
        if sites and r.get("site") not in sites:
            continue
        out.append(r)
    return out


# --------------------------------------------------------------------------- specs

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")


def render(template: str, variables: dict) -> str:
    def sub(m: re.Match) -> str:
        k = m.group(1)
        if k not in variables:
            raise FleetError(f"placeholder {{{{{k}}}}} has no value (matrix keys: {sorted(variables)})")
        return str(variables[k])
    return PLACEHOLDER.sub(sub, template)


def expand_matrix(spec: dict) -> list[dict]:
    matrix = spec.get("matrix") or {}
    combos: list[dict] = []
    if matrix:
        keys = list(matrix)
        for values in itertools.product(*(matrix[k] if isinstance(matrix[k], list) else [matrix[k]] for k in keys)):
            combos.append(dict(zip(keys, values)))
    combos.extend(spec.get("include") or [])
    exclude = spec.get("exclude") or []
    combos = [c for c in combos if not any(all(c.get(k) == v for k, v in ex.items()) for ex in exclude)]
    return combos or [{}]


def effective_spec(spec: dict, smoke: bool) -> dict:
    eff = json.loads(json.dumps(spec))
    if smoke:
        sm = spec.get("smoke") or {}
        for k in ("command", "time", "max_tasks", "array_parallel", "setup"):
            if k in sm:
                eff[k] = sm[k]
        eff["resources"] = {**spec.get("resources", {}), **sm.get("resources", {})}
        eff["env"] = {**spec.get("env", {}), **sm.get("env", {})}
        if "matrix" in sm:
            eff["matrix"] = sm["matrix"]
        eff.setdefault("max_tasks", 2)
        if "time" in sm:
            eff["resources"]["time"] = sm["time"]
        eff["resources"].setdefault("time", "00:15:00")
    return eff


def compress_indices(idx: list[int]) -> str:
    idx = sorted(set(idx))
    parts, start, prev = [], None, None
    for i in idx:
        if start is None:
            start = prev = i
        elif i == prev + 1:
            prev = i
        else:
            parts.append(f"{start}-{prev}" if prev != start else f"{start}")
            start = prev = i
    if start is not None:
        parts.append(f"{start}-{prev}" if prev != start else f"{start}")
    return ",".join(parts)


def split_even(idx: list[int], n: int) -> list[list[int]]:
    """Split indices into n contiguous, near-equal blocks (one per site)."""
    k, m = divmod(len(idx), n)
    out, pos = [], 0
    for i in range(n):
        size = k + (1 if i < m else 0)
        out.append(idx[pos:pos + size])
        pos += size
    return out


def parse_weights(arg: str | None, sites: list[str]) -> dict[str, float]:
    if not arg:
        return {s: 1.0 for s in sites}
    w = {}
    for part in arg.split(","):
        s, v = part.split("=")
        w[s.strip()] = float(v)
    return {s: w.get(s, 1.0) for s in sites}


def split_weighted(idx: list[int], weights: dict[str, float]) -> dict[str, list[int]]:
    sites = list(weights)
    total = sum(weights.values()) or 1.0
    out, pos = {}, 0
    for i, s in enumerate(sites):
        size = len(idx) - pos if i == len(sites) - 1 else round(len(idx) * weights[s] / total)
        out[s] = idx[pos:pos + size]
        pos += size
    return out


def git_info() -> dict:
    def g(*a):
        try:
            return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True,
                                  timeout=20).stdout.strip()
        except Exception:
            return ""
    sha = g("rev-parse", "--verify", "-q", "HEAD")
    sha = sha if re.fullmatch(r"[0-9a-f]{40}", sha) else ""
    return {"sha": sha, "dirty": bool(g("status", "--porcelain")),
            "branch": g("rev-parse", "--abbrev-ref", "HEAD") if sha else ""}


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", s).strip("-")[:40] or "x"


def build_run(spec_path: Path, tag: str, smoke: bool, max_tasks: int | None) -> tuple[Path, dict]:
    spec = json.loads(spec_path.read_text())
    eff = effective_spec(spec, smoke)
    name = slug(spec.get("name") or spec_path.stem)
    combos = expand_matrix(eff)
    limit = max_tasks if max_tasks is not None else eff.get("max_tasks")
    if limit:
        combos = combos[: int(limit)]
    run_id = f"{slug(tag)}__{name}__{time.strftime('%Y%m%d-%H%M%S')}"
    rdir = RUNS / run_id
    (rdir / "tasks").mkdir(parents=True, exist_ok=True)
    (rdir / "env").mkdir(exist_ok=True)
    tasks = []
    for i, combo in enumerate(combos):
        variables = {**combo, "task_id": i, "smoke": int(smoke), "tag": tag}
        cmd = render(eff["command"], variables)
        env_lines = "\n".join(f"export {k}={shlex.quote(render(str(v), variables))}"
                              for k, v in (eff.get("env") or {}).items())
        setup = render(eff.get("setup", ""), variables)
        body = ("#!/usr/bin/env bash\n"
                f"# run {run_id} task {i}: {json.dumps(combo)}\n"
                "set -euo pipefail\n"
                f"{env_lines}\n{setup}\n{cmd}\n")
        (rdir / "tasks" / f"{i}.sh").write_text(body)
        tasks.append({"id": i, "vars": combo, "command": cmd})
    run = {"run_id": run_id, "tag": tag, "name": name, "smoke": smoke, "spec_path": str(spec_path),
           "spec": spec, "effective": eff, "git": git_info(),
           "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tasks": tasks}
    (rdir / "run.json").write_text(json.dumps(run, indent=2))
    return rdir, run


def sbatch_args(cfg: dict, site: str, res: dict, job_name: str, remote_run: str,
                array: str, parallel: int | None, dependency: str | None) -> list[str]:
    c = cfg["clusters"][site]
    args = [f"--account={require_account(cfg, site)}", f"--time={res.get('time', '01:00:00')}",
            f"--cpus-per-task={res.get('cpus', 1)}", f"--job-name={job_name}",
            f"--output={remote_run}/slurm/%A_%a.out"]
    if res.get("mem"):
        args.append(f"--mem={res['mem']}")
    elif res.get("mem_per_cpu"):
        args.append(f"--mem-per-cpu={res['mem_per_cpu']}")
    else:
        args.append("--mem=4G")
    gpus = int(res.get("gpus", 0) or 0)
    if gpus:
        gres = res.get("gres")
        if isinstance(gres, dict):
            gres = gres.get(site)
        if not gres:
            gtype = c.get("gpu_type")
            gres = f"gpu:{gtype}:{gpus}" if gtype else f"gpu:{gpus}"
        args.append(f"--gres={gres}")
    if res.get("nodes"):
        args.append(f"--nodes={res['nodes']}")
    if res.get("ntasks"):
        args.append(f"--ntasks={res['ntasks']}")
    args.append(f"--array={array}" + (f"%{parallel}" if parallel else ""))
    if dependency:
        args.append(f"--dependency={dependency}")
    args += list(c.get("extra_sbatch", [])) + list(res.get("extra_sbatch", []))
    return args


def write_site_env(cfg: dict, site: str, rdir: Path, run: dict, code_dir: str) -> None:
    c = cfg["clusters"][site]
    w = c["work"]
    venv = c.get("venv", f"{w}/venv")
    modules = " ".join(run["effective"].get("modules") or c.get("modules") or cfg.get("modules", []))
    lines = {"PO_SITE": site, "PO_WORK": w, "PO_CODE": code_dir, "PO_DATA": f"{w}/data",
             "PO_VENV": venv if run["effective"].get("use_venv", True) else "",
             "PO_MODULES": modules, "PO_TAG": run["tag"], "PO_RUN_ID": run["run_id"],
             "PO_SMOKE": "1" if run["smoke"] else "0"}
    (rdir / "env" / f"{site}.env").write_text(
        "".join(f"export {k}={shlex.quote(v)}\n" for k, v in lines.items()))


def submit_indices(cfg: dict, site: str, rdir: Path, run: dict, indices: list[int],
                   parallel: int | None, dependency: str | None, kind: str = "submit") -> dict:
    c = cfg["clusters"][site]
    w = c["work"]
    remote_run = f"{w}/runs/{run['run_id']}"
    code, out = rsh(cfg, site, f"readlink -f {w}/code/latest || true")
    code_dir = out.strip().splitlines()[-1] if out.strip() else ""
    if not DRY_RUN and (not code_dir or not code_dir.startswith("/")):
        raise FleetError(f"{site}: no code snapshot at {w}/code/latest; run `fleet.py deploy --sites {site}`")
    write_site_env(cfg, site, rdir, run, code_dir if not DRY_RUN else f"{w}/code/latest")
    rsh(cfg, site, f"mkdir -p {remote_run}/slurm {w}/hpc", check=True)
    rc_sb = rsync(cfg, site, str(SBATCH_TEMPLATE), remote(cfg, site, f"{w}/hpc/po_task.sbatch"))
    rc_run = rsync(cfg, site, f"{rdir}/", remote(cfg, site, f"{remote_run}/"),
                   ["--exclude=tasks/*/"])
    if rc_sb or rc_run:
        raise FleetError(f"{site}: could not upload run dir (rsync rc={rc_sb},{rc_run})")
    res = run["effective"].get("resources", {})
    job_name = f"po-{slug(run['tag'])[:12]}-{run['name'][:20]}"
    array = compress_indices(indices)
    args = sbatch_args(cfg, site, res, job_name, remote_run, array, parallel, dependency)
    exports = f"ALL,PO_RUN={remote_run},PO_SITE={site}"
    cmd = (f"cd {remote_run} && sbatch --parsable {' '.join(shlex.quote(a) for a in args)} "
           f"--export={shlex.quote(exports)} {w}/hpc/po_task.sbatch")
    rc, txt = rsh(cfg, site, cmd, timeout=180)
    job = ""
    for line in reversed(txt.splitlines()):
        head = line.strip().split(";")[0]
        if head.isdigit():
            job = head
            break
    if DRY_RUN:
        job = "DRYRUN"
    rec = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind, "site": site,
           "run_id": run["run_id"], "tag": run["tag"], "name": run["name"], "smoke": run["smoke"],
           "array": array, "n_tasks": len(indices), "parallel": parallel, "resources": res,
           "code": code_dir, "git": run["git"].get("sha", "")[:12], "dirty": run["git"].get("dirty"),
           "rc": 0 if job else (rc or 1), "job_id": job,
           "sbatch_output": "" if job else txt[-400:]}
    if not DRY_RUN:
        ledger_append(rec)
    print(json.dumps(rec))
    if not job:
        raise FleetError(f"{site}: sbatch failed: {txt[-600:]}")
    return rec


# --------------------------------------------------------------------------- commands

def cmd_doctor(a) -> int:
    ok = True
    for tool in ("ssh", "rsync"):
        if not shutil.which(tool):
            print(f"MISSING local tool: {tool}")
            ok = False
    try:
        cfg = load_cfg()
    except FleetError as e:
        print("CONFIG:", e)
        return 1
    print(f"username={cfg['username']} project_root={ROOT}")
    for s in enabled_sites(cfg):
        c = cfg["clusters"][s]
        acct = c["account"] or "(unset!)"
        sock = socket_path(cfg, s)
        alive = False
        if sock.exists() and not DRY_RUN:
            r = subprocess.run(["ssh", "-o", f"ControlPath={sock}", "-O", "check", target(cfg, s)],
                               capture_output=True, text=True)
            alive = r.returncode == 0
        print(f"{s:8s} host={c['host']} account={acct} work={c['work']} gpu_type={c.get('gpu_type')} "
              f"session={'LIVE' if alive else 'DOWN'}")
        if not alive:
            ok = False
        if "CHANGE_ME" in acct or not c["account"]:
            ok = False
    if not ok:
        print("\nTo open sessions (user, interactive MFA): bash hpc/scripts/ssh-session.sh connect all")
    return 0 if ok else 1


def cmd_probe(a) -> int:
    cfg = load_cfg()
    out = {}
    for s in pick_sites(cfg, a.sites):
        w = cfg["clusters"][s]["work"]
        script = (
            "echo HOST:$(hostname); "
            f"echo WORK:{w}; mkdir -p {w} && echo WORK_OK; "
            "echo '--- gpus (partition gres timelimit nodes)'; "
            "sinfo -h -o '%P %G %l %D' 2>/dev/null | grep -i gpu | sort -u | head -20; "
            "echo '--- my queue'; squeue -u $USER -h -o '%i %j %T %M %l %R' 2>/dev/null | head -20; "
            "echo QUEUED:$(squeue -u $USER -h 2>/dev/null | wc -l); "
            "echo '--- cluster load (partition-stats)'; partition-stats 2>/dev/null | head -40; "
            "echo '--- fairshare'; sshare -U -u $USER -h -o Account,RawUsage,LevelFS 2>/dev/null | head -8; "
            "echo '--- storage'; (diskusage_report 2>/dev/null || quota -s 2>/dev/null) | head -12; "
            "echo '--- python modules'; module -t spider python 2>&1 | grep -E '^python/' | tail -6; "
            "echo APPTAINER:$(command -v apptainer || echo none)")
        try:
            code, txt = rsh(cfg, s, script, timeout=150)
        except FleetError as e:
            code, txt = 255, str(e)
        out[s] = {"ok": code == 0, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "report": txt}
        print(f"===== {s} (rc={code})\n{txt}\n")
    FETCHED.mkdir(parents=True, exist_ok=True)
    prev = json.loads((FETCHED / "probe.json").read_text()) if (FETCHED / "probe.json").exists() else {}
    prev.update(out)
    (FETCHED / "probe.json").write_text(json.dumps(prev, indent=2))
    return 0 if all(v["ok"] for v in out.values()) else 1


def sync_filters(cfg: dict) -> list[str]:
    sync = cfg.get("sync", {})
    always = [".git/", "hpc/fetched/", "hpc/runs/", "hpc/ledger/", "hpc/results/", "paper/",
              ".paper-orchestra/", ".venv/", "venv/", "__pycache__/", "*.pyc", "node_modules/",
              ".ipynb_checkpoints/"]
    f = [f"--exclude={x}" for x in always + list(sync.get("exclude", []))]
    for inc in sync.get("include", []):
        f.insert(0, f"--include={inc}")
    if sync.get("respect_gitignore", True) and (ROOT / ".gitignore").exists():
        f.append("--filter=:- .gitignore")
    return f


def cmd_deploy(a) -> int:
    cfg = load_cfg()
    gi = git_info()
    snap = time.strftime("%Y%m%d-%H%M%S") + (f"-{gi['sha'][:7]}" if gi["sha"] else "")
    failed = 0
    for s in pick_sites(cfg, a.sites):
        w = cfg["clusters"][s]["work"]
        rsh(cfg, s, f"mkdir -p {w}/code {w}/data {w}/runs {w}/hpc {w}/env", check=True)
        dst = f"{w}/code/{snap}"
        extra = ["--delete", *sync_filters(cfg), f"--link-dest={w}/code/latest/"]
        rc = rsync(cfg, s, f"{ROOT}/", remote(cfg, s, f"{dst}/"), extra)
        if rc == 0:
            rsh(cfg, s, f"echo {shlex.quote(json.dumps(gi))} > {dst}/.po_version && ln -sfn {dst} {w}/code/latest",
                check=True)
        for d in a.data or []:
            p = (ROOT / d).resolve()
            if not p.exists():
                print(f"{s}: data path {d} not found locally", file=sys.stderr)
                failed = 1
                continue
            rcd = rsync(cfg, s, f"{p}/" if p.is_dir() else str(p),
                        remote(cfg, s, f"{w}/data/{p.name}/" if p.is_dir() else f"{w}/data/{p.name}"))
            print(f"{s}: data {d} -> {w}/data/{p.name} rc={rcd}")
            failed |= rcd != 0
        if a.prune:
            rsh(cfg, s, f"cd {w}/code && ls -1d 20* 2>/dev/null | sort | head -n -{a.prune} | xargs -r rm -rf")
        print(f"{s}: code snapshot {dst} rc={rc}")
        failed |= rc != 0
    return 1 if failed else 0


def cmd_setup_env(a) -> int:
    cfg = load_cfg()
    failed = 0
    for s in pick_sites(cfg, a.sites):
        c = cfg["clusters"][s]
        w = c["work"]
        venv = c.get("venv", f"{w}/venv")
        modules = " ".join(c.get("modules") or cfg.get("modules", []))
        env = cfg.get("env", {})
        req = a.requirements or env.get("requirements", "requirements.txt")
        custom = " && ".join(env.get("setup_commands", []))
        script = f"""set -e
[ -n "{modules}" ] && module load {modules}
cd {w}/code/latest
if [ "{int(a.force)}" = "1" ]; then rm -rf {venv}; fi
if [ ! -x {venv}/bin/python ]; then (virtualenv --no-download {venv} || python -m venv {venv}); fi
source {venv}/bin/activate
pip install --no-index --upgrade pip >/dev/null 2>&1 || true
if [ -f {shlex.quote(req)} ]; then
  pip install --no-index -r {shlex.quote(req)} || {{ echo 'wheelhouse incomplete; falling back to PyPI (login node)'; pip install -r {shlex.quote(req)}; }}
elif [ -f pyproject.toml ] || [ -f setup.py ]; then
  pip install --no-index -e . || pip install -e .
fi
{custom if custom else 'true'}
python -c 'import sys; print("python", sys.version.split()[0])'
pip freeze > {w}/env/pip-freeze.txt
echo ENV_OK"""
        code, txt = rsh(cfg, s, script, timeout=a.timeout)
        print(f"===== {s} rc={code}\n{txt[-3000:]}\n")
        dst = FETCHED / s / "env"
        dst.mkdir(parents=True, exist_ok=True)
        rsync(cfg, s, remote(cfg, s, f"{w}/env/pip-freeze.txt"), str(dst / "pip-freeze.txt"))
        failed |= code != 0 or "ENV_OK" not in txt
    return 1 if failed else 0


def cmd_submit(a) -> int:
    cfg = load_cfg()
    spec_path = Path(a.spec)
    if not spec_path.is_absolute():
        spec_path = (Path.cwd() / spec_path) if (Path.cwd() / spec_path).exists() else ROOT / spec_path
    sites = pick_sites(cfg, a.sites)
    if not a.smoke and not a.allow_unsmoked:
        name = slug(json.loads(spec_path.read_text()).get("name") or spec_path.stem)
        smoked = {r.get("site") for r in ledger_rows() if r.get("smoke") and r.get("name") == name}
        missing = [s for s in sites if s not in smoked]
        if missing:
            raise FleetError(f"spec '{name}' was never smoke-tested on {missing}; run "
                             f"`submit --smoke --sites {','.join(missing)}` first and check the results "
                             "(or pass --allow-unsmoked if you really mean it)")
    rdir, run = build_run(spec_path, a.tag, a.smoke, a.max_tasks)
    idx = [t["id"] for t in run["tasks"]]
    if a.only:
        wanted = {int(x) for x in re.split(r"[,\s]+", a.only) if x}
        idx = [i for i in idx if i in wanted]
    parts = split_weighted(idx, parse_weights(a.weights, sites)) if len(sites) > 1 else {sites[0]: idx}
    parallel = a.parallel or run["effective"].get("array_parallel")
    print(f"run {run['run_id']}: {len(idx)} task(s) -> " +
          ", ".join(f"{s}:{len(v)}" for s, v in parts.items()))
    if a.dry_run:
        print("--dry-run: built", rdir)
    recs = []
    for s, chunk in parts.items():
        if chunk:
            recs.append(submit_indices(cfg, s, rdir, run, chunk, parallel, a.dependency))
    return 0 if recs else 1


def sacct_states(cfg: dict, site: str, job_ids: list[str]) -> list[dict]:
    if not job_ids:
        return []
    ids = ",".join(sorted(set(job_ids)))
    code, txt = rsh(cfg, site, f"sacct -j {ids} -X -n -P -o JobID,JobName,State,Elapsed,ExitCode,NodeList 2>/dev/null; "
                               f"echo '#SQ'; squeue -j {ids} -h -o '%i|%T|%r' 2>/dev/null", timeout=120)
    rows, reasons, in_sq = [], {}, False
    for line in txt.splitlines():
        if line.strip() == "#SQ":
            in_sq = True
            continue
        p = line.split("|")
        if in_sq and len(p) >= 3:
            reasons[p[0]] = p[2]
        elif not in_sq and len(p) >= 5:
            rows.append({"job": p[0], "name": p[1], "state": p[2].split()[0], "elapsed": p[3],
                         "exit": p[4], "node": p[5] if len(p) > 5 else ""})
    for r in rows:
        r["reason"] = reasons.get(r["job"], "")
    return rows


def count_array_expr(expr: str) -> int:
    """Number of tasks in a Slurm array expression such as '5-9%4' or '1,3,6-7'."""
    n = 0
    for seg in expr.split("%")[0].split(","):
        seg = seg.strip()
        if not seg:
            continue
        if "-" in seg:
            lo, hi = seg.split("-", 1)
            n += int(hi.split(":")[0]) - int(lo) + 1
        else:
            n += 1
    return n


def status_summary(cfg: dict, rows: list[dict]) -> tuple[dict, int]:
    by_site: dict[str, list[dict]] = {}
    for r in rows:
        by_site.setdefault(r["site"], []).append(r)
    summary, active = {}, 0
    for s, rs in by_site.items():
        job2run = {r["job_id"]: r["run_id"] for r in rs}
        try:
            st = sacct_states(cfg, s, list(job2run))
        except FleetError as e:
            print(e, file=sys.stderr)
            continue
        for r in st:
            run = job2run.get(r["job"].split("_")[0], "?")
            d = summary.setdefault(run, {}).setdefault(s, {})
            m = re.search(r"_\[(.+?)\]", r["job"])
            n = count_array_expr(m.group(1)) if m else 1  # pending range like 123_[5-9%4]
            d[r["state"]] = d.get(r["state"], 0) + n
            if r["state"] in ACTIVE_STATES:
                active += n
            if r["reason"] and r["state"] == "PENDING":
                d.setdefault("_pending_reason", r["reason"])
    return summary, active


def cmd_status(a) -> int:
    cfg = load_cfg()
    rows = select_rows(ledger_rows(), a.tag, a.run, pick_sites(cfg, a.sites) if a.sites else None)
    if not rows:
        print("no matching submissions in hpc/ledger/jobs.jsonl")
        return 0
    summary, active = status_summary(cfg, rows)
    for run, sites in summary.items():
        for s, d in sites.items():
            print(f"{run:60s} {s:8s} " + " ".join(f"{k}={v}" for k, v in sorted(d.items())))
    print(f"ACTIVE={active}")
    return 0


def fetch_runs(cfg: dict, rows: list[dict], max_size: str | None = None, quiet: bool = False) -> int:
    pairs = sorted({(r["site"], r["run_id"]) for r in rows})
    failed = 0
    extra = [f"--max-size={max_size}"] if max_size else []
    extra += [f"--exclude={x}" for x in cfg.get("fetch", {}).get("exclude", [])]
    for s, run in pairs:
        w = cfg["clusters"][s]["work"]
        dst = FETCHED / s / "runs" / run
        dst.mkdir(parents=True, exist_ok=True)
        try:
            rc = rsync(cfg, s, remote(cfg, s, f"{w}/runs/{run}/"), f"{dst}/", extra)
        except FleetError as e:
            print(e, file=sys.stderr)
            rc = 255
        if not quiet:
            print(f"{s}: fetched {run} rc={rc}")
        failed |= rc != 0
    return failed


def cmd_fetch(a) -> int:
    cfg = load_cfg()
    rows = select_rows(ledger_rows(), a.tag, a.run, pick_sites(cfg, a.sites) if a.sites else None)
    failed = fetch_runs(cfg, rows, a.max_size)
    if not a.no_collect:
        collect()
    return 1 if failed else 0


def read_meta(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def collect() -> dict:
    RESULTS.mkdir(parents=True, exist_ok=True)
    rows, summary = [], {}
    for rj in sorted(RUNS.glob("*/run.json")):
        run = json.loads(rj.read_text())
        rid = run["run_id"]
        s = {"tag": run["tag"], "name": run["name"], "smoke": run["smoke"], "tasks": len(run["tasks"]),
             "done": 0, "failed": 0, "missing": 0, "failed_ids": [], "missing_ids": []}
        for t in run["tasks"]:
            best = None
            for site_dir in FETCHED.glob("*/runs"):
                tdir = site_dir / rid / "tasks" / str(t["id"])
                m = read_meta(tdir / "meta.json")
                if m and (best is None or m.get("end", "") > best[1].get("end", "")):
                    best = (site_dir.parent.name, m, tdir)
            if best is None:
                state, site, m, tdir = "missing", "", {}, None
            else:
                site, m, tdir = best
                state = "done" if str(m.get("rc")) == "0" else "failed"
            s[state] += 1
            if state != "done":
                s[f"{state}_ids"].append(t["id"])
            rows.append({"run_id": rid, "tag": run["tag"], "name": run["name"], "smoke": int(run["smoke"]),
                         "task": t["id"], "vars": json.dumps(t["vars"], sort_keys=True), "state": state,
                         "site": site, "rc": m.get("rc", ""), "elapsed_s": m.get("elapsed_s", ""),
                         "host": m.get("host", ""), "gpu": m.get("gpu", ""), "job": m.get("job", ""),
                         "out_dir": str((tdir / "out").relative_to(ROOT)) if tdir else ""})
        summary[rid] = s
    fields = ["run_id", "tag", "name", "smoke", "task", "vars", "state", "site", "rc", "elapsed_s",
              "host", "gpu", "job", "out_dir"]
    with (RESULTS / "index.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        wr.writerows(rows)
    (RESULTS / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def cmd_collect(a) -> int:
    summary = collect()
    for rid, s in summary.items():
        if a.tag and s["tag"] != a.tag:
            continue
        print(f"{rid:60s} tasks={s['tasks']} done={s['done']} failed={s['failed']} missing={s['missing']}"
              + (f" failed_ids={compress_indices(s['failed_ids'])}" if s["failed_ids"] else ""))
    print(f"wrote {RESULTS/'index.csv'} and {RESULTS/'summary.json'}")
    return 0


def cmd_watch(a) -> int:
    cfg = load_cfg()
    deadline = time.time() + a.max_hours * 3600
    while True:
        rows = select_rows(ledger_rows(), a.tag, a.run)
        _, active = status_summary(cfg, rows)
        fetch_runs(cfg, rows, a.max_size, quiet=True)
        col = collect()
        done = sum(v["done"] for k, v in col.items() if (not a.tag or v["tag"] == a.tag) and (not a.run or k == a.run))
        fail = sum(v["failed"] for k, v in col.items() if (not a.tag or v["tag"] == a.tag) and (not a.run or k == a.run))
        print(f"{time.strftime('%H:%M:%S')} active={active} done={done} failed={fail}", flush=True)
        if active == 0 or time.time() > deadline:
            return 0 if active == 0 else 2
        time.sleep(a.interval)


def cmd_retry(a) -> int:
    cfg = load_cfg()
    rdir = RUNS / a.run
    run = json.loads((rdir / "run.json").read_text())
    col = collect().get(a.run)
    if not col:
        raise FleetError("unknown run")
    ids = list(col["failed_ids"])
    if a.include_missing:
        rows = select_rows(ledger_rows(), run=a.run)
        _, active = status_summary(cfg, rows)
        if active:
            raise FleetError(f"{active} task(s) still active; wait (or cancel) before retrying missing tasks")
        ids += col["missing_ids"]
    if not ids:
        print("nothing to retry")
        return 0
    prev_sites = [r["site"] for r in select_rows(ledger_rows(), run=a.run)]
    sites = pick_sites(cfg, a.sites) if a.sites else [prev_sites[-1]]
    if a.time:
        run["effective"].setdefault("resources", {})["time"] = a.time
    if a.mem:
        run["effective"].setdefault("resources", {})["mem"] = a.mem
    parts = split_weighted(sorted(ids), parse_weights(None, sites))
    for s, chunk in parts.items():
        if chunk:
            submit_indices(cfg, s, rdir, run, chunk, a.parallel, None, kind="retry")
    return 0


def cmd_cancel(a) -> int:
    cfg = load_cfg()
    if not (a.tag or a.run):
        raise FleetError("pass --tag or --run (refusing to cancel everything)")
    rows = select_rows(ledger_rows(), a.tag, a.run)
    if a.sites:
        keep = set(a.sites.split(","))
        rows = [r for r in rows if r["site"] in keep]
    by_site: dict[str, list[str]] = {}
    for r in rows:
        by_site.setdefault(r["site"], []).append(r["job_id"])
    for s, ids in by_site.items():
        code, txt = rsh(cfg, s, f"scancel {' '.join(sorted(set(ids)))}")
        print(f"{s}: scancel {len(ids)} job(s) rc={code} {txt}")
    return 0


def cmd_efficiency(a) -> int:
    cfg = load_cfg()
    rows = select_rows(ledger_rows(), a.tag, a.run)
    for r in rows[-a.limit:]:
        first = r["array"].split(",")[0].split("-")[0]
        code, txt = rsh(cfg, r["site"], f"seff {r['job_id']}_{first} 2>&1 | head -20")
        print(f"===== {r['site']} {r['run_id']} job {r['job_id']}_{first}\n{txt}\n")
    print("Right-size the full run: time ~= 1.3 x observed wall time per task, mem ~= 1.25 x max RSS, "
          "cpus = what CPU efficiency justifies. Low GPU use -> consider a MIG slice or CPU.")
    return 0


def _tres(tres: str, key: str) -> float:
    for part in tres.split(","):
        k, _, v = part.partition("=")
        if k == key:
            try:
                return float(v)
            except ValueError:
                return 0.0
    return 0.0


def cmd_accounting(a) -> int:
    cfg = load_cfg()
    rows = select_rows(ledger_rows(), a.tag)
    by_site: dict[str, list[dict]] = {}
    for r in rows:
        by_site.setdefault(r["site"], []).append(r)
    report: dict = {"generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sites": {}, "tags": {}}
    for s, rs in by_site.items():
        job2tag = {r["job_id"]: r["tag"] for r in rs}
        ids = ",".join(sorted(job2tag))
        code, txt = rsh(cfg, s, f"sacct -j {ids} -X -n -P -o JobID,State,ElapsedRaw,AllocTRES 2>/dev/null", timeout=180)
        site = report["sites"].setdefault(s, {"jobs": 0, "cpu_hours": 0.0, "gpu_hours": 0.0, "states": {}})
        for line in txt.splitlines():
            p = line.split("|")
            if len(p) < 4 or not p[2].isdigit():
                continue
            hours = int(p[2]) / 3600
            cpu, gpu = _tres(p[3], "cpu") * hours, _tres(p[3], "gres/gpu") * hours
            tag = job2tag.get(p[0].split("_")[0], "?")
            t = report["tags"].setdefault(tag, {"cpu_hours": 0.0, "gpu_hours": 0.0, "tasks": 0})
            for d in (site, t):
                d["cpu_hours"] += cpu
                d["gpu_hours"] += gpu
            site["jobs"] += 1
            t["tasks"] += 1
            st = p[1].split()[0]
            site["states"][st] = site["states"].get(st, 0) + 1
    for d in list(report["sites"].values()) + list(report["tags"].values()):
        d["cpu_hours"] = round(d["cpu_hours"], 2)
        d["gpu_hours"] = round(d["gpu_hours"], 2)
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "accounting.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return 0


def cmd_logs(a) -> int:
    cfg = load_cfg()
    hits = list(FETCHED.glob(f"*/runs/{a.run}/tasks/{a.task}"))
    if hits and not a.remote:
        for h in hits:
            print(f"===== local {h.relative_to(ROOT)}")
            for f in ("meta.json", "stderr.log", "stdout.log"):
                p = h / f
                if p.exists():
                    lines = p.read_text(errors="replace").splitlines()
                    print(f"--- {f} (last {a.lines})\n" + "\n".join(lines[-a.lines:]))
        slurm = list(FETCHED.glob(f"*/runs/{a.run}/slurm/*_{a.task}.out"))
        for p in slurm:
            print(f"--- {p.name}\n" + "\n".join(p.read_text(errors='replace').splitlines()[-a.lines:]))
        return 0
    rows = select_rows(ledger_rows(), run=a.run)
    for s in sorted({r["site"] for r in rows}):
        w = cfg["clusters"][s]["work"]
        d = f"{w}/runs/{a.run}"
        code, txt = rsh(cfg, s, f"tail -n {a.lines} {d}/tasks/{a.task}/stderr.log {d}/tasks/{a.task}/stdout.log "
                                f"{d}/slurm/*_{a.task}.out 2>&1")
        print(f"===== remote {s}\n{txt}")
    return 0


def cmd_exec(a) -> int:
    cfg = load_cfg()
    cmd = " ".join(a.command)
    heavy = re.search(r"\b(python|torch|train|make -j|cmake --build)\b", cmd)
    if heavy and not a.i_know_login_node:
        raise FleetError("login nodes are shared: do not run compute there. Submit a job instead "
                         "(or pass --i-know-login-node for a quick, light check)")
    code, txt = rsh(cfg, a.site, cmd, timeout=a.timeout)
    print(txt)
    return code


def cmd_clean(a) -> int:
    cfg = load_cfg()
    col = collect().get(a.run)
    rows = select_rows(ledger_rows(), run=a.run)
    if not col or not rows:
        raise FleetError("unknown run")
    if col["missing"] and not a.force:
        raise FleetError(f"{col['missing']} task(s) have no local results yet; fetch first (or --force)")
    if not a.yes:
        print(f"would delete remote dirs for {a.run} on {sorted({r['site'] for r in rows})}; re-run with --yes")
        return 1
    for s in sorted({r["site"] for r in rows}):
        w = cfg["clusters"][s]["work"]
        code, txt = rsh(cfg, s, f"rm -rf {w}/runs/{a.run}")
        print(f"{s}: removed {w}/runs/{a.run} rc={code}")
    return 0


def cmd_quota(a) -> int:
    cfg = load_cfg()
    for s in pick_sites(cfg, a.sites):
        code, txt = rsh(cfg, s, "diskusage_report 2>/dev/null || quota -s")
        print(f"===== {s}\n{txt}\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    global DRY_RUN
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="print ssh/rsync/sbatch commands; run nothing remote")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="check config, local tools and live SSH sessions")
    for name, hlp in (("probe", "inspect clusters: GPUs, queue, fairshare, storage, modules"),
                      ("quota", "storage quotas")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("--sites")
    p = sub.add_parser("deploy", help="push a code snapshot (and optional data) to clusters")
    p.add_argument("--sites")
    p.add_argument("--data", nargs="*", help="local paths staged once into WORK/data/<basename>")
    p.add_argument("--prune", type=int, default=0, help="keep only the newest N code snapshots")
    p = sub.add_parser("setup-env", help="build the per-cluster virtualenv on the login node")
    p.add_argument("--sites")
    p.add_argument("--requirements")
    p.add_argument("--force", action="store_true")
    p.add_argument("--timeout", type=int, default=2400)
    p = sub.add_parser("submit", help="build a run from a spec and submit it as Slurm job array(s)")
    p.add_argument("--spec", required=True)
    p.add_argument("--tag", required=True, help="e.g. smoke, pilot, full, ablation")
    p.add_argument("--sites", help="comma list; tasks are split across sites")
    p.add_argument("--weights", help="split weights, e.g. narval=2,rorqual=1")
    p.add_argument("--smoke", action="store_true", help="apply the spec's smoke overrides")
    p.add_argument("--allow-unsmoked", action="store_true")
    p.add_argument("--max-tasks", type=int)
    p.add_argument("--only", help="task ids to submit, e.g. 0,3,7")
    p.add_argument("--parallel", type=int, help="max simultaneously running array tasks")
    p.add_argument("--dependency")
    for name in ("status", "fetch", "collect", "cancel", "efficiency", "accounting"):
        p = sub.add_parser(name)
        p.add_argument("--tag")
        p.add_argument("--run")
        p.add_argument("--sites")
        if name == "fetch":
            p.add_argument("--max-size", help="skip files larger than this, e.g. 500M")
            p.add_argument("--no-collect", action="store_true")
        if name == "efficiency":
            p.add_argument("--limit", type=int, default=4)
    p = sub.add_parser("watch", help="loop status+fetch+collect until no active jobs")
    p.add_argument("--tag")
    p.add_argument("--run")
    p.add_argument("--interval", type=int, default=600)
    p.add_argument("--max-hours", type=float, default=8)
    p.add_argument("--max-size")
    p = sub.add_parser("retry", help="resubmit failed (and optionally missing) tasks of a run")
    p.add_argument("--run", required=True)
    p.add_argument("--sites")
    p.add_argument("--include-missing", action="store_true")
    p.add_argument("--time")
    p.add_argument("--mem")
    p.add_argument("--parallel", type=int)
    p = sub.add_parser("logs", help="show a task's logs (local fetch first, else remote)")
    p.add_argument("--run", required=True)
    p.add_argument("--task", type=int, default=0)
    p.add_argument("--lines", type=int, default=60)
    p.add_argument("--remote", action="store_true")
    p = sub.add_parser("exec", help="light login-node command (no compute!)")
    p.add_argument("--site", required=True)
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--i-know-login-node", action="store_true")
    p.add_argument("command", nargs=argparse.REMAINDER)
    p = sub.add_parser("clean", help="delete a run's remote dir after its results are local")
    p.add_argument("--run", required=True)
    p.add_argument("--yes", action="store_true")
    p.add_argument("--force", action="store_true")

    a = ap.parse_args(argv)
    DRY_RUN = a.dry_run
    handlers = {"doctor": cmd_doctor, "probe": cmd_probe, "quota": cmd_quota, "deploy": cmd_deploy,
                "setup-env": cmd_setup_env, "submit": cmd_submit, "status": cmd_status, "fetch": cmd_fetch,
                "collect": cmd_collect, "watch": cmd_watch, "retry": cmd_retry, "cancel": cmd_cancel,
                "efficiency": cmd_efficiency, "accounting": cmd_accounting, "logs": cmd_logs,
                "exec": cmd_exec, "clean": cmd_clean}
    try:
        return handlers[a.cmd](a) or 0
    except FleetError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
