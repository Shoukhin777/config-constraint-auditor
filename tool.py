# Created and owned by Shoukhin.
"""Evaluate explicit scalar configuration requirements without echoing values."""
import argparse,json,re
MISSING=object()
def pointer(p):
    if not isinstance(p,str) or len(p)>4096:raise ValueError("invalid pointer")
    if p=="":return ()
    if not p.startswith("/"):raise ValueError("invalid pointer")
    parts=p[1:].split("/")
    if len(parts)>128 or any(re.search(r"~(?![01])",s) for s in parts):raise ValueError("invalid pointer")
    return tuple(s.replace("~1","/").replace("~0","~") for s in parts)
def resolve(d,parts):
    for token in parts:
        if isinstance(d,dict):
            if token not in d:return MISSING
            d=d[token]
        elif isinstance(d,list):
            if len(token)>10 or not re.fullmatch(r"0|[1-9][0-9]*",token):raise ValueError("invalid array index")
            i=int(token)
            if i>=len(d):return MISSING
            d=d[i]
        else:raise ValueError("pointer traverses scalar")
    return d
def scalar(v):
    if v is not None and type(v) not in (str,int,bool):raise ValueError("unsupported comparison scalar")
    return v
def pairs(items):
    result={}
    for k,v in items:
        if k in result:raise ValueError("duplicate JSON key")
        result[k]=v
    return result
def reject(_):raise ValueError("nonfinite JSON number")
def audit(d):
    if not isinstance(d,dict) or "document" not in d:raise ValueError("document required")
    rules=d.get("rules")
    if not isinstance(rules,list) or not 1<=len(rules)<=10000:raise ValueError("invalid rules")
    seen=set();rows=[]
    for rule in rules:
        if not isinstance(rule,dict):raise ValueError("invalid rule")
        i=rule.get("id");op=rule.get("op")
        if not isinstance(i,str) or not i.strip() or len(i)>200 or i in seen:raise ValueError("invalid rule ID")
        seen.add(i);parts=pointer(rule.get("pointer"))
        if op=="equals":
            if "value" not in rule:raise ValueError("comparison value required")
            expected=scalar(rule["value"])
        elif op=="integer_range":
            lo=rule.get("minimum");hi=rule.get("maximum")
            if type(lo) is not int or type(hi) is not int or lo>hi:raise ValueError("invalid integer range")
        elif op not in ("present","absent"):raise ValueError("unknown operator")
        value=resolve(d["document"],parts)
        if op=="present":ok=value is not MISSING
        elif op=="absent":ok=value is MISSING
        elif op=="equals":ok=value is not MISSING and type(value) is type(expected) and value==expected
        else:ok=type(value) is int and lo<=value<=hi
        rows.append({"id":i,"passed":ok,"reason":"satisfied" if ok else "unexpected_presence" if op=="absent" else "missing" if value is MISSING else "constraint_mismatch"})
    return {"rule_count":len(rows),"failed_count":sum(not r["passed"] for r in rows),"passed":all(r["passed"] for r in rows),"rules":sorted(rows,key=lambda r:r["id"])}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:r=audit(json.load(f,object_pairs_hook=pairs,parse_constant=reject))
        print(json.dumps(r,indent=2));return 0 if r["passed"] else 1
    except (OSError,ValueError,RecursionError):p.error("invalid configuration constraint inventory")
if __name__=="__main__":raise SystemExit(main())
