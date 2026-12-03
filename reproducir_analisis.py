# -*- coding: utf-8 -*-
"""
Reproduce el análisis y las figuras del artículo (revisión de alcance preliminar sobre CRM en agencias de viajes PYMES).
Uso:  python reproducir_analisis.py            (desde la carpeta 05_codigo)
Lee:  ../03_registros/estudios_incluidos.csv, matriz_codificacion.csv, codebook_conceptos.csv, registros_recuperados.csv
Escribe: ../04_figuras/*.jpg (300 dpi), ../03_registros/metricas.json, red_nodos.csv, red_aristas.csv, ../03_registros/datos_completos.xlsx
Requisitos: pandas, numpy, matplotlib, networkx, openpyxl, pillow
NOTA: la red es de coocurrencia de CONCEPTOS CODIFICADOS por el redactor (no de palabras clave de bases de datos).
"""
import os, json, itertools
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import networkx as nx

BASE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(BASE, "..", "03_registros")
FIG = os.path.join(BASE, "..", "04_figuras")
os.makedirs(FIG, exist_ok=True)

inc = pd.read_csv(os.path.join(REG, "estudios_incluidos.csv"), encoding="utf-8-sig")
mat = pd.read_csv(os.path.join(REG, "matriz_codificacion.csv"), encoding="utf-8-sig")
cb = pd.read_csv(os.path.join(REG, "codebook_conceptos.csv"), encoding="utf-8-sig")
rec = pd.read_csv(os.path.join(REG, "registros_recuperados.csv"), encoding="utf-8-sig")
codes = list(cb["codigo"])
names = dict(zip(cb["codigo"], cb["definicion"]))
SHORT = {"B1":"Financiera","B2":"Dirección","B3":"Comunicación/empleados","B4":"Habilidades digitales","B5":"Datos e integración",
         "B6":"Resistencia al cambio","B7":"Estrategia","B8":"Contexto sectorial","B9":"Entorno/oferta",
         "V-TEC":"Tecnología","V-ORG":"Organización","V-CAP":"Capacidades humanas","V-ENT":"Entorno","V-PROC":"Proceso CRM",
         "I1":"Adopción/uso","I2":"Proceso relacional","I3":"Resultado cliente","I4":"Resultado económico"}
IBERO = {"España", "México", "Colombia", "Ecuador"}
inc["region"] = inc["pais"].apply(lambda p: "Iberoamérica" if p in IBERO else ("No determinada" if p == "n/d" else "Otras regiones"))
df = inc.merge(mat, on="id")

DPI = 300
def save(fig, name):
    p = os.path.join(FIG, name)
    fig.savefig(p, dpi=DPI, format="jpg", pil_kwargs={"quality": 95}, bbox_inches="tight", facecolor="white")
    plt.close(fig)

# ------------------------------------------------------------- METRICAS
cnt = {c: int(df[c].sum()) for c in codes}
cnt_ib = {c: int(df.loc[df.region == "Iberoamérica", c].sum()) for c in codes}
cnt_A = {c: int(df.loc[df.nivel_evidencia == "A", c].sum()) for c in codes}
mean_year = {c: (float(df.loc[df[c] == 1, "anio"].mean()) if cnt[c] else None) for c in codes}
G = nx.Graph()
for c in codes: G.add_node(c, n=cnt[c], year=mean_year[c])
edges = []
for a, b in itertools.combinations(codes, 2):
    w = int(((df[a] == 1) & (df[b] == 1)).sum())
    if w > 0:
        G.add_edge(a, b, weight=w); edges.append((a, b, w))
comms = list(nx.algorithms.community.greedy_modularity_communities(G, weight="weight"))
comm_of = {}
for i, cset in enumerate(comms):
    for n in cset: comm_of[n] = i + 1
pd.DataFrame([[c, SHORT[c], names[c], cnt[c], cnt_ib[c], cnt_A[c], mean_year[c], comm_of.get(c), G.degree(c, weight="weight")] for c in codes],
             columns=["codigo","etiqueta","definicion","n_estudios","n_iberoamerica","n_nivelA","anio_medio","cluster","fuerza_total"]).to_csv(
    os.path.join(REG, "red_nodos.csv"), index=False, encoding="utf-8-sig")
pd.DataFrame(sorted(edges, key=lambda x: -x[2]), columns=["concepto_a","concepto_b","estudios_compartidos"]).to_csv(
    os.path.join(REG, "red_aristas.csv"), index=False, encoding="utf-8-sig")
codes_per_study = df[codes].sum(axis=1)
met = {
 "n_incluidos": int(len(df)),
 "por_nivel": df["nivel_evidencia"].value_counts().to_dict(),
 "por_region": df["region"].value_counts().to_dict(),
 "por_sector": df["sector"].value_counts().to_dict(),
 "por_anio": {int(k): int(v) for k, v in df["anio"].value_counts().sort_index().items()},
 "por_pais": df["pais"].value_counts().to_dict(),
 "n_agencias_de_viajes": int(df["sector"].str.contains("gencias").sum()),
 "n_registros_examinados": int(len(rec)),
 "decisiones": rec["decision"].value_counts().to_dict(),
 "conteo_conceptos": cnt, "conteo_iberoamerica": cnt_ib, "conteo_nivelA": cnt_A, "anio_medio": mean_year,
 "n_nodos": G.number_of_nodes(), "n_aristas": G.number_of_edges(), "densidad_red": round(nx.density(G), 3),
 "n_clusters": len(comms), "clusters": {str(i + 1): sorted(list(c)) for i, c in enumerate(comms)},
 "top_pares": [list(e) for e in sorted(edges, key=lambda x: -x[2])[:8]],
 "conceptos_por_estudio_media": round(float(codes_per_study.mean()), 2),
 "estudios_sin_codigos": int((codes_per_study == 0).sum()),
}
json.dump(met, open(os.path.join(REG, "metricas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# ------------------------------------------------------------- FIG 1: FLUJO
dec = rec["decision"].value_counts().to_dict()
fig, ax = plt.subplots(figsize=(7.2, 5.4)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
def box(x, y, w, h, t, fc="#E8EEF5", ec="#1F3A5F", fs=7.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)
def arr(x1, y1, x2, y2): ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=13, lw=1.4, color="#444"))
box(8, 84, 84, 12, "IDENTIFICACIÓN\n27 consultas vía buscador web (dirigidas a SciELO, Dialnet, Redalyc, Latindex/MIAR y web general)\n+ 5 lecturas de páginas (web_fetch). Sin acceso nativo a EBSCO, Lens.org, Scopus ni WoS", fs=7.2)
arr(50, 84, 50, 76)
box(20, 63, 60, 12, "Registros examinados y registrados (n = %d)\nde los cuales %d proceden de la fase previa y de esta" % (len(rec), len(inc)), fc="#F3F6FA")
arr(50, 63, 50, 55)
box(8, 38, 40, 16, "Excluidos (n = %d)\nDocumentos comerciales, tesis de caso único,\nsector no turístico o sin CRM" % dec.get("Excluido", 0), fc="#F6D9D5", ec="#B5473A")
box(52, 38, 40, 16, "Pendientes de verificación (n = %d)\nrelevantes, pero faltan datos\nbibliográficos o lectura completa" % dec.get("Pendiente", 0), fc="#FFF4DC", ec="#B88A1E")
arr(50, 55, 28, 54); arr(50, 55, 72, 54)
arr(50, 38, 50, 28)
box(14, 10, 72, 17, "INCLUIDOS en la síntesis (n = %d)\nNivel A: %d · B: %d · C: %d\nIberoamérica: %d · Otras regiones: %d · No determinada: %d" % (
    len(inc), (df.nivel_evidencia == "A").sum(), (df.nivel_evidencia == "B").sum(), (df.nivel_evidencia == "C").sum(),
    (df.region == "Iberoamérica").sum(), (df.region == "Otras regiones").sum(), (df.region == "No determinada").sum()), fc="#D9EFDC", ec="#2E7D45")
ax.text(50, 3, "Diagrama adaptado de PRISMA-ScR; la fase previa no registró uno a uno los descartes.", ha="center", fontsize=6.8, style="italic", color="#555")
save(fig, "fig1_flujo_seleccion.jpg")

# ------------------------------------------------------------- FIG 2: DESCRIPCION
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.8))
yrs = df["anio"].value_counts().sort_index()
axs[0].bar(yrs.index.astype(str), yrs.values, color="#2F5C99"); axs[0].set_title("Estudios por año", fontsize=9)
axs[0].tick_params(axis="x", rotation=90, labelsize=7); axs[0].tick_params(axis="y", labelsize=7)
sec = df["sector"].value_counts().sort_values()
axs[1].barh(sec.index, sec.values, color="#2E7D45"); axs[1].set_title("Estudios por sector", fontsize=9); axs[1].tick_params(labelsize=6.5)
ct = pd.crosstab(df["region"], df["nivel_evidencia"]).reindex(columns=["A", "B", "C"], fill_value=0)
bottom = np.zeros(len(ct)); cols = {"A": "#1F3A5F", "B": "#6C8EBF", "C": "#E0B04A"}
for lv in ct.columns:
    axs[2].bar(ct.index, ct[lv], bottom=bottom, label="Nivel " + lv, color=cols[lv]); bottom += ct[lv].values
axs[2].set_title("Región × nivel de evidencia", fontsize=9); axs[2].legend(fontsize=7); axs[2].tick_params(axis="x", labelsize=7, rotation=15); axs[2].tick_params(axis="y", labelsize=7)
fig.tight_layout(); save(fig, "fig2_descripcion_corpus.jpg")

# ------------------------------------------------------------- FIG 3 y 4: RED (tipo VOSviewer)
pos = nx.spring_layout(G, weight="weight", seed=11, k=2.6, iterations=500)
pal = ["#2F5C99", "#B5473A", "#2E7D45", "#B88A1E", "#7B4FA3", "#2A8C8C"]
def draw_net(color_by, fname, title):
    fig, ax = plt.subplots(figsize=(8.0, 6.4)); ax.axis("off")
    for a, b, d in G.edges(data=True):
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="#9AA5B1", lw=0.4 + 0.8 * d["weight"], alpha=0.45, zorder=1)
    sizes = [70 + 95 * G.nodes[n]["n"] for n in G.nodes]
    if color_by == "cluster":
        cc = [pal[(comm_of[n] - 1) % len(pal)] for n in G.nodes]
        sc = ax.scatter([pos[n][0] for n in G.nodes], [pos[n][1] for n in G.nodes], s=sizes, c=cc, edgecolors="white", linewidths=1.4, zorder=2)
    else:
        vals = [G.nodes[n]["year"] if G.nodes[n]["year"] else np.nan for n in G.nodes]
        sc = ax.scatter([pos[n][0] for n in G.nodes], [pos[n][1] for n in G.nodes], s=sizes, c=vals, cmap="viridis", edgecolors="white", linewidths=1.4, zorder=2)
        cbar = fig.colorbar(sc, ax=ax, shrink=0.6, pad=0.02); cbar.set_label("Año medio de publicación de los estudios", fontsize=8)
    for n in G.nodes:
        ax.annotate("%s %s" % (n, SHORT[n]), (pos[n][0], pos[n][1]), xytext=(0, -11 - 0.0 * G.nodes[n]["n"]), textcoords="offset points", ha="center", va="top", fontsize=6.4, zorder=4, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.78))
    ax.set_title(title, fontsize=10)
    ax.text(0.5, -0.04, "Tamaño del nodo = n.º de estudios; grosor de la línea = estudios que comparten ambos conceptos.\nRed de conceptos codificados (no de palabras clave de bases de datos).",
            transform=ax.transAxes, ha="center", va="top", fontsize=6.8, style="italic", color="#555")
    save(fig, fname)
draw_net("cluster", "fig3_red_coocurrencia_clusters.jpg", "Mapa de coocurrencia de conceptos codificados (clusters por modularidad)")
draw_net("year", "fig4_red_coocurrencia_overlay_anio.jpg", "Mapa de coocurrencia: superposición por año medio de publicación")

# ------------------------------------------------------------- FIG 5: MAPA DE EVIDENCIA (heatmap)
order = df.sort_values(["nivel_evidencia", "anio"]).reset_index(drop=True)
M = order[codes].values
fig, ax = plt.subplots(figsize=(8.2, 8.8))
ax.imshow(M, cmap="Blues", vmin=0, vmax=1.4, aspect="auto")
ax.set_xticks(range(len(codes))); ax.set_xticklabels(codes, rotation=90, fontsize=7)
ax.set_yticks(range(len(order))); ax.set_yticklabels(["%s · %s [%s]" % (r.id, r.clave, r.nivel_evidencia) for r in order.itertuples()], fontsize=6.6)
ax.set_xticks(np.arange(-.5, len(codes), 1), minor=True); ax.set_yticks(np.arange(-.5, len(order), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=0.8); ax.tick_params(which="minor", length=0)
for xb in [8.5, 13.5]: ax.axvline(xb, color="#B5473A", lw=1.2)
ax.set_title("Mapa de evidencia: estudios × conceptos (barreras | variables | indicadores)", fontsize=9)
save(fig, "fig5_mapa_evidencia.jpg")

# ------------------------------------------------------------- FIG 6: MARCO INTEGRADO con n de estudios
fig, ax = plt.subplots(figsize=(7.6, 5.2)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
cols3 = [(2, "BARRERAS", "#F6D9D5", "#B5473A", ["B1","B2","B3","B4","B5","B6","B7","B8","B9"]),
         (36, "VARIABLES", "#D9E5F6", "#2F5C99", ["V-TEC","V-ORG","V-CAP","V-ENT","V-PROC"]),
         (70, "INDICADORES", "#D9EFDC", "#2E7D45", ["I1","I2","I3","I4"])]
for x, t, fc, ec, items in cols3:
    ax.text(x + 14, 97, t, ha="center", fontsize=10.5, fontweight="bold", color=ec)
    n = len(items); top, bot, gap = 92, 3, 1.6; h = (top - bot - gap * (n - 1)) / n
    for i, c in enumerate(items):
        y = top - (i + 1) * h - i * gap
        ax.add_patch(FancyBboxPatch((x, y), 28, h, boxstyle="round,pad=0.2,rounding_size=1.2", fc=fc, ec=ec, lw=1.0))
        ax.text(x + 14, y + h / 2, "%s · %s\n(n = %d estudios)" % (c, SHORT[c], cnt[c]), ha="center", va="center", fontsize=6.8)
for xs, xe in [(31, 35.5), (65, 69.5)]:
    ax.add_patch(FancyArrowPatch((xs, 47), (xe, 47), arrowstyle="-|>", mutation_scale=16, lw=1.8, color="#444"))
ax.text(50, 0, "Marco propuesto; n = estudios incluidos que respaldan cada concepto en la codificación preliminar.", ha="center", fontsize=6.6, style="italic", color="#555")
save(fig, "fig6_marco_integrado.jpg")

# ------------------------------------------------------------- EXCEL con todas las tablas
with pd.ExcelWriter(os.path.join(REG, "datos_completos.xlsx")) as xw:
    inc.to_excel(xw, sheet_name="estudios_incluidos", index=False)
    mat.to_excel(xw, sheet_name="matriz_codificacion", index=False)
    cb.to_excel(xw, sheet_name="codebook", index=False)
    rec.to_excel(xw, sheet_name="registros_recuperados", index=False)
    pd.read_csv(os.path.join(REG, "red_nodos.csv"), encoding="utf-8-sig").to_excel(xw, sheet_name="red_nodos", index=False)
    pd.read_csv(os.path.join(REG, "red_aristas.csv"), encoding="utf-8-sig").to_excel(xw, sheet_name="red_aristas", index=False)
    pd.read_csv(os.path.join(BASE, "..", "02_busquedas", "bitacora_busquedas.csv"), encoding="utf-8-sig").to_excel(xw, sheet_name="bitacora_busquedas", index=False)
    pd.read_csv(os.path.join(BASE, "..", "02_busquedas", "plantilla_busqueda_nativa.csv"), encoding="utf-8-sig").to_excel(xw, sheet_name="plantilla_busqueda_nativa", index=False)
print("OK: figuras, metricas.json, red_nodos.csv, red_aristas.csv y datos_completos.xlsx generados")
