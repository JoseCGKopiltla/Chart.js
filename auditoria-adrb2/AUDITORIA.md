# Auditoría del cribado ADRB2 — acta de cierre

**Fecha:** 25-dic-2026
**Auditor:** sesión Claude Code `session_013fuZwMtzdNsxTXN78D2dae`
**Auditado:** resultado de cribado de `quantumbio`, sesión «Seguimiento»
**Caso de prueba principal:** melatonina

> **Nota sobre el emplazamiento.** Este repositorio (un fork de Chart.js) **no es
> el hogar natural de este documento**. Es el único almacén durable que tenía el
> contenedor de la sesión, que es efímero. El registro vivo del proyecto es
> **D05**, en la máquina del usuario. Conviene mover esto al repositorio
> `quantumbio` y borrarlo de aquí.

---

## 1. Qué se auditó

El resultado publicado el 27-nov: un cribado de 25 moléculas contra ADRB2
(β2-adrenérgico) con AutoDock Vina 1.2.7 sobre la estructura **2RH1**, que
reportaba una concordancia de orden del **67 %** con las afinidades medidas.

---

## 2. Veredicto general

**El contraste estadístico es lo único que no movió un dígito en toda la
auditoría.**

```
asintótica, una cola   0,0196
nulo empírico          0,0190   (18/999, con la corrección +1)
diferencia             0,0006   (error de Monte Carlo = 0,0043)
```

Dos rutas independientes al mismo valor. **El test estaba bien desde el
principio.** Lo que estaba mal era casi todo lo que lo rodeaba.

### Lo que sí se cayó

| Qué | Estado |
|---|---|
| El nombre del estadístico | Era **gamma**, no tau. `tau_b` = 0,320 |
| La procedencia de los scores | Sin clase honesta para un render generativo |
| El control (carazolol) | **Self-docking puro**, declarado en el pack |
| La reproducibilidad del informe | No se reproduce desde el pack de hoy |
| Los filtros aplicados | No están publicados en el pack |
| El precio de regenerar | ~7–9 h, sin punto de guardado |
| El `conventional` publicado | Infracuenta en 41 moléculas (16 %) |

---

## 3. Los números verificados

### 3.1 Estadístico y significación

Los tres estadísticos son `(C−D) = 90` partido por una constante distinta, así
que **los tres dan el mismo z**. Elegir entre ellos reescala el tamaño de
efecto y no puede mover el contraste.

```
estadistico   divisor    valor   sd propia      z   p 2 colas
gamma           264,0   0,3409      0,1654   2,06       0,039
tau_a           300,0   0,3000      0,1456   2,06       0,039
tau_b           281,4   0,3198      0,1552   2,06       0,039
```

**Sensibilidad a los empates:** p = 0,0168 **idéntico** para 0, 5, 10, 20 y 36
empates acreditados. El nulo se calcula sobre el mismo denominador, así que
ambos lados se desplazan igual. Solo la tasa titular se mueve (67,0 % → 65,0 %).

### 3.2 La regla que gobierna toda cuenta de varianza

**En este proyecto, toda cuenta de varianza o potencia se gobierna por el número
de MOLÉCULAS, nunca por el de pares.** Factores medida/ingenua:

```
corte                juzg  ingenua  medida  ratio  min detectable
dentro de las 25      252   0,0315  0,0814   2,58          63,4 %
dentro de las 240  23 152   0,0033  0,0253   7,67          54,2 %
cruzados            4 849   0,0072  0,0472   6,56          57,8 %
```

Quien lea «23 152 pares» pensará en una n de 23 152 y se equivocará por 7,7.

### 3.3 Anidamiento de los dos paneles

Las 25 del panel chico están **enteras** dentro de las 265. Descomposición:

```
dentro de las 25        300  pares    0,86 %
dentro de las 240    28 680  pares   81,99 %
cruzados 25 x 240     6 000  pares   17,15 %
total C(265,2)       34 980           (suma exacta)
```

Los 25 aportan el 0,86 %: no pueden arrastrar el resultado del panel grande.
**El 99,1 % de la tabla es información nueva.** La dependencia que importa no es
el solape de pares, sino que las tres mitades comparten receptor, control,
estado conformacional y tubería de preparación.

**Reparto de papeles acordado:**
- **Las 240** — prueba principal de la tasa (54,2 % detectable).
- **Los cruzados** — diagnóstico direccional, vía el **residuo**, no vía la tasa.
- **Las 25** — el resultado de noviembre, que ya no se rehace desde el pack.

El residuo correcto es `rango medio en la TABLA − rango medio por AFINIDAD`, con
la **etiqueta de grupo permutada**. El rango crudo no sirve: las 25 son
legítimamente más afines, aunque solo por **1,06 sigmas** (117,5 frente a 133,0
esperado, sd 14,59, p = 0,29), así que el residuo tiene poco que descontar.

### 3.4 Reconstrucción independiente del panel desde ChEMBL

Descarga propia de las **1862** actividades Ki de CHEMBL210 (paginación
verificada: 1862 = `total_count`).

```
filtro: nM + relacion '=' + pchembl no nulo + sin data_validity_comment
   -> 796 actividades -> 620 MOLECULAS distintas
```

La otra sesión llega con 761 actividades. **Caminos distintos, mismo 620.** El
recuento de moléculas es robusto al detalle del filtro de actividades: **la
construcción del panel sí se reproduce desde ChEMBL hoy.** La irreproducibilidad
del informe está aguas abajo (scores, semilla, filtros), no en la selección.

Datos de la fuente, no del proyecto:
- **888 de 1862 (47,7 %)** no tienen `standard_value` ninguno.
  `standard_flag = 0` los identifica exactamente (conjuntos idénticos).
- De los 106 valores techo (1, 10, 100, 1000 µM), **91 llevan relación `>`** y se
  excluyen correctamente. Solo 9 pasan como `=`. **El censurado está bien tratado.**

### 3.5 Las bandas de afinidad

```
moleculas con UNA sola medida : 528 de 620   (85,2 %)
moleculas con >= 2 medidas    :  92 de 620   (14,8 %)
```

En el pack filtrado: **219 de 290** bandas vienen de una sola medida, **todas**
con `hi/lo` exactamente 3.

La regla es `lo = min(min(medidas), g/√3)` y `hi = max(max(medidas), g·√3)` — la
**unión** del rango observado y el suelo. Por construcción contiene siempre los
extremos. En **41 casos la banda es más ANCHA de lo que los datos pedían**, no
más estrecha.

Consecuencia: el suelo convencional retira del denominador los pares de
diferencia pequeña, que es **donde el acoplamiento acierta peor**. Va a la misma
lista que el `MolWt > 500` y el self-docking: cosas que no falsean nada y aun así
favorecen al método.

El convenio **no está en `core/`**: llega aplicado desde el pack, así que el
código no puede declararlo ni comprobarlo.

### 3.6 El filtro `MolWt > 500`

```
                   n    pKi medio   mediana   desv tip
MolWt >  500     196         8,34      8,37       1,58   <- se excluyen
MolWt <= 500     424         6,82      6,80       1,50   <- se quedan

diferencia: 1,52 pKi    z = -11,33    p < 0,0001
dispersion del panel: sd 1,683 -> 1,503   (-10,7 %)
```

**Retira el tercio más potente del panel.** No es higiene técnica neutra.

El peso es un proxy mediocre del mecanismo real (grados de libertad
torsionales). Con RDKit sobre las mismas 620:

```
correlacion peso <-> enlaces rotables:  r = 0,763   (r2 = 0,582)

                   rb>10   rb<=10
  MolWt > 500        147       50   <- 50 se tiran sin motivo mecanico
  MolWt <= 500        55      368   <- 55 flexibles se quedan
desacuerdo: 105 de 620  (16,9 %)
```

**Pero la disyuntiva no tiene salida buena**, y eso exculpa la elección:

```
rb          n   pKi medio   MolWt medio
0-5        71        6,44         321,5
5-8       172        6,86         352,6
8-11      175        6,93         422,3
11-15      94        7,54         516,2
15-99     108        8,99         697,3
```

La afinidad **sube monótonamente con la flexibilidad**. En este panel, «difícil
para el método» y «de alta afinidad» son **las mismas moléculas**. No existe
filtro que retire el mal régimen de Vina y deje intacto el rango de afinidad.

Lo que sí hay que cambiar es **qué se declara**. La frase honesta lleva el efecto
dentro: *se excluyeron 196 moléculas cuyo pKi medio es 1,5 unidades mayor,
estrechando el rango de afinidad del panel un 11 %*.

**Dirección sobre la tasa: no determinada.** Dos efectos opuestos (retirar el
extremo potente quita las comparaciones fáciles; estrechar la dispersión produce
más empates y deja los pares de hueco grande). Se resuelve recalculando el
estadístico sobre los dos paneles con los mismos scores.

### 3.7 El control

El bloque `site` del pack declara literalmente `"reference_ligand": "CAU"`.

Verificado en PDBe: **CAU = (2S)-1-(9H-carbazol-4-iloxi)-3-(isopropilamino)-
propan-2-ol, C₁₈H₂₂N₂O₂, peso 298,379.** El carazolol de ChEMBL
(`CC(C)NCC(O)COc1cccc2[nH]c3ccccc3c12`) pesa **298,39**. La misma molécula por
dos bases de datos independientes.

**El control del panel es el ligando co-cristalizado de la propia estructura
sobre la que se acopla.** Es self-docking, no validación. Y estaba escrito, con
ese nombre, en un campo llamado `reference_ligand`.

---

## 4. Estado iónico (pertinente a la preparación de ligandos)

**Melatonina** — `COc1ccc2[nH]cc(CCNC(C)=O)c2c1`: la amina de la triptamina está
acetilada (amida, no base). N–H del indol (pKa ~17) y de la amida (~15–17):
ninguno ioniza a pH 7,4. **Neutra.**

**Carazolol y el panel de β-bloqueantes** — amina secundaria, pKa ~9,2–9,5:

```
pKa 9,2  ->  98,4 % catiónica a pH 7,4
pKa 9,5  ->  99,2 % catiónica
```

Esa amina cargada forma el puente salino con **Asp113**, la interacción
definitoria del sitio. **Sin verificar: si los PDBQT se prepararon con las aminas
protonadas.** Un error uniforme desplazaría todas las puntuaciones a la vez y se
cancelaría en buena medida en una comparación de orden, pero la contribución de
la amina varía entre ligandos, así que añadiría ruido.

Consecuencia para MT1: la validación de ADRB2 se hizo con **cationes entrando a
un bolsillo abierto**. La melatonina es **neutra** y el bolsillo de MT1 está
sellado del disolvente con entrada lateral por membrana. El panel de ADRB2
transfiere menos de lo que sugería el argumento del tamaño.

---

## 5. Diseño de clave para la caché de poses

La huella actual es `sha256(pair + ligand_pdbqt)[:16]`: **sin caja, sin semilla,
sin exhaustividad.** Una rama de salto sobre esa huella reutilizaría poses de otra
configuración como buenas.

Diseño acordado:

> **La clave es el hash de `argv` más el contenido de todo fichero que `argv`
> nombre**, más la versión del binario.

Cubre tanto `--config fichero` como banderas sueltas, sin enumerar nada. Es la
frontera real del determinismo: si entran los mismos bytes, sale la misma pose.
Un campo nuevo cambia la clave **porque cambia los bytes**, no porque alguien se
acuerde de añadirlo a una lista.

**Único filo:** los mismos parámetros en distinto orden de banderas dan bytes
distintos y resultado idéntico. Se mitiga mientras `argv` se construya en un solo
sitio. Ordenar las banderas «por si acaso» añadiría una normalización que nadie
puede verificar que haga falta: lo correcto es dejar escrito el día en que haría
falta.

**No migrar las 99 poses de la corrida muerta**, aunque sean técnicamente
migrables: la caché nacería con 99 entradas cuya clave se asigna **por afirmación
y no por cálculo**, es decir una región que la invariante para la que existe no
cubre.

**Secuencia:** la caché **antes** de relanzar. La caché *es* el punto de guardado
que le faltaba a un trabajo de nueve horas.

---

## 6. Lo que no hay en disco

```
lo que haria falta                             lo que hay
segunda estructura de ADRB2 (cross-docking)    NO: solo 2rh1 y 1rx3
segunda diana con afinidades medidas           NO: bacterial y voc sin cribar
conjunto reservado de moleculas                NO: las 355 excluidas no estan
```

Toda la evidencia de cribado del proyecto descansa sobre **una diana, una
estructura y el ligando co-cristalizado de esa estructura como control**.

PDBe da **153 entradas** para P07550, así que bajar una segunda estructura no es
la dificultad. La dificultad es **elegirla**: mismo estado conformacional
(inactivo, para antagonistas) y ligando co-cristalizado de **otro quimiotipo** —
si el segundo cristal trae otra ariloxipropanolamina, el problema se mueve y no
se va.

---

## 7. Hallazgos del auditor: marcador

| Hallazgo | Veredicto |
|---|---|
| El nulo permuta etiquetas de molécula | confirmado desde la fuente |
| El 94,3 % era sintético | confirmado, con la fórmula |
| El control es self-docking puro | **confirmado — el más grave** |
| «tau = 0,34» es gamma, no tau | confirmado |
| Un panel MT1 sería más débil | **refutado: 898 frente a 620** |
| Excluir empates infla la significación | retirado por el auditor; 0 empates |
| El filtro quiral rompe el anidamiento | refutado: los 25 están en los 265 |
| El mecanismo estructural del sesgo | **retractado**: la dirección va 30 a 1 en contra |
| «A dos colas no alcanza» | **falso: 0,039.** Error de escala |
| Las 298 actividades en cortes redondos | **refutado: son 5** |
| `MolWt > 500` halaga al método | **confirmado y medido** |
| Falta la prueba de simetría | aceptada, codificada, en verde |
| Los cruzados son el corte más potente | **refutado: es el menos potente** |
| La banda ±√3 es demasiado estrecha | **invertido: es demasiado ancha** |

**Seis de catorce caídos**, la mayoría por medición propia o por refutación de la
sesión auditada.

---

## 8. Lecciones metodológicas

**1. El registro por encima del criterio.** Tres veces el criterio falló y las
tres las atrapó el hecho de que hubiera un número anotado con su procedencia al
lado. Escribir de dónde sale cada cifra no es burocracia: es lo que queda
funcionando cuando el juicio no.

**2. El modo de fallo del auditor.** Tres veces se midió contra una regla que no
era la escrita: dos tratando la advertencia como prosa, una tratando la fórmula
como prosa. No es descuido aritmético — es tratar la restricción del cálculo como
texto.

**3. «Qué dirección» casi siempre se contesta «mídelo».** Tres veces el signo
resultó indeterminable por argumento. Y la dirección sobre la **tasa** nunca es
la dirección sobre el **contraste**: el nulo usa el mismo denominador y ambos
lados se desplazan igual.

**4. La única pieza que nadie tuvo que corregir fue `_nulo`**, que permutaba
moléculas desde el principio y lo explicaba en su docstring. Las dos sesiones la
contradijeron dos veces cada una mientras estaba delante, funcionando.

**5. Un trabajo de nueve horas sin punto de guardado no es caro: es frágil.** El
precio de regenerar no solo desincentiva regenerar — convierte cualquier
interrupción en pérdida total. Predicho el 24-dic, cumplido seis horas después
por un cierre de ventana: 99 de 265, 3,4 h de CPU perdidas.

**6. Auditar afirmaciones no basta, pero el `CAU` no era ese caso.** El auditor
alegó que la información del self-docking «estaba en dos campos adyacentes, y
auditar es mirar afirmaciones, no adyacencias». Falso: era una afirmación, con el
nombre del ligando escrito, en un campo llamado `reference_ligand`. La reflexión
elegante sobre los límites de la auditoría era una excusa por no haber leído un
campo.

---

## 9. Pendiente

- **Protonación de los 265 PDBQT** — no verificado; requiere los ficheros.
- **Panel MT1** (898 moléculas, CHEMBL1945) — no construido, por decisión del usuario.
- **Segunda estructura de ADRB2** — criterio fijado, estructura sin elegir.
- **Los tres números del corte** (240 / cruzados / residuo) — requieren la tabla,
  que requiere la caché, que requiere el veredicto del concilio.
- **Recalcular con y sin `MolWt > 500`** sobre los mismos scores, para fijar la
  dirección.

---

*Los datos crudos de ChEMBL y los scripts de análisis vivían en el scratchpad del
contenedor de la sesión y no sobreviven. Todo es reconstruible: las consultas
están descritas arriba y la paginación se verificó contra `total_count`.*
