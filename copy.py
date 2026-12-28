# Copies one file of files.json into the release "ai-1" of this repository, in parts of 1.9 GB (GitHub's limit is 2 GB a file), and checks the whole against its SHA-256.
import hashlib, json, os, subprocess, sys, time, urllib.request
PART, TAG = 1900000000, "ai-1"
f = next(x for x in json.load(open("files.json")) if x["to"] == sys.argv[1])
whole, names, at = hashlib.sha256(), [], 0
def fetch(first, last, out):  # one part by its own request; goes on after a break
    tries = 0
    while first <= last:
        try:
            q = urllib.request.Request(f["url"], headers={"User-Agent": "file-copy", "Range": "bytes=%d-%d" % (first, last)})
            with urllib.request.urlopen(q, timeout=120) as r:
                if r.status != 206: sys.exit("no range")
                while b := r.read(1 << 22): out.write(b); whole.update(b); first += len(b)
        except OSError as e: print("again:", e, flush=True)
        if first <= last:
            tries += 1
            if tries > 8: sys.exit("the source does not answer")
            time.sleep(20)
while at < f["size"]:
    name, end = "%s.%03d" % (f["to"], len(names)), min(at + PART, f["size"])
    with open(name, "wb") as out: fetch(at, end - 1, out)
    at = end; names.append(name)
    for t in range(4):
        if subprocess.run(["gh", "release", "upload", TAG, name, "--clobber"]).returncode == 0: break
    else: sys.exit("upload failed: " + name)
    os.remove(name); print(name, at, "of", f["size"], flush=True)
if whole.hexdigest() != f["sum"]:
    for n in names: subprocess.run(["gh", "release", "delete-asset", TAG, n, "--yes"])
    sys.exit("wrong checksum, parts removed")
print("whole and checked", f["to"], len(names), "parts")
