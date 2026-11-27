#!/usr/bin/env python3
"""Resolve a NuGet dependency closure with curl (egress proxy friendly)
and download all .nupkg files into a local folder feed."""
import json, os, re, subprocess, sys, urllib.request
import xml.etree.ElementTree as ET

FEED = os.path.expanduser("~/workspace/forage-cba/nuget-feed")
os.makedirs(FEED, exist_ok=True)
BASE = "https://api.nuget.org/v3-flatcontainer"

def curl(url, out=None):
    cmd = ["curl", "-sSL", "--retry", "2", url]
    if out:
        cmd += ["-o", out]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"curl failed {url}: {r.stderr.decode()[:200]}")
    return r.stdout if not out else None

def nuspec(pkg_id, version):
    pid = pkg_id.lower()
    data = curl(f"{BASE}/{pid}/{version}/{pid}.nuspec")
    return ET.fromstring(data)

def parse_version(v):
    # returns tuple of ints + prerelease tag for comparison
    m = re.match(r"^(\d+(?:\.\d+){0,3})(?:-(.+))?$", v.strip())
    nums = tuple(int(x) for x in m.group(1).split("."))
    nums = nums + (0,) * (4 - len(nums))
    pre = m.group(2) or ""
    return (nums, pre)

def version_key(v):
    nums, pre = parse_version(v)
    # release > prerelease
    return (nums, 0 if pre else 1, pre)

def satisfies(version, spec):
    """NuGet version range check. spec like '1.0', '[1.0]', '[1.0,2.0)', '(,1.0]', '[1.0,)'."""
    spec = spec.strip()
    if not spec:
        return True
    if spec.startswith("[") or spec.startswith("("):
        lo_inc = spec[0] == "["
        hi_inc = spec[-1] == "]"
        inner = spec[1:-1]
        parts = inner.split(",")
        lo = parts[0].strip() if len(parts) > 0 else ""
        hi = parts[1].strip() if len(parts) > 1 else ""
        vk = version_key(version)
        if lo:
            if (vk < version_key(lo)) or (vk == version_key(lo) and not lo_inc):
                return False
        if hi:
            if (vk > version_key(hi)) or (vk == version_key(hi) and not hi_inc):
                return False
        return True
    # plain minimum version
    return version_key(version) >= version_key(spec)

def list_versions(pkg_id):
    pid = pkg_id.lower()
    data = curl(f"{BASE}/{pid}/index.json")
    return json.loads(data)["versions"]

def resolve_version(pkg_id, spec):
    spec = spec.strip()
    if spec.startswith("[") and spec.endswith("]") and "," not in spec:
        return spec[1:-1]  # exact
    versions = list_versions(pkg_id)
    cands = [v for v in versions if satisfies(v, spec)]
    if not cands:
        raise RuntimeError(f"No version of {pkg_id} satisfies '{spec}'")
    # lowest satisfying version (NuGet picks lowest by default)
    return sorted(cands, key=version_key)[0]

# TFM preference for net6.0 consumer
TFM_RANK = ["net6.0", "net5.0", "netcoreapp3.1", "netcoreapp3.0",
            "netstandard2.1", "netstandard2.0", "netstandard1.6",
            "netstandard1.5", "netstandard1.4", "netstandard1.3",
            "netstandard1.2", "netstandard1.1", "netstandard1.0",
            "net472", "net471", "net47", "net462", "net461", "net46",
            "net45", "net40", "net35", "net20"]

def tfm_rank(tfm):
    tfm = (tfm or "").lower().replace(" ", "").lstrip(".")
    if tfm in TFM_RANK:
        return TFM_RANK.index(tfm)
    if tfm.startswith("netstandard"):
        return 50
    if tfm.startswith("net"):
        return 60
    return 99

def deps_for(pkg_id, version):
    """Return list of (dep_id, dep_version_spec) best-matching net6.0."""
    root = nuspec(pkg_id, version)
    ns = {"n": "http://schemas.microsoft.com/packaging/2013/05/nuspec.xsd"}
    md = root.find("n:metadata", ns)
    if md is None:
        md = root.find("metadata")
    deps_el = md.find("n:dependencies", ns) if md is not None else None
    if deps_el is None and md is not None:
        deps_el = md.find("dependencies")
    if deps_el is None:
        return []
    groups = []
    ungrouped = []
    for child in deps_el:
        tag = child.tag.split("}")[-1]
        if tag == "group":
            tfm = child.get("targetFramework", "")
            deps = [(d.get("id"), d.get("version")) for d in child
                    if d.tag.split("}")[-1] == "dependency"]
            groups.append((tfm, deps))
        elif tag == "dependency":
            ungrouped.append((child.get("id"), child.get("version")))
    if not groups and not ungrouped:
        return []
    # ungrouped deps apply to every framework; grouped deps: best TFM match
    result = list(ungrouped)
    if groups:
        groups.sort(key=lambda g: tfm_rank(g[0]))
        result += [(i, v) for (i, v) in groups[0][1] if i]
    return result

SEEDS = [
    ("Swashbuckle.AspNetCore", "6.2.3"),
    ("Newtonsoft.Json", "13.0.1"),
    ("BCrypt.Net-Next", "4.0.3"),
    ("Microsoft.Extensions.DependencyInjection", "6.0.1"),
    ("MongoDB.Driver", "2.18.0"),
    ("Microsoft.NET.Test.Sdk", "17.1.0"),
    ("xunit", "2.4.1"),
    ("xunit.runner.visualstudio", "2.4.3"),
    ("coverlet.collector", "3.1.2"),
    ("Microsoft.NETCore.App.Ref", "6.0.36"),
    ("Microsoft.AspNetCore.App.Ref", "6.0.36"),
    ("Microsoft.NETCore.App.Host.linux-x64", "6.0.36"),
]

queue = list(SEEDS)
seen = set()
downloaded = []
while queue:
    pid, spec = queue.pop(0)
    ver = resolve_version(pid, spec)
    key = (pid.lower(), ver)
    if key in seen:
        continue
    seen.add(key)
    nupkg = os.path.join(FEED, f"{pid}.{ver}.nupkg")
    if not os.path.exists(nupkg):
        curl(f"{BASE}/{pid.lower()}/{ver}/{pid.lower()}.{ver}.nupkg", out=nupkg)
        print(f"downloaded {pid} {ver}")
    else:
        print(f"cached {pid} {ver}")
    downloaded.append((pid, ver))
    try:
        for did, dspec in deps_for(pid, ver):
            queue.append((did, dspec))
    except Exception as e:
        print(f"WARN deps for {pid} {ver}: {e}", file=sys.stderr)

print(f"\nDONE: {len(downloaded)} packages in {FEED}")
