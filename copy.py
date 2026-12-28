# Copies one file of files.json into the release "ai-1" of this repository, in parts of 1.9 GB (GitHub's limit is 2 GB a file), and checks the whole against its SHA-256.
import hashlib, json, os, subprocess, sys, urllib.request
PART, TAG = 1900000000, "ai-1"
f = next(x for x in json.load(open("files.json")) if x["to"] == sys.argv[1])
whole, names, at = hashlib.sha256(), [], 0
with urllib.request.urlopen(urllib.request.Request(f["url"], headers={"User-Agent": "file-copy"}), timeout=120) as r:
    while at < f["size"]:
        name, left = "%s.%03d" % (f["to"], len(names)), min(PART, f["size"] - at)
        with open(name, "wb") as out:
            while left:
                b = r.read(min(left, 1 << 22))
                if not b: sys.exit("the source ended too early")
                out.write(b); whole.update(b); left -= len(b); at += len(b)
        names.append(name)
        for t in range(4):
            if subprocess.run(["gh", "release", "upload", TAG, name, "--clobber"]).returncode == 0: break
        else: sys.exit("upload failed: " + name)
        os.remove(name); print(name, at, "of", f["size"], flush=True)
    if r.read(1): sys.exit("the source is longer than expected")
if whole.hexdigest() != f["sum"]:
    for n in names: subprocess.run(["gh", "release", "delete-asset", TAG, n, "--yes"])
    sys.exit("wrong checksum, parts removed")
print("whole and checked", f["to"], len(names), "parts")
