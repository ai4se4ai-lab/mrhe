# Running MD-RHE experiments on the Alliance clusters

Same pattern as MORPH-FL: `fleet.py` (standard library only) drives fir, narval, rorqual and nibi through
SSH ControlMaster sockets that you open yourself (password + Duo once per cluster, valid 12 h).

```bash
bash hpc/scripts/ssh-session.sh connect all        # you: complete login/MFA for each cluster
python hpc/scripts/fleet.py doctor                 # sockets, config, accounts
python hpc/scripts/fleet.py deploy --sites fir,narval,rorqual,nibi
python hpc/scripts/fleet.py setup-env --sites fir,narval,rorqual,nibi
# once per cluster, on the login node (internet): x86_64 Ollama + model weights on scratch
python hpc/scripts/fleet.py exec --site fir --timeout 3600 "cd /scratch/mbabaei/mrhe/code/latest && WORK=/scratch/mbabaei/mrhe bash hpc/bin/stage_ollama.sh qwen3-coder:30b devstral:24b"   # repeat per site
python hpc/scripts/fleet.py submit --spec hpc/experiments/main.json --tag smoke --smoke --sites fir
python hpc/scripts/fleet.py watch --tag smoke
python hpc/scripts/fleet.py submit --spec hpc/experiments/main.json --tag main --sites fir,narval,rorqual
python hpc/scripts/fleet.py submit --spec hpc/experiments/ablations.json --tag abl --sites fir,narval,rorqual
python hpc/scripts/fleet.py fetch --tag main
```

* One array task = one evolution run (`python -m mdrhe run ...`) next to a private Ollama server on the job's
  GPU (`hpc/bin/with_ollama.sh`). Compute nodes have no internet; weights are read from `$WORK/data/ollama`.
* LLM responses are cached under `$WORK/cache/llm/<model>` and shared by all runs of a cluster (atomic writes),
  so the initial executor and common candidates are evaluated once per cluster.
* Preference: fir (fastest) > narval, rorqual > nibi (slow queue). MIG 3g.40gb slices suffice for 30B MoE Q4.
