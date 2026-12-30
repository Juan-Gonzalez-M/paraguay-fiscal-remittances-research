"""Tests of the Table 58 remittances repository. Tolerances: config/parity_tolerances.md (fixed before running; nothing is adjusted)."""
import csv, hashlib, math, os, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
XLSX_SHA = "25818cb75022083e13cab48e773038b4f4c82557fa6e307ec50b428eefd9f0ae"
# SIN_FRED=1 (set by run_all.sh when the FRED copies are missing or differ): the SHA-256 of the two FRED inputs is not checked.
SIN_FRED = os.environ.get("SIN_FRED") == "1"

def rows(p):
    with (ROOT / p).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

class Inputs(unittest.TestCase):
    def test_sha256_de_insumos(self):
        for r in rows("config/sources.csv"):
            if r["file_name"].startswith("data/raw/"):
                if SIN_FRED and r["file_name"].startswith("data/raw/FRED_"):
                    continue  # not redistributed; verified by src/common/download_fred.py when present
                self.assertEqual(hashlib.sha256((ROOT / r["file_name"]).read_bytes()).hexdigest(), r["sha256"], r["file_name"])

    def test_filas_y_meses(self):
        x = rows("data/raw/series_mensual_cuadro58.csv")
        self.assertEqual(len(x), 3315)
        self.assertEqual(len({r["serie"] for r in x}), 15)
        self.assertEqual(len({r["fecha"] for r in x}), 221)
        self.assertEqual((min(r["fecha"] for r in x), max(r["fecha"] for r in x)), ("2008-01-01", "2026-05-01"))
        self.assertEqual(len({(r["serie"], r["fecha"]) for r in x}), 3315)
        self.assertTrue(all(r["escala"] == "thousands" and r["tabla"] == "CUADRO 58" and r["nivel_verificacion"] == "Preliminar" for r in x))

    def test_sin_archivos_fuera_de_alcance(self):
        prohibido = ("cuadro_7", "cuadro_9", "cuadro_14", "cuadro_23", "cuadro_60", "imf", "fmi", "exchange_rates", "consumo", "deposit", "vix", ".duckdb")
        for p in (ROOT / "data").rglob("*"):
            if p.is_file():
                self.assertFalse(any(k in p.name.lower() for k in prohibido), p)
        self.assertFalse(list(ROOT.rglob("*.duckdb")))
        self.assertEqual({r["serie"][:18] for r in rows("data/raw/series_mensual_cuadro58.csv")}, {"remesas_cuadro_58_"})
        self.assertLessEqual({p.name for p in (ROOT / "data/raw").glob("FRED_*")}, {"FRED_DEXUSEU_M_avg.csv", "FRED_LRHUTTTTESM156S.csv"})

    def test_xlsx_si_esta(self):
        sys.path.insert(0, str(ROOT / "tests"))
        import data_root
        heavy = data_root.external()
        cand = list(heavy.glob("*.xlsx")) or list((ROOT / "data/raw").glob("*.xlsx"))
        if not cand:
            self.skipTest("xlsx not in $FISCAL_DATA_DIR (default data/external/) nor data/raw/; sheet-level check not run: download the annex (address in DATA_SOURCES.md) and put it there")
        sys.path.insert(0, str(ROOT / "src" / "common"))
        import cuadro58_xlsx
        d, n = cuadro58_xlsx.main(str(cand[0]), str(ROOT / "data/raw/series_mensual_cuadro58.csv"))
        self.assertEqual(n, 3315); self.assertLessEqual(d, 1e-9)

class Paridad(unittest.TestCase):
    def test_paridad_con_referencia(self):
        t = {r["bloque"]: r for r in rows("results/05-parity/paridad_referencia.csv")}
        c = t["cuadro_58"]
        self.assertEqual((int(c["obs_repo"]), int(c["obs_referencia"]), int(c["faltantes"]), int(c["filas_con_metadato_distinto"])), (3315, 3315, 0, 0))
        for r in t.values():
            self.assertLessEqual(float(r["max_abs_diff"]), 1e-10)
            self.assertEqual(int(r["faltantes"]), 0)

    def test_resumen_origenes_cifras_readme(self):
        e = {r["origen"]: r for r in rows("results/01-estimate/resumen_origenes.csv")}["europa_espana"]
        self.assertEqual((int(e["meses_lider"]), int(e["meses_totales"])), (214, 221))
        self.assertEqual(round(100 * float(e["participacion_acumulada"]), 1), 51.6)
        self.assertEqual(round(100 * float(e["participacion_media"]), 1), 51.5)

    def test_conciliacion(self):
        c = rows("results/01-estimate/conciliacion_mensual.csv")
        self.assertEqual(len(c), 221)
        self.assertLessEqual(max(abs(float(r["residual"])) for r in c), 1e-9)
        self.assertTrue(all(r["estado"] == "conciliado" for r in c))

    def test_participacion_2008(self):
        w = [r for r in rows("results/01-estimate/pesos_fijos.csv") if r["base"] == "2008" and r["origen"] in
             ("europa_espana", "america_del_norte_ee_uu", "america_latina_argentina")]
        self.assertEqual(len(w), 3)
        self.assertEqual(round(100 * sum(float(r["peso"]) for r in w), 2), 90.96)

    def test_salto_2011(self):
        t = [r for r in rows("results/02-break-2011/descripcion_salto_2011.csv") if r["serie"] == "total"][0]
        self.assertEqual(round(float(t["razon_2011H2_2010H2"]), 2), 1.85)

    def test_pronostico_espana(self):
        m = {r["benchmark"]: r for r in rows("results/01-estimate/evaluacion_pareada.csv") if r["ventana"] == "expansiva" and r["episodio"] == "todos"}
        self.assertEqual(int(m["completo"]["n"]), 137)
        self.assertEqual(round(float(m["completo"]["RMSE"]), 3), 18.440)
        self.assertEqual(round(float(m["ar"]["RMSE"]), 3), 18.405)
        self.assertGreater(float(m["completo"]["RMSE"]), float(m["ar"]["RMSE"]))  # externals do not improve on the AR

    def test_pronostico_orden_por_mes_de_referencia(self):
        """Training rows and predictors are dated (by reference month) before the target month. This checks reference
        dates on current revised values, not publication dates: it is not a real-time check."""
        p = rows("results/01-estimate/pronosticos.csv")
        first = [r for r in p if r["ventana"] == "expansiva"][0]
        self.assertEqual((first["fecha"], first["max_label"], int(first["n_train"])), ("2015-01-01", "2014-12-01", 71))
        self.assertTrue(all(int(r["n_train"]) >= 60 for r in p if r["estado"] == "estimado_retrospectivo"))
        for r in p:
            if r["max_label"]: self.assertLess(r["max_label"], r["fecha"])
            if r["max_predictor"]: self.assertLess(r["max_predictor"], r["fecha"])

class IncertidumbrePerdida(unittest.TestCase):
    def test_existe_y_reproducible(self):
        f = rows("results/03-loss-uncertainty/incertidumbre_perdida_espana.csv")
        self.assertEqual(len(f), 1); r = f[0]
        self.assertNotIn("dm_p_bilateral_normal", r)  # not valid for nested models; not published
        self.assertEqual((int(r["n"]), int(r["bootstrap_bloque"]), int(r["bootstrap_replicas"]), int(r["semilla"]), int(r["dm_rezagos_newey_west"])),
                         (137, 12, 9999, 20261201, 12))
        sys.path.insert(0, str(ROOT / "src" / "03-loss-uncertainty"))
        import incertidumbre_perdida as ip
        d, _, _ = ip.loss_differential()
        means = ip.block_bootstrap(d, ip.BLOCK, ip.REPS, ip.SEED)
        stat, p, _ = ip.diebold_mariano(d, ip.NW_LAGS)
        for k, v in (("media_dif_perdida_cuadratica", sum(d) / len(d)), ("ic95_inferior", ip.quantile7(means, 0.025)),
                     ("ic95_superior", ip.quantile7(means, 0.975)), ("dm_estadistico", stat)):
            self.assertLessEqual(abs(float(r[k]) - v), 1e-12, k)

if __name__ == "__main__":
    unittest.main()
