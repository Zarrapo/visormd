import unittest

import comun  # noqa: F401  (añade src a la ruta)
from visormd.conversor import convertir, lineas_con_salto, lineas_titulos, tiene_apartado


class Conversor(unittest.TestCase):
    def test_tabla_en_su_caja(self):
        documento, _, _ = convertir("| a | b |\n| - | - |\n| 1 | 2 |\n")
        self.assertIn('<div class="tabla"><table>', documento)

    def test_bloques_de_codigo_para_copiar(self):
        _, _, bloques = convertir('```\necho "a < b && c"\n```\n\n    otro\n')
        self.assertEqual(bloques, ['echo "a < b && c"', "otro"])

    def test_indice(self):
        _, titulos, _ = convertir("# Uno\n\n## Dos\n")
        self.assertEqual(titulos[0]["children"][0]["name"], "Dos")

    def test_el_documento_no_puede_ejecutar_codigo(self):
        documento, _, _ = convertir("<script>alert(1)</script>")
        self.assertIn("default-src 'none'", documento)


def planos(titulos):
    return [t for p in titulos for t in (p, *planos(p["children"]))]


def cuerpo(texto):
    return convertir(texto)[0].split("<body>")[1]


class ComoEnGitHub(unittest.TestCase):
    def test_lista_y_tabla_sin_linea_en_blanco(self):
        self.assertIn("<li>uno</li>", cuerpo("Texto:\n- uno\n- dos"))
        self.assertIn("<td>1</td>", cuerpo("Texto:\n| a |\n|---|\n| 1 |"))
        self.assertNotIn("<li>", cuerpo("En el año\n1984. pasó"))  # no es una lista
        self.assertNotIn("<li>", cuerpo("```\nx:\n- a\n```"))

    def test_lista_anidada_con_dos_espacios(self):
        html = cuerpo("- a\n  - b\n    - c\n- d")
        self.assertEqual(html.count("<ul>"), 3)
        self.assertEqual(cuerpo("- a\n    - b").count("<ul>"), 2)  # como hasta ahora, con cuatro
        self.assertIn("<p>sigue</p>", cuerpo("- a\n\n  sigue\n\nfin").split("</li>")[0])

    def test_no_altera_los_bloques_de_codigo_sangrados(self):
        texto = "- a\n\n  ```sh\n  x\n  # no es un título\n  - y\n  ```\n"
        html = cuerpo(texto)
        self.assertNotIn("<h1", html)
        self.assertEqual(html.count("<li>"), 1)

    def test_un_elemento_vacio_no_convierte_en_titulo_el_anterior(self):
        for texto in ("- uno\n- ", "> - uno\n> - ", "1. uno\n- "):
            self.assertNotIn("<h2", cuerpo(texto), texto)
        self.assertIn("<li></li>", cuerpo("- uno\n- "))
        self.assertIn("<h2", cuerpo("texto\n- "))  # fuera de una lista sí es un título

    def test_bloque_de_codigo_dentro_de_una_lista(self):
        texto = "1. uno\n\n   ```sh\n   ls\n\n   # comentario\n     dentro\n   ```\n2. dos\n"
        documento, titulos, bloques = convertir(texto)
        self.assertEqual(bloques, ["ls\n\n# comentario\n  dentro"])
        self.assertEqual(titulos, [])
        html = documento.split("<body>")[1]
        self.assertEqual((html.count("<ol"), html.count("<li>")), (1, 2))  # la lista no se parte
        self.assertLess(html.index('class="caja"'), html.index("dos"))

    def test_bloque_de_codigo_en_cita_alerta_o_con_sangria(self):
        for texto in ("> ```sh\n> ls\n> ```", "> [!TIP]\n> ```\n> ls\n> ```", "  ```\n  ls\n  ```",
                      "- a\n  - b\n    ~~~\n    ls\n    ~~~"):
            self.assertEqual(convertir(texto)[2], ["ls"], texto)
        self.assertEqual(lineas_titulos("> ```\n> # no\n> ```\n# si"), (3,))

    def test_lo_dudoso_se_deja_como_esta(self):
        self.assertEqual(convertir("    ```\n    x\n    ```")[2], ["```\nx\n```"])  # ejemplo literal
        self.assertEqual(convertir("````\n  ```\n  x\n  ```\n````")[2], ["  ```\n  x\n  ```"])
        self.assertEqual(convertir("- a\n\n  ```\n  sin cierre")[2], [])
        self.assertEqual(convertir("> ```\n> x\nfuera\n```")[2], [])

    def test_titulos_repetidos_como_en_github(self):
        _, titulos, _ = convertir("## A\n## A\n## A\n## A-1\n")
        self.assertEqual([t["id"] for t in titulos], ["a", "a-1", "a-2", "a-1-1"])

    def test_el_boton_de_copiar_no_se_confunde_con_un_titulo(self):
        html = cuerpo("## C0\n\n```\nx\n```")
        self.assertIn('id="c0"', html)
        self.assertIn('id="copiar:0"', html)

    def test_una_almohadilla_al_continuar_un_elemento_no_es_un_titulo(self):
        for texto in ("  * a\n\n  * b (PR\n    #1589).", "* t\n\n  * a (PR\n    #15)."):
            self.assertEqual(convertir(texto)[1], [], texto)

    def test_apartados_de_otro_documento(self):
        self.assertTrue(tiene_apartado("## Más información", "más-información"))
        self.assertTrue(tiene_apartado('<a name="x"></a>', "x"))
        self.assertFalse(tiene_apartado("## Uno", "dos"))

    def test_el_indice_y_la_vista_coinciden_en_los_titulos(self):
        for texto in ("<!--\n# no\n-->\n# si", "```shell script\n# si\n```", "> ## si\n\n# si",
                      "Uno\n===\n\n- a\n---", "  ## no\n\n- # tampoco"):
            self.assertEqual(len(lineas_titulos(texto)), len(planos(convertir(texto)[1])), texto)

    def test_anclas_con_tildes(self):
        self.assertIn('id="características-y-más"', cuerpo("## Características y más"))

    def test_tachado_tareas_direcciones_y_notas(self):
        self.assertIn("<del>no</del>", cuerpo("~~no~~"))
        html = cuerpo("- [x] hecho\n- [ ] no")
        self.assertEqual((html.count('type="checkbox"'), html.count("checked=")), (2, 1))
        self.assertIn('<a href="https://example.org/a_(b)">https://example.org/a_(b)</a>.',
                      cuerpo("ver https://example.org/a_(b)."))
        self.assertEqual(cuerpo("[https://a.org](https://b.org) `https://c.org`").count("<a "), 1)
        self.assertIn('class="footnote"', cuerpo("a[^1]\n\n[^1]: nota"))


    def test_alertas_y_salto_con_barra(self):
        html = cuerpo("> [!NOTE]\n> una\n\n> [!WARNING]\n> otra")
        self.assertIn('<blockquote class="alerta nota">', html)
        self.assertIn('<blockquote class="alerta aviso">', html)
        self.assertNotIn("[!", html)
        self.assertNotIn("alerta", cuerpo("> texto [!NOTE] suelto"))
        self.assertIn("<br />", cuerpo("a\\\nb"))
        self.assertEqual(lineas_con_salto("a\\\nb"), {0})

    def test_la_cita_tras_una_alerta_queda_aparte(self):
        html = cuerpo("> [!CAUTION]\n> una\n\n> cita normal\n")
        self.assertEqual(html.count("<blockquote"), 2)
        self.assertLess(html.index("</blockquote>"), html.index("cita normal"))
        self.assertEqual(cuerpo("> [!NOTE]\n> a\n>\n> sigue").count("<blockquote"), 1)
        self.assertEqual(cuerpo("> uno\n\n> dos").count("<blockquote"), 1)  # sin alerta, como hasta ahora

    def test_listas_de_definicion(self):
        html = cuerpo("Término\n: Una\n:   Otra\n")
        self.assertIn("<dt>Término</dt>", html)
        self.assertEqual(html.count("<dd>"), 2)
        self.assertNotIn("<dl>", cuerpo("| a |\n| :--- |\n| b |"))

    def test_una_raya_no_es_una_lista(self):
        self.assertIn("<hr />", cuerpo("texto\n\n* * *\n"))
        self.assertNotIn("<li>", cuerpo("- - -"))


class Saltos(unittest.TestCase):
    def test_solo_marca_los_dos_espacios_que_cortan_la_linea(self):
        texto = "uno  \ndos\ntres  \n\n```\nx  \ny\n```\n\n    codigo  \n    mas\n# T  \nfin  "
        self.assertEqual(lineas_con_salto(texto), {0})


if __name__ == "__main__":
    unittest.main()
