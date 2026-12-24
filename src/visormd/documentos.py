"""Los documentos que acompañan a VisorMD: la ayuda, la sintaxis y las novedades."""

from pathlib import Path


def incluido(instalado, en_repositorio):
    """Un documento de VisorMD: junto al programa instalado o en su sitio del repositorio."""
    junto = Path(__file__).parent / instalado
    return next((r for r in (junto, Path(__file__).parents[2] / en_repositorio) if r.is_file()), junto).resolve()
AYUDA = incluido("AYUDA.md", "AYUDA.md")
SINTAXIS = incluido("documentos/sintaxis.md", "recursos/documentos/sintaxis.md")
NOVEDADES = incluido("CHANGELOG.md", "CHANGELOG.md")
# Los que se leen como la ayuda: de solo lectura y con salida a lo que se estaba haciendo
INCLUIDOS = (AYUDA, SINTAXIS, NOVEDADES)
