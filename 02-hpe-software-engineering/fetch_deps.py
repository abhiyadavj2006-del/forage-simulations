#!/usr/bin/env python3
"""Resolve the compile/runtime dependency tree of spring-boot-starter-web 3.2.5
using curl (which works through the egress proxy) and download every jar
into lib/. Reimplements just enough of Maven's resolution: parent-chain
merging, BOM imports, property substitution, exclusions, optional/scope
filtering. First-seen version wins (all versions are BOM-managed anyway)."""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

CENTRAL = "https://repo.maven.apache.org/maven2"
LIB = os.path.expanduser("~/workspace/forage-hpe/rest-service/lib")
POMDIR = "/tmp/m2poms"
NS = {"m": "http://maven.apache.org/POM/4.0.0"}
os.makedirs(LIB, exist_ok=True)
os.makedirs(POMDIR, exist_ok=True)

_pom_cache = {}


def fetch(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    r = subprocess.run(["curl", "-sL", "-w", "%{http_code}", "-o", dest, url],
                       capture_output=True, text=True)
    code = r.stdout.strip()[-3:]
    return code == "200" and os.path.exists(dest) and os.path.getsize(dest) > 0


def load_pom(g, a, v):
    key = (g, a, v)
    if key in _pom_cache:
        return _pom_cache[key]
    dest = os.path.join(POMDIR, g.replace(".", "/"), a, v, f"{a}-{v}.pom")
    if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
        url = f"{CENTRAL}/{g.replace('.', '/')}/{a}/{v}/{a}-{v}.pom"
        if not fetch(url, dest):
            raise RuntimeError(f"cannot fetch POM {g}:{a}:{v}")
    root = ET.parse(dest).getroot()
    _pom_cache[key] = root
    return root


def tag_text(elem, tag):
    e = elem.find(f"m:{tag}", NS)
    return e.text.strip() if e is not None and e.text else None


def subst(s, props):
    if s is None:
        return None
    for _ in range(6):
        ns = re.sub(r"\$\{([^}]+)\}", lambda m: props.get(m.group(1), m.group(0)), s)
        if ns == s:
            break
        s = ns
    return s


def parent_chain(g, a, v, seen=None):
    """Return [self_pom, parent_pom, grandparent_pom, ...]."""
    chain = []
    seen = seen or set()
    leaf_v = v
    cur = (g, a, v)
    while cur and cur not in seen:
        seen.add(cur)
        root = load_pom(*cur)
        chain.append((cur, root))
        p = root.find("m:parent", NS)
        if p is None:
            break
        pv = tag_text(p, "version")
        if pv:
            pv = pv.replace("${project.version}", leaf_v)
        cur = (tag_text(p, "groupId"), tag_text(p, "artifactId"), pv)
        if None in cur:
            break
    return chain


def merged_model(g, a, v):
    """Merge properties + dependencyManagement across the parent chain
    (topmost parent first, child overrides) and resolve BOM imports."""
    chain = parent_chain(g, a, v)
    props = {"project.version": v}
    mgmt = {}  # (g,a) -> version
    for (pg, pa, pv), root in reversed(chain):
        p = root.find("m:properties", NS)
        if p is not None:
            for ch in p:
                props[ch.tag.split("}")[-1]] = (ch.text or "").strip()
        dm = root.find("m:dependencyManagement/m:dependencies", NS)
        if dm is not None:
            for d in dm.findall("m:dependency", NS):
                dg, da = tag_text(d, "groupId"), tag_text(d, "artifactId")
                dv = tag_text(d, "version")
                scope = tag_text(d, "scope")
                typ = tag_text(d, "type")
                if scope == "import" and typ == "pom" and dv:
                    ig, ia, iv = subst(dg, props), subst(da, props), subst(dv, props)
                    sub_props, sub_mgmt = merged_model(ig, ia, iv)
                    props.update(sub_props)
                    props["project.version"] = v
                    mgmt.update(sub_mgmt)
                elif dv:
                    mgmt[(subst(dg, props), subst(da, props))] = subst(dv, props)
    # project.* properties (this artifact's own version wins over any BOM's)
    props["project.version"] = v
    props.setdefault("project.groupId", g)
    props.setdefault("project.artifactId", a)
    return props, mgmt


resolved = {}   # (g,a) -> v
queue = []      # (g,a,v,exclusions frozenset)


def enqueue(g, a, v, exclusions=frozenset()):
    key = (g, a)
    if key in resolved:
        return
    resolved[key] = v
    queue.append((g, a, v, frozenset(exclusions)))


def walk(g, a, v, exclusions):
    props, mgmt = merged_model(g, a, v)
    root = load_pom(g, a, v)
    deps = root.find("m:dependencies", NS)
    if deps is None:
        return
    for d in deps.findall("m:dependency", NS):
        dg, da = subst(tag_text(d, "groupId"), props), subst(tag_text(d, "artifactId"), props)
        if not dg or not da:
            continue
        if (dg, da) in exclusions:
            continue
        scope = tag_text(d, "scope") or "compile"
        if scope in ("test", "provided", "system"):
            continue
        if tag_text(d, "optional") == "true":
            continue
        dv = subst(tag_text(d, "version"), props)
        if not dv:
            dv = mgmt.get((dg, da))
        if not dv:
            print(f"WARN: no version for {dg}:{da} (from {g}:{a})", file=sys.stderr)
            continue
        ex = set(exclusions)
        ex_el = d.find("m:exclusions", NS)
        if ex_el is not None:
            for e in ex_el.findall("m:exclusion", NS):
                ex.add((tag_text(e, "groupId"), tag_text(e, "artifactId")))
        enqueue(dg, da, dv, ex)


enqueue("org.springframework.boot", "spring-boot-starter-web", "3.2.5")
i = 0
while i < len(queue):
    g, a, v, ex = queue[i]
    i += 1
    walk(g, a, v, ex)

print(f"Resolved {len(resolved)} artifacts:")
failed = []
for (g, a), v in sorted(resolved.items()):
    dest = os.path.join(LIB, f"{a}-{v}.jar")
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        continue
    url = f"{CENTRAL}/{g.replace('.', '/')}/{a}/{v}/{a}-{v}.jar"
    ok = fetch(url, dest)
    print(f"  {'OK ' if ok else 'FAIL'} {g}:{a}:{v}")
    if not ok:
        failed.append(f"{g}:{a}:{v}")

if failed:
    print("FAILED downloads:", failed, file=sys.stderr)
    sys.exit(1)
print("ALL JARS DOWNLOADED")
print("CLASSPATH=" + ":".join(os.path.join(LIB, f"{a}-{v}.jar")
                              for (g, a), v in sorted(resolved.items())))
