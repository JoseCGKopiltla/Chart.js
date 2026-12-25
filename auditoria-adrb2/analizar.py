import json, collections, statistics, math
A=json.load(open("adrb2_ki.json"))
print(f"actividades descargadas: {len(A)}\n")

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

print("=== 1. COMPLETITUD DE CAMPOS ===")
for campo in ("standard_value","pchembl_value","standard_units","standard_relation"):
    nulos=sum(1 for a in A if a.get(campo) in (None,""))
    print(f"  {campo:<20} nulos: {nulos:>5}  ({nulos/len(A):.1%})")
print()

print("=== 2. UNIDADES Y RELACIONES ===")
for campo in ("standard_units","standard_relation"):
    c=collections.Counter(a.get(campo) for a in A)
    print(f"  {campo}:")
    for k,v in c.most_common(8): print(f"      {str(k):<10} {v:>5}")
print()

print("=== 3. BANDERAS DE CALIDAD ===")
print("  data_validity_comment:")
for k,v in collections.Counter(a.get("data_validity_comment") for a in A).most_common(8):
    print(f"      {str(k)[:40]:<42} {v:>5}")
print("  potential_duplicate:", dict(collections.Counter(a.get("potential_duplicate") for a in A)))
print("  standard_flag      :", dict(collections.Counter(a.get("standard_flag") for a in A)))
print()

print("=== 4. LA PREGUNTA: VALORES EN CORTES REDONDOS ===")
nm=[a for a in A if a.get("standard_units")=="nM" and num(a.get("standard_value")) is not None]
print(f"  actividades con valor numerico en nM: {len(nm)}")
vals=[num(a["standard_value"]) for a in nm]
print()
print("  recuento EXACTAMENTE en cada corte candidato:")
total_en_cortes=0
for corte in (1,2,5,10,20,50,100,200,500,1000,2000,5000,10000):
    n=sum(1 for v in vals if v==corte)
    total_en_cortes+=n
    marca="  <-- corte documentado" if corte in (5,100,2000) else ""
    print(f"      {corte:>7} nM : {n:>4}{marca}")
print(f"\n  suma en TODOS los cortes redondos probados: {total_en_cortes}")
print(f"  suma en los tres documentados (5, 100, 2000): "
      f"{sum(1 for v in vals if v in (5,100,2000))}")
print()

print("  los 25 valores mas repetidos (para ver si hay amontonamiento):")
for v,n in collections.Counter(vals).most_common(25):
    print(f"      {v:>12,.2f} nM  x{n}")
print()

print("=== 5. MOLECULAS, NO ACTIVIDADES ===")
print(f"  moleculas distintas (todas las Ki)      : {len({a['molecule_chembl_id'] for a in A})}")
usable=[a for a in A if a.get("standard_units")=="nM"
        and num(a.get("standard_value")) is not None
        and a.get("pchembl_value") not in (None,"")
        and a.get("standard_relation")=="="
        and a.get("data_validity_comment") in (None,"")]
print(f"  actividades 'usables' (nM, = , pchembl, sin aviso): {len(usable)}")
print(f"  moleculas distintas entre las usables   : {len({a['molecule_chembl_id'] for a in usable})}")
print(f"  descartadas por los filtros             : {len(A)-len(usable)}")
print()
med=collections.defaultdict(list)
for a in usable: med[a["molecule_chembl_id"]].append(float(a["pchembl_value"]))
print(f"  moleculas con UNA sola medida           : {sum(1 for v in med.values() if len(v)==1)}")
print(f"  moleculas con 2 o mas                   : {sum(1 for v in med.values() if len(v)>=2)}")
pk=[statistics.median(v) for v in med.values()]
print(f"  pKi mediano por molecula: min {min(pk):.2f}  max {max(pk):.2f}  n {len(pk)}")
