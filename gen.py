"""Render one image of a job file with stable-diffusion.cpp (CPU).
Job file: {"defaults": {...}, "images": [{"id", "prompt", "seed"?, "w"?, "h"?, "steps"?, "init"?, "strength"?}]}"""
import json, os, subprocess, sys, time, urllib.request, glob, stat

job, iid = sys.argv[1], sys.argv[2]
d = json.load(open(job))
cfg = {"w": 576, "h": 1024, "steps": 8, "cfg": 1.0, "seed": 42}
cfg.update(d.get("defaults", {}))
img = next(i for i in d["images"] if i["id"] == iid)
cfg.update(img)

cands = [p for p in glob.glob("models/bin/**/*", recursive=True) if os.path.basename(p) in ("sd-cli", "sd") and os.path.isfile(p)]
assert cands, "sd binary not found"
sd = sorted(cands, key=lambda p: os.path.basename(p) != "sd-cli")[0]
os.chmod(sd, os.stat(sd).st_mode | stat.S_IEXEC)
os.makedirs("out", exist_ok=True)

cmd = [sd, "--diffusion-model", "models/z.gguf", "--vae", "models/ae.safetensors", "--llm", "models/llm.gguf",
       "-p", cfg["prompt"], "-W", str(cfg["w"]), "-H", str(cfg["h"]), "--steps", str(cfg["steps"]),
       "--cfg-scale", str(cfg["cfg"]), "--sampling-method", "euler", "--seed", str(cfg["seed"]),
       "-t", str(os.cpu_count() or 4), "-o", f"out/{iid}.png"]
if cfg.get("init"):
    urllib.request.urlretrieve(cfg["init"], "init.png")
    cmd += ["-i", "init.png", "--strength", str(cfg.get("strength", 0.6))]
t0 = time.time()
print(" ".join(cmd[:3]), "...", flush=True)
subprocess.run(cmd, check=True, env=dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(os.path.abspath(sd))))
json.dump({"id": iid, "seconds": round(time.time() - t0), "cfg": cfg}, open(f"out/{iid}.json", "w"), indent=1)
print("done", iid, round(time.time() - t0), "s")
