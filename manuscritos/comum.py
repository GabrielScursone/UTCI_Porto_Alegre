"""Funções comuns para montar os specs JSON dos manuscritos."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pandas as pd
from PIL import Image

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def ler(pasta: Path, nome: str, **kw) -> pd.DataFrame:
    return pd.read_csv(pasta / f"{nome}.csv", sep=";", decimal=",", encoding="utf-8-sig", **kw)


def f(x, casas=2):
    """Número com ponto decimal (inglês) e sinal de menos tipográfico."""
    s = f"{x:.{casas}f}"
    return s.replace("-", "−")


class Spec:
    def __init__(self, line_numbers=True, size_pt=12, line_spacing=1.5, doc_title=""):
        self.d = {"font": "Times New Roman", "size_pt": size_pt, "line_spacing": line_spacing,
                  "line_numbers": line_numbers, "doc_title": doc_title, "blocks": []}

    def add(self, **b):
        self.d["blocks"].append(b)

    def title(self, t):
        self.add(type="title", text=t)

    def p(self, t, **kw):
        self.add(type="p", text=t, indent=kw.pop("indent", True), **kw)

    def plain(self, t, **kw):
        self.add(type="p", text=t, indent=False, **kw)

    def h1(self, t):
        self.add(type="h1", text=t)

    def h2(self, t):
        self.add(type="h2", text=t)

    def h3(self, t):
        self.add(type="h3", text=t)

    def pagebreak(self):
        self.add(type="pagebreak")

    def table(self, label, caption, header, rows, widths=None, note=None, size_pt=9):
        self.add(type="table", label=label, caption=caption, header=header, rows=rows,
                 widths=widths, note=note, size_pt=size_pt)

    def figure(self, path, label, caption, width_cm=16):
        w, h = Image.open(path).size
        self.add(type="figure", path=str(path), label=label, caption=caption, width_cm=width_cm,
                 w_px=w, h_px=h)

    def refs(self, lista):
        import unicodedata

        def chave(s):
            s = s.replace("ł", "l").replace("Ł", "L")
            return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
        for r in sorted(lista, key=chave):
            self.add(type="ref", text=r)

    def build(self, saida: Path):
        spec_path = saida.with_suffix(".json")
        spec_path.write_text(json.dumps(self.d, ensure_ascii=False, indent=1), encoding="utf-8")
        subprocess.run(["node", str(AQUI / "docx_builder.js"), str(spec_path), str(saida)], check=True)
        return saida


def texto_total(spec: Spec) -> str:
    partes = []
    for b in spec.d["blocks"]:
        if b["type"] in ("p", "h1", "h2", "h3", "title", "ref"):
            partes.append(b["text"])
        elif b["type"] == "table":
            partes.append(b["caption"])
            partes += [" ".join(map(str, r)) for r in [b["header"]] + b["rows"]]
            if b.get("note"):
                partes.append(b["note"])
        elif b["type"] == "figure":
            partes.append(b["caption"])
    return "\n".join(partes)
