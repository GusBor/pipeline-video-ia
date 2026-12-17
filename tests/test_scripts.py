import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import enviar_para_comfyui as enviar  # noqa: E402
import organizar_saidas as organizar  # noqa: E402

WORKFLOW = {
    "6": {"inputs": {"text": ""}},
    "7": {"inputs": {"text": ""}},
    "52": {"inputs": {"image": ""}},
    "57": {"inputs": {"noise_seed": 0}},
    "50": {"inputs": {"width": 0, "height": 0}},
    "58": {"inputs": {"filename_prefix": ""}},
}
MAPA = {k: v for k, v in json.loads((RAIZ / "workflows/mapa_nos.json").read_text()).items()
        if not k.startswith("_")}


class TestEnviar(unittest.TestCase):
    def test_le_so_clipes_i2v(self):
        clipes = enviar.ler_clipes(RAIZ / "prompts/episodio-01-batata.csv")
        self.assertEqual(len(clipes), 12)          # 14 clipes, 2 são de transição
        self.assertTrue(all(c["modo"] == "i2v" for c in clipes))

    def test_filtra_clipes(self):
        clipes = enviar.ler_clipes(RAIZ / "prompts/episodio-01-batata.csv", ["03", "04"])
        self.assertEqual([c["clipe"] for c in clipes], ["03", "04"])

    def test_preenche_workflow_sem_alterar_original(self):
        clipe = {"clipe": "04", "prompt_movimento": "slow pan"}
        job = enviar.montar_job(WORKFLOW, MAPA, clipe, "clipe04.png", 42, 480, 848)
        self.assertEqual(job["6"]["inputs"]["text"], "slow pan")
        self.assertEqual(job["52"]["inputs"]["image"], "clipe04.png")
        self.assertEqual(job["57"]["inputs"]["noise_seed"], 42)
        self.assertEqual(job["50"]["inputs"]["height"], 848)
        self.assertEqual(job["58"]["inputs"]["filename_prefix"], "c04_seed42")
        self.assertEqual(WORKFLOW["6"]["inputs"]["text"], "")

    def test_no_inexistente_da_erro_claro(self):
        with self.assertRaises(KeyError):
            enviar.montar_job({}, MAPA, {"clipe": "01", "prompt_movimento": ""}, "x.png", 1, 1, 1)


class TestOrganizar(unittest.TestCase):
    def test_move_e_numera_takes(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp, "output"), Path(tmp, "saidas")
            origem.mkdir()
            for nome in ["c04_seed11_00001_.mp4", "c04_seed22_00001_.mp4",
                         "c05_seed33_00001_.mp4", "outra_coisa.png"]:
                (origem / nome).write_bytes(b"x")
            feitos = organizar.organizar(origem, destino)
            self.assertEqual(len(feitos), 3)
            self.assertTrue((destino / "c04/take1.mp4").exists())
            self.assertTrue((destino / "c04/take2.mp4").exists())
            self.assertTrue((destino / "c05/take1.mp4").exists())
            self.assertTrue((origem / "outra_coisa.png").exists())
            self.assertIn("seed", (destino / "indice.csv").read_text())

    def test_continua_numeracao_em_nova_rodada(self):
        with tempfile.TemporaryDirectory() as tmp:
            origem, destino = Path(tmp, "output"), Path(tmp, "saidas")
            origem.mkdir()
            (origem / "c03_seed1_00001_.mp4").write_bytes(b"x")
            organizar.organizar(origem, destino)
            (origem / "c03_seed2_00001_.mp4").write_bytes(b"x")
            organizar.organizar(origem, destino)
            self.assertTrue((destino / "c03/take2.mp4").exists())


if __name__ == "__main__":
    unittest.main()
