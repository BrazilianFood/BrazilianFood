"""Gera o ícone e compila o CoxinhadeFrango.exe na raiz do projeto.

Uso (na pasta do projeto)::

    .venv\\Scripts\\python -m pip install -r requirements-dev.txt
    .venv\\Scripts\\python launcher\\build_exe.py
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ICON = HERE / "coxinha.ico"


def draw_coxinha(size: int = 512) -> Image.Image:
    """Desenha a coxinha dourada (mesma ideia do icon.svg) em alta resolução."""
    s = size / 64  # o SVG original usa um quadro de 64x64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Contorno em gota: pontinha em cima, base arredondada
    pts = []
    import math

    # curva de gota: x = sen(t)·sen(t/2)^m, y = cos(t) — pontinha em cima, base redonda
    for i in range(361):
        t = i / 360 * 2 * math.pi
        x = 32 + 27 * math.sin(t) * math.sin(t / 2) ** 1.3
        y = 5 + 55 * (1 - math.cos(t)) / 2
        pts.append((x, y))
    shape = [(x * s, y * s) for x, y in pts]

    # sombra
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon([(x + 2 * s, y + 2 * s) for x, y in shape], fill=(0, 0, 0, 90))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(2 * s)))

    # preenchimento com degradê radial dourado -> laranja
    grad = Image.new("RGBA", img.size)
    gd = ImageDraw.Draw(grad)
    cx, cy = 26 * s, 40 * s
    stops = [(0.0, (255, 214, 120)), (0.55, (245, 165, 36)), (1.0, (199, 106, 16))]
    max_r = 42 * s
    for r in range(int(max_r), 0, -1):
        f = r / max_r
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= f <= p1:
                k = (f - p0) / (p1 - p0)
                color = tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)) + (255,)
                break
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(shape, fill=255)
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    d.line(shape + [shape[0]], fill=(138, 69, 8, 255), width=max(1, int(2 * s)), joint="curve")
    # "farinha de rosca"
    for x, y, r in [(22, 40, 1.6), (30, 46, 1.4), (40, 38, 1.6), (44, 48, 1.3), (26, 31, 1.2),
                    (36, 27, 1.2), (18, 49, 1.2), (35, 53, 1.3)]:
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=(138, 69, 8, 120))
    # brilho
    d.arc([14 * s, 24 * s, 40 * s, 60 * s], 190, 250, fill=(255, 243, 201, 150), width=int(2.5 * s))
    return img


def make_icon() -> None:
    big = draw_coxinha(512)
    big.save(ICON, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    big.resize((256, 256), Image.LANCZOS).save(HERE / "coxinha.png")
    print(f"Ícone: {ICON}")


def preparar_pacote(destino: Path) -> Path:
    """Copia o código da Coxinha (sem caches) para ir dentro do .exe (instalação portátil)."""
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(ROOT / "app", destino / "app", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(ROOT / "requirements.txt", destino / "requirements.txt")
    return destino


def build(saida: Path = ROOT) -> None:
    """Gera o CoxinhadeFrango.exe em ``saida`` (padrão: a pasta do projeto)."""
    work = HERE / "build"
    pacote = preparar_pacote(work / "pacote")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", "--console", "--noconfirm", "--clean",
        "--name", "CoxinhadeFrango",
        "--icon", str(ICON),
        "--add-data", f"{pacote}{os.pathsep}pacote",
        "--distpath", str(saida),
        "--workpath", str(work),
        "--specpath", str(work),
        str(HERE / "launcher.py"),
    ]
    subprocess.run(cmd, check=True)
    shutil.rmtree(work, ignore_errors=True)
    print(f"\n✅ Pronto: {saida / 'CoxinhadeFrango.exe'}")


if __name__ == "__main__":
    make_icon()
    # Opcional: pasta de saída (ex.: quando o .exe da pasta do projeto está aberto e travado).
    build(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT)
