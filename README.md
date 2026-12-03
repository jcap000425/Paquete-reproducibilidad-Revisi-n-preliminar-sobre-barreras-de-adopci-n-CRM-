PAQUETE DE REPRODUCIBILIDAD
Artículo: Barreras, variables e indicadores para la adopción de CRM en agencias de viajes PYMES (revisión de alcance preliminar)
Autor: José Carlos Aguila Pérez · Versión del 2026-11-28

QUÉ ES ESTE ESTUDIO
Revisión de alcance PRELIMINAR (no sistemática), reportada con PRISMA-ScR. Se elaboró con apoyo de un asistente de IA a partir de búsquedas web dirigidas
a repositorios abiertos (SciELO, Dialnet, Redalyc, repositorios institucionales) y lectura de páginas de editoriales.

LIMITACIONES QUE DEBES CONOCER
- NO se ejecutaron búsquedas nativas en EBSCO, Lens.org, Scopus ni Web of Science (sin acceso). Latindex/MIAR solo se usaron para calidad editorial de revistas.
- Los 27 "resultados de búsqueda" no son exportaciones de bases de datos: son las consultas web realmente ejecutadas (02_busquedas/bitacora_busquedas.csv).
- Un solo revisor; sin doble cribado. La codificación se basó en lo leído (resúmenes, páginas de editorial, textos abiertos).
- Los "mapas tipo VOSviewer" son redes de coocurrencia de CONCEPTOS CODIFICADOS (no de palabras clave bibliográficas). Se generaron con networkx.

CÓMO REPRODUCIR
1. Instala dependencias:  pip install -r 05_codigo/requirements.txt
2. Ejecuta:  cd 05_codigo && python reproducir_analisis.py
   Regenera: 04_figuras/*.jpg (300 dpi), 03_registros/metricas.json, red_nodos.csv, red_aristas.csv y datos_completos.xlsx.
3. Para AMPLIAR la revisión con tus accesos:
   a) Abre 02_busquedas/plantilla_busqueda_nativa.csv y ejecuta cada cadena (ver cadenas_de_busqueda_por_repositorio.txt) en EBSCO, SciELO, Dialnet, Redalyc, Lens.org, OpenAlex.
   b) Exporta resultados (RIS/CSV), deduplica (p. ej., Zotero), criba con un segundo revisor y añade filas a registros_recuperados.csv y estudios_incluidos.csv.
   c) Añade una fila por estudio a matriz_codificacion.csv (1 = el estudio respalda el concepto; ver codebook_conceptos.csv).
   d) Vuelve a ejecutar reproducir_analisis.py.
4. Verifica cada dato y cita contra la fuente original antes de enviar a una revista.

BITÁCORA DE DECISIONES
2026-11-28  Se cambia de revisión sistemática a revisión de alcance preliminar por falta de acceso a Scopus/WoS.
2026-11-28  Se excluyen documentos comerciales y tesis de grado de caso único; seis registros relevantes quedan pendientes de verificación.
2026-11-28  Pariona (2018) y Di Renzo (2024) no se localizaron: no se citan.

ARCHIVOS
01_protocolo/  02_busquedas/  03_registros/  04_figuras/  05_codigo/  06_documentos/  (ver Anexo C del artículo)
