import json, urllib.request, time, collections, statistics
A=json.load(open("adrb2_ki.json"))
def num(x):
    try: return float(x)
    except: return None
usable=[a for a in A if a.get('standard_units')=='nM' and num(a.get('standard_value')) is not None
        and a.get('pchembl_value') not in (None,'') and a.get('standard_relation')=='='
        and a.get('data_validity_comment') in (None,'')]
med=collections.defaultdict(list)
for a in usable: med[a['molecule_chembl_id']].append(float(a['pchembl_value']))
ids=sorted(med)
print(f"moleculas a consultar: {len(ids)}", flush=True)

B="https://www.ebi.ac.uk/chembl/api/data/molecule.json"
props={}
for i in range(0, len(ids), 50):
    lote=ids[i:i+50]
    url=f"{B}?molecule_chembl_id__in={','.join(lote)}&limit=50&only=molecule_chembl_id,molecule_properties,molecule_structures"
    for intento in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                d=json.loads(r.read().decode())
            break
        except Exception:
            if intento==3: raise
            time.sleep(2*(intento+1))
    for m in d["molecules"]:
        props[m["molecule_chembl_id"]]=m
    print(f"  {len(props):>4} de {len(ids)}", flush=True)
json.dump({k:{"mw":(v.get("molecule_properties") or {}).get("full_mwt"),
              "smiles":(v.get("molecule_structures") or {}).get("canonical_smiles")}
           for k,v in props.items()}, open("pesos.json","w"))
print(f"\nVERIFICACION: {len(props)} recuperadas de {len(ids)} pedidas ->", len(props)==len(ids))
