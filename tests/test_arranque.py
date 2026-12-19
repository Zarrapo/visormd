import unittest

import comun  # noqa: F401  (añade src a la ruta)
from visormd.__main__ import preparar_entorno


class Pruebas(unittest.TestCase):
    def test_define_las_variables_antes_de_arrancar_qt(self):
        entorno = {"WAYLAND_DISPLAY": "wayland-0"}
        preparar_entorno(entorno)
        self.assertEqual((entorno["force_s3tc_enable"], entorno["EGL_PLATFORM"]), ("true", "wayland"))

    def test_fuera_de_wayland_no_fija_egl_y_respeta_lo_que_haya(self):
        for base in ({}, {"WAYLAND_DISPLAY": "wayland-0", "QT_QPA_PLATFORM": "xcb"}):
            preparar_entorno(base)
            self.assertNotIn("EGL_PLATFORM", base)
        entorno = {"force_s3tc_enable": "false"}
        preparar_entorno(entorno)
        self.assertEqual(entorno["force_s3tc_enable"], "false")


if __name__ == "__main__":
    unittest.main()
