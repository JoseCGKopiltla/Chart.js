import json, urllib.request, time
B="https://www.ebi.ac.uk/chembl/api/data/activity.json"
ONLY="molecule_chembl_id,standard_value,standard_units,standard_relation,pchembl_value,assay_chembl_id,data_validity_comment,potential_duplicate,standard_flag,standard_type,activity_comment"
Q=f"?target_chembl_id=CHEMBL210&standard_type=Ki&limit=200&only={ONLY}"
todo, off, total = [], 0, None
while True:
    for i in range(4):
        try:
            with urllib.request.urlopen(f"{B}{Q}&offset={off}", timeout=60) as r:
                d=json.loads(r.read().decode())
            break
        except Exception:
            if i==3: raise
            time.sleep(2*(i+1))
    pm=d["page_meta"]; total=pm["total_count"]; acts=d["activities"]
    todo+=acts
    print(f"  offset {off:>5} +{len(acts):>4} = {len(todo):>5} de {total}", flush=True)
    if not pm.get("next") or not acts: break
    off+=len(acts)
json.dump(todo, open("adrb2_ki.json","w"))
print(f"\nPAGINACION: {len(todo)} descargadas == total_count {total} ->", len(todo)==total)
