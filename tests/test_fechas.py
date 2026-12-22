import datetime
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / 'calendario'))
import fechas


class Fechas(unittest.TestCase):
    def test_mover_cruza_el_anio(self):
        self.assertEqual(fechas.mover(2026, 12, 1), (2027, 1))
        self.assertEqual(fechas.mover(2026, 1, -1), (2025, 12))
        self.assertEqual(fechas.mover(2026, 12, -12), (2025, 12))

    def test_mover_respeta_limites(self):
        self.assertEqual(fechas.mover(1900, 1, -1), (1900, 1))
        self.assertEqual(fechas.mover(2199, 12, 12), (2199, 12))

    def test_cuadricula_lunes_y_domingo(self):
        self.assertEqual(fechas.cuadricula(2026, 12)[0], datetime.date(2026, 11, 30))
        self.assertEqual(fechas.cuadricula(2026, 12, 6)[0], datetime.date(2026, 11, 29))

    def test_cuadricula_siempre_contiene_el_mes(self):
        for primer_dia in (0, 6):
            for anio in range(2020, 2032):
                for mes in range(1, 13):
                    dias = fechas.cuadricula(anio, mes, primer_dia)
                    self.assertEqual(dias[0].weekday(), primer_dia)
                    self.assertIn(datetime.date(anio, mes, 1), dias[:7])
                    a, m = fechas.mover(anio, mes, 1)
                    self.assertIn(datetime.date(a, m, 1) - datetime.timedelta(days=1), dias)

    def test_bloque_anios(self):
        for anio in (1900, 2026, 2199):
            self.assertIn(anio, fechas.bloque_anios(anio))
            self.assertEqual(len(fechas.bloque_anios(anio)), 12)


if __name__ == '__main__':
    unittest.main()
