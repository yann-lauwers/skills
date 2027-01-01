import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

GB = 1048576

if len(sys.argv) < 2:
    raise SystemExit("usage: scan.py <output-dir> [path on another volume]")
out = sys.argv[1]
home_folder = os.path.realpath(os.path.expanduser("~"))
target = os.path.realpath(sys.argv[2]) if len(sys.argv) > 2 else home_folder
c_locale = {**os.environ, "LC_ALL": "C"}


def volume_of(path):
    report = subprocess.run(["df", "-Pk", path], capture_output=True, text=True, check=True, env=c_locale).stdout
    used, free, mount = re.match(r".*?\s+\d+\s+(\d+)\s+(-?\d+)\s+\S+\s+(.*)", report.splitlines()[1]).groups()
    return mount, int(used), int(free)


ROOT, used_kb, free_kb = volume_of(target)
DEVICE = os.lstat(ROOT).st_dev
opened = {ROOT}
HOME = None
if volume_of(home_folder)[0] == ROOT:
    below_root = ROOT.rstrip("/") + home_folder
    HOME = below_root if os.path.isdir(below_root) else home_folder
    opened |= {HOME, os.path.join(HOME, "Library")}
    ancestor = HOME
    while ancestor != ROOT:
        ancestor = os.path.dirname(ancestor)
        opened.add(ancestor)


def same_volume_folders(folder):
    try:
        entries = list(os.scandir(folder))
    except OSError:
        return []
    return [e.path for e in entries if e.is_dir(follow_symlinks=False) and os.lstat(e.path).st_dev == DEVICE]


def measure(root):
    run = subprocess.run(["du", "-xk", root], capture_output=True, text=True, errors="surrogateescape", env=c_locale)
    found = {}
    for line in run.stdout.splitlines():
        kb, tab, path = line.partition("\t")
        if tab and kb.isdigit() and (int(kb) >= GB or path == root):
            found[path] = int(kb)
    refused = [line for line in run.stderr.splitlines() if "not permitted" in line or "denied" in line]
    return found, refused


roots = [f for folder in opened for f in same_volume_folders(folder) if f not in opened]
sizes, unreadable = {ROOT: 0}, set()
with ThreadPoolExecutor(12) as pool:
    for root, (found, refused) in zip(roots, pool.map(measure, roots)):
        sizes.update(found)
        unreadable.update(refused)
        kb, folder = found.get(root, 0), root
        while folder != ROOT:
            folder = os.path.dirname(folder)
            sizes[folder] = sizes.get(folder, 0) + kb

shown = {path: kb for path, kb in sizes.items() if kb >= GB or path == ROOT}
children = {path: [] for path in shown}
for path in shown:
    if path == ROOT:
        continue
    parent = os.path.dirname(path)
    while parent not in shown:
        parent = os.path.dirname(parent)
    children[parent].append(path)


def label(path, parent):
    if parent is None:
        return path
    if HOME and path.startswith(HOME) and not parent.startswith(HOME):
        return "~" + path[len(HOME):]
    return path[len(parent.rstrip("/")):]


rows = ["   #     GB  other  folder   (other = files outside its 1 GB+ subfolders)"]


def walk(path, parent, depth):
    while len(children[path]) == 1 and shown[path] - shown[children[path][0]] < GB // 10:
        path = children[path][0]
    kids = sorted(children[path], key=lambda kid: -shown[kid])
    other = f"{(shown[path] - sum(shown[kid] for kid in kids)) / GB:6.1f}" if kids else " " * 6
    rows.append(f"{len(rows):4d} {shown[path] / GB:6.1f} {other}  {'  ' * depth}{label(path, parent)}")
    for kid in kids:
        walk(kid, path, depth + 1)


walk(ROOT, None, 0)


def write(name, lines):
    with open(os.path.join(out, name), "w", errors="surrogateescape") as f:
        f.writelines(line + "\n" for line in lines)


os.makedirs(out, exist_ok=True)
write("tree.txt", rows)
write("scan.txt", (f"{kb}\t{path}" for path, kb in sorted(sizes.items())))
write("unreadable.txt", sorted(unreadable))
print(f"volume {ROOT}: used {used_kb / GB:.1f} GB, free {free_kb / GB:.1f} GB")
print(f"scanned {sizes[ROOT] / GB:.1f} GB; {len(unreadable)} refused folders in unreadable.txt")
