"""Inicializador da Coxinha de Frango (vira o CoxinhadeFrango.exe).

Funciona de dois jeitos, decididos pelo lugar onde o .exe está:

**Instalação portátil** (o .exe baixado do GitHub, em qualquer pasta, em qualquer Windows 10/11):
na primeira vez instala tudo sozinho em ``%LOCALAPPDATA%\\CoxinhaDeFrango`` — o código da
Coxinha (que vem dentro do .exe), um Python portátil, as dependências e o ffmpeg — conferindo o
SHA-256 de cada download. Cria atalhos no Menu Iniciar e na Área de Trabalho. Das outras vezes,
abre em segundos. Os vídeos vão para ``Vídeos\\Coxinha de Frango``. Não precisa de administrador.

**Pasta do projeto** (o .exe ao lado da pasta ``app``, para quem desenvolve): cria o ``.venv``
com o Python instalado no computador (só na 1ª vez) e sobe o servidor dali.

Nos dois casos: se a Coxinha já estiver rodando, só abre o navegador; se a que está rodando for
de outra versão, troca pela atual. Fechar a janela desliga a Coxinha. Só usa a biblioteca padrão.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import webbrowser
import zipfile
from pathlib import Path

APP_NAME = "Coxinha de Frango"

# ---------------------------------------------------------------- downloads da instalação portátil
# Versões fixas, conferidas pelo SHA-256: um arquivo diferente do esperado é recusado.

PYTHON_URL = "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip"
PYTHON_SHA256 = "009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b"
PIP_URL = ("https://files.pythonhosted.org/packages/81/58/267b69da183283de67d6f1567dca30b7725f556a5a96451a096e426097e4/"
           "pip-26.3.1-py3-none-any.whl")
PIP_SHA256 = "5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb"
FFMPEG_URL = "https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip"
FFMPEG_SHA256 = "b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd"


def pasta_do_exe() -> Path:
    """Pasta onde está o .exe (ou a pasta do projeto, rodando como script)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def pasta_instalacao() -> Path:
    """Onde a instalação portátil fica: ``%LOCALAPPDATA%\\CoxinhaDeFrango``."""
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
    return Path(base) / "CoxinhaDeFrango"


def modo_portatil() -> bool:
    """Verdadeiro para o .exe fora da pasta do projeto (sem ``app`` ao lado)."""
    return getattr(sys, "frozen", False) and not (pasta_do_exe() / "app" / "__main__.py").exists()


PORTATIL = modo_portatil()
ROOT = pasta_instalacao() if PORTATIL else pasta_do_exe()
VENV_PY = (ROOT / "python" / "python.exe") if PORTATIL else (
    ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))


def set_title(text: str) -> None:
    """Muda o título da janela do console (Windows)."""
    if os.name == "nt":
        try:
            import ctypes

            ctypes.windll.kernel32.SetConsoleTitleW(text)
        except Exception:  # noqa: BLE001
            pass


def say(msg: str = "") -> None:
    print(msg, flush=True)


def fail(msg: str) -> None:
    """Mostra o erro e espera o usuário ler antes de fechar a janela."""
    say()
    say(f"❌ {msg}")
    say()
    try:
        input("Pressione Enter para fechar…")
    except EOFError:
        pass
    sys.exit(1)


def read_env() -> dict[str, str]:
    """Lê COXINHA_HOST/PORT do ambiente ou do arquivo .env."""
    values: dict[str, str] = {}
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                values[key.strip()] = value.strip().strip('"').strip("'")
    for key in ("COXINHA_HOST", "COXINHA_PORT"):
        if os.environ.get(key):
            values[key] = os.environ[key]
    return values


def app_url() -> str:
    env = read_env()
    port = env.get("COXINHA_PORT") or "8000"
    host = env.get("COXINHA_HOST") or "127.0.0.1"
    if host in ("0.0.0.0", "::", "127.0.0.1"):
        host = "localhost"
    return f"http://{host}:{port}"


def coxinha_status(url: str) -> str:
    """``"coxinha"`` se a Coxinha responde, ``"outro"`` se a porta é de outro programa, ``"livre"``."""
    try:
        with urllib.request.urlopen(f"{url}/api/auth", timeout=2) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return "coxinha" if "required" in data else "outro"
    except urllib.error.HTTPError:
        return "outro"
    except (OSError, ValueError):
        return "livre"


def versao_em(pasta_app: Path) -> str | None:
    """Versão da Coxinha numa pasta ``app`` (lida de ``app/__init__.py``)."""
    try:
        texto = (pasta_app / "__init__.py").read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r'__version__\s*=\s*["\']([^"\']+)', texto)
    return m.group(1) if m else None


def pacote_embutido() -> Path | None:
    """Pasta com o código da Coxinha que vem dentro do .exe (só no .exe da instalação portátil)."""
    base = getattr(sys, "_MEIPASS", None)
    pacote = Path(base) / "pacote" if base else None
    return pacote if pacote and (pacote / "app" / "__main__.py").exists() else None


def versao_no_disco() -> str | None:
    """Versão que deveria estar rodando: a que vem no .exe (portátil) ou a da pasta do projeto."""
    pacote = pacote_embutido() if PORTATIL else None
    return versao_em((pacote or ROOT) / "app")


def motivo_desatualizada(url: str) -> str | None:
    """Diz por que a Coxinha em execução está desatualizada (ou ``None`` se está em dia).

    Uma instância antiga esquecida aberta serve o HTML/JS novos (lidos do disco) com o Python
    velho: a página abre, mas a Home e o Dicionário ficam vazios e vários botões falham.
    """
    try:
        with urllib.request.urlopen(f"{url}/api/versao", timeout=3) as resp:
            info = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return "é de uma versão antiga" if exc.code == 404 else None
    except (OSError, ValueError):
        return None
    if info.get("desatualizado"):
        return "foi iniciada antes da última atualização do código"
    disco = versao_no_disco()
    if disco and info.get("versao") != disco:
        return f"é a versão {info.get('versao')}, e esta é a {disco}"
    return None


def pid_na_porta(port: int) -> int | None:
    """PID do processo escutando em ``port`` (Windows: ``netstat -ano``)."""
    try:
        out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True,
                             timeout=15, check=False).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    for linha in out.splitlines():
        partes = linha.split()
        if len(partes) >= 5 and partes[3].upper() in ("LISTENING", "ESCUTANDO") and partes[1].endswith(f":{port}"):
            return int(partes[4]) if partes[4].isdigit() else None
    return None


def desligar_antiga(url: str) -> bool:
    """Desliga a instância em execução: pede com educação (``/api/desligar``) e, se for velha demais
    para entender o pedido, encerra o processo que ocupa a porta (já confirmado que é a Coxinha)."""
    try:
        req = urllib.request.Request(f"{url}/api/desligar", method="POST", data=b"")
        urllib.request.urlopen(req, timeout=5).close()
    except (OSError, ValueError):
        pid = pid_na_porta(int(url.rsplit(":", 1)[1]))
        if pid and os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)
        elif pid:
            os.kill(pid, 15)
    return wait_until(url, up=False, timeout=20)


# ---------------------------------------------------------------- instalação portátil


def baixar(url: str, destino: Path, sha256: str, rotulo: str) -> Path:
    """Baixa ``url`` para ``destino`` mostrando o progresso e confere o SHA-256.

    Raises:
        RuntimeError: download falhou ou o arquivo não é o esperado (nesse caso é apagado).
    """
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".baixando")
    h = hashlib.sha256()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CoxinhaDeFrango-instalador"})
        with urllib.request.urlopen(req, timeout=60) as resp, open(parcial, "wb") as f:
            total = int(resp.headers.get("Content-Length") or 0)
            feito, ultimo = 0, 0.0
            while bloco := resp.read(1024 * 256):
                f.write(bloco)
                h.update(bloco)
                feito += len(bloco)
                if time.monotonic() - ultimo > 0.5:
                    ultimo = time.monotonic()
                    pct = f"{feito * 100 // total:3d}%" if total else ""
                    print(f"\r   {rotulo}: {feito / 1e6:6.1f} MB {pct}   ", end="", flush=True)
        print(f"\r   {rotulo}: {feito / 1e6:6.1f} MB pronto.        ", flush=True)
    except (OSError, urllib.error.URLError) as exc:
        parcial.unlink(missing_ok=True)
        raise RuntimeError(f"Não consegui baixar {rotulo} ({exc}). Verifique a internet.") from exc
    if h.hexdigest() != sha256:
        parcial.unlink(missing_ok=True)
        raise RuntimeError(f"O arquivo de {rotulo} veio diferente do esperado (SHA-256 não confere). Nada foi instalado.")
    parcial.replace(destino)
    return destino


def ajustar_pth(pasta_python: Path) -> None:
    """Configura o Python portátil: liga o ``site`` (pip, pacotes) e enxerga a pasta da Coxinha (``..``)."""
    for pth in pasta_python.glob("python*._pth"):
        linhas = [l for l in pth.read_text(encoding="utf-8").splitlines() if l.strip() and not l.lstrip().startswith("#")]
        linhas = [l for l in linhas if l.strip() not in ("import site", "..")]
        pth.write_text("\n".join([*linhas, "..", "import site"]) + "\n", encoding="utf-8")


def deps_ok() -> bool:
    """Verifica se o Python da Coxinha tem as dependências principais."""
    try:
        out = subprocess.run(
            [str(VENV_PY), "-c", "import fastapi, uvicorn, yt_dlp, sqlmodel, pydantic_settings"],
            capture_output=True, timeout=60, check=False, cwd=ROOT,
        )
        return out.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def instalar_requisitos() -> None:
    """Instala/atualiza as dependências de ``requirements.txt`` no Python da Coxinha."""
    requisitos = ROOT / "requirements.txt"
    marca = VENV_PY.parent / ".requisitos"
    assinatura = hashlib.sha256(requisitos.read_bytes()).hexdigest()
    if deps_ok() and marca.exists() and marca.read_text(encoding="utf-8").strip() == assinatura:
        return
    say("   Instalando as peças da Coxinha (FastAPI, yt-dlp, …) — pode levar alguns minutos…")
    r = subprocess.run([str(VENV_PY), "-m", "pip", "install", "--disable-pip-version-check", "--no-warn-script-location",
                        "-q", "-r", str(requisitos)], cwd=ROOT, check=False)
    if r.returncode != 0 or not deps_ok():
        fail("Falha ao instalar as dependências. Verifique a internet e abra a Coxinha de novo.")
    marca.write_text(assinatura, encoding="utf-8")


def instalar_python() -> None:
    """Python 3.11 portátil (python.org) + pip, só na primeira vez."""
    pasta = VENV_PY.parent
    if VENV_PY.exists() and (pasta / "Lib" / "site-packages" / "pip").exists():
        return
    with tempfile.TemporaryDirectory(prefix="coxinha-") as tmp:
        zipado = baixar(PYTHON_URL, Path(tmp) / "python.zip", PYTHON_SHA256, "Python 3.11")
        shutil.rmtree(pasta, ignore_errors=True)
        with zipfile.ZipFile(zipado) as z:
            z.extractall(pasta)
        ajustar_pth(pasta)
        roda = baixar(PIP_URL, Path(tmp) / "pip-26.3.1-py3-none-any.whl", PIP_SHA256, "pip")
        # Uma "wheel" é um zip pronto para o site-packages; o pip recusa instalar a si mesmo a partir dela.
        with zipfile.ZipFile(roda) as z:
            z.extractall(pasta / "Lib" / "site-packages")
    r = subprocess.run([str(VENV_PY), "-m", "pip", "--version"], capture_output=True, cwd=ROOT, check=False)
    if r.returncode != 0:
        fail("Não consegui instalar o pip no Python portátil.")


def ffmpeg_do_sistema() -> str | None:
    """Pasta do ffmpeg já instalado no computador (com ffprobe junto), se houver."""
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg and (shutil.which("ffprobe") or Path(ffmpeg).with_name("ffprobe.exe").exists()):
        return str(Path(ffmpeg).parent)
    return None


def instalar_ffmpeg() -> str:
    """Garante o ffmpeg/ffprobe: usa o do sistema ou baixa o build oficial (gyan.dev) só na 1ª vez."""
    pasta = ROOT / "ffmpeg"
    if (pasta / "ffmpeg.exe").exists() and (pasta / "ffprobe.exe").exists():
        return str(pasta)
    sistema = ffmpeg_do_sistema()
    if sistema:
        return sistema
    with tempfile.TemporaryDirectory(prefix="coxinha-") as tmp:
        zipado = baixar(FFMPEG_URL, Path(tmp) / "ffmpeg.zip", FFMPEG_SHA256, "ffmpeg (~120 MB)")
        pasta.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zipado) as z:
            for info in z.infolist():
                nome = Path(info.filename).name
                if nome in ("ffmpeg.exe", "ffprobe.exe") and "/bin/" in info.filename:
                    with z.open(info) as origem, open(pasta / nome, "wb") as destino:
                        shutil.copyfileobj(origem, destino)
    return str(pasta)


def atualizar_codigo() -> None:
    """Copia o código que vem no .exe para a instalação, se for outra versão (dados nunca são tocados)."""
    pacote = pacote_embutido()
    if pacote is None:
        fail("Este executável não traz o código da Coxinha. Baixe o CoxinhadeFrango.exe de novo.")
    if versao_em(ROOT / "app") == versao_em(pacote / "app"):
        return
    say(f"   Instalando a Coxinha {versao_em(pacote / 'app')}…")
    shutil.rmtree(ROOT / "app", ignore_errors=True)
    shutil.copytree(pacote / "app", ROOT / "app", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(pacote / "requirements.txt", ROOT / "requirements.txt")


def criar_atalhos() -> None:
    """Copia o .exe para a instalação e cria atalhos no Menu Iniciar e na Área de Trabalho (uma vez)."""
    exe_instalado = ROOT / "CoxinhadeFrango.exe"
    try:
        if Path(sys.executable).resolve() != exe_instalado.resolve():
            shutil.copy2(sys.executable, exe_instalado)
    except OSError:
        return
    marca = ROOT / ".atalhos"
    if marca.exists():
        return
    # Script fixo; os caminhos chegam por variáveis de ambiente, nunca interpolados no comando.
    script = (
        "$s = New-Object -ComObject WScript.Shell; "
        "foreach ($p in @($env:COXINHA_ATALHO_MENU, $env:COXINHA_ATALHO_AREA)) { "
        "$l = $s.CreateShortcut($p); $l.TargetPath = $env:COXINHA_EXE; "
        "$l.WorkingDirectory = $env:COXINHA_DIR; $l.Description = 'Coxinha de Frango'; $l.Save() }"
    )
    menu = Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Coxinha de Frango.lnk"
    area = Path.home() / "Desktop" / "Coxinha de Frango.lnk"
    env = {**os.environ, "COXINHA_ATALHO_MENU": str(menu), "COXINHA_ATALHO_AREA": str(area),
           "COXINHA_EXE": str(exe_instalado), "COXINHA_DIR": str(ROOT)}
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                       capture_output=True, env=env, check=False, timeout=60)
    if r.returncode == 0:
        marca.write_text("ok", encoding="utf-8")
        say("   Atalhos criados no Menu Iniciar e na Área de Trabalho.")


def preparar_portatil() -> dict[str, str]:
    """Instala/atualiza a Coxinha portátil e devolve as variáveis de ambiente do servidor."""
    primeira = not VENV_PY.exists()
    if primeira:
        say("Primeira execução: instalando a Coxinha (só desta vez; precisa de internet).")
        say(f"   Pasta: {ROOT}")
    ROOT.mkdir(parents=True, exist_ok=True)
    try:
        atualizar_codigo()
        instalar_python()
        instalar_requisitos()
        ffmpeg = instalar_ffmpeg()
    except RuntimeError as exc:
        fail(str(exc))
    if os.name == "nt":
        criar_atalhos()
    if primeira:
        say("   Pronto!\n")
    videos = Path.home() / "Videos" / APP_NAME
    return {"COXINHA_FFMPEG_LOCATION": ffmpeg, "COXINHA_DOWNLOAD_DIR": str(videos)}


# ---------------------------------------------------------------- pasta do projeto (.venv)


def find_python() -> list[str] | None:
    """Encontra um Python 3.11+ para criar o .venv."""
    candidates: list[list[str]] = []
    if shutil.which("py"):
        candidates += [["py", "-3.13"], ["py", "-3.12"], ["py", "-3.11"], ["py", "-3"]]
    for name in ("python3", "python"):
        if shutil.which(name):
            candidates.append([name])
    for cmd in candidates:
        try:
            out = subprocess.run(
                [*cmd, "-c", "import sys; print(sys.version_info >= (3, 11))"],
                capture_output=True, text=True, timeout=30, check=False,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if out.returncode == 0 and out.stdout.strip() == "True":
            return cmd
    return None


def ensure_venv() -> None:
    """Cria o .venv e instala requirements.txt quando necessário (primeira execução)."""
    if not (ROOT / "app" / "__main__.py").exists():
        fail(f"Não encontrei a pasta 'app' ao lado do executável:\n{ROOT}")
    if VENV_PY.exists() and deps_ok():
        return
    if not VENV_PY.exists():
        python = find_python()
        if python is None:
            fail(
                "Python 3.11 ou mais novo não encontrado.\n"
                "Instale com:  winget install Python.Python.3.12\n"
                "(ou em https://www.python.org/downloads/ marcando 'Add python.exe to PATH') e abra a Coxinha de novo."
            )
        say("Primeira execução: preparando o ambiente (só desta vez, leva alguns minutos)…")
        say(f"   Criando .venv com {' '.join(python)}")
        if subprocess.run([*python, "-m", "venv", str(ROOT / ".venv")], cwd=ROOT, check=False).returncode != 0:
            fail("Não foi possível criar o ambiente virtual (.venv).")
    say("   Instalando dependências (FastAPI, yt-dlp, …)")
    subprocess.run([str(VENV_PY), "-m", "pip", "install", "--upgrade", "pip", "-q"], cwd=ROOT, check=False)
    result = subprocess.run(
        [str(VENV_PY), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], cwd=ROOT, check=False
    )
    if result.returncode != 0 or not deps_ok():
        fail("Falha ao instalar as dependências. Verifique a internet e tente de novo.")
    say("   Pronto!\n")


# ---------------------------------------------------------------- execução


def wait_until(url: str, up: bool, timeout: float) -> bool:
    """Espera a Coxinha subir (``up=True``) ou cair (``up=False``)."""
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if (coxinha_status(url) == "coxinha") == up:
            return True
        time.sleep(0.5)
    return False


def main() -> None:
    if os.name == "nt":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        except Exception:  # noqa: BLE001
            pass
    set_title(APP_NAME)
    url = app_url()

    status = coxinha_status(url)
    if status == "coxinha":
        motivo = motivo_desatualizada(url)
        if motivo:
            say(f"Encontrei uma Coxinha já aberta que {motivo}.")
            say("   Trocando pela versão atual (downloads em andamento continuam de onde pararam)…")
            if desligar_antiga(url):
                status = "livre"
            else:
                fail("Não consegui fechar a Coxinha antiga. Feche a janela dela (ou reinicie o computador) e tente de novo.")
    if status == "coxinha":
        say(f"A Coxinha já está rodando. Abrindo {url}")
        webbrowser.open(url)
        time.sleep(1.5)
        return
    if status == "outro":
        fail(
            f"A porta de {url} já está sendo usada por outro programa.\n"
            f"Crie um arquivo .env em {ROOT} com, por exemplo:  COXINHA_PORT=8010"
        )

    extra = preparar_portatil() if PORTATIL else {}
    if not PORTATIL:
        ensure_venv()

    say(APP_NAME)
    say(f"   Endereço: {url}")
    if PORTATIL:
        say(f"   Vídeos: {extra['COXINHA_DOWNLOAD_DIR']} (dá para trocar em Configurações)")
    say("   Para desligar, feche esta janela (ou Ctrl+C).")
    say()
    # As variáveis da instalação portátil são só padrões: as Configurações da Coxinha valem mais.
    env = {**extra, **os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    child = subprocess.Popen([str(VENV_PY), "-m", "app"], cwd=ROOT, env=env)
    try:
        if wait_until(url, up=True, timeout=90):
            webbrowser.open(url)
        elif child.poll() is not None:
            fail(f"A Coxinha não conseguiu iniciar. Veja as mensagens acima e o arquivo {ROOT / 'data' / 'logs' / 'coxinha.log'}.")
        while True:
            code = child.wait()
            # "Reiniciar a Coxinha" (após atualizar o yt-dlp) encerra o processo e sobe outro:
            # continua com a janela aberta enquanto a nova instância estiver no ar.
            if code == 0 and wait_until(url, up=True, timeout=15):
                say("Coxinha reiniciada.")
                while coxinha_status(url) == "coxinha":
                    time.sleep(2)
            if code not in (0, None) and coxinha_status(url) != "coxinha":
                fail(f"A Coxinha parou com erro (código {code}). Veja {ROOT / 'data' / 'logs' / 'coxinha.log'}.")
            break
    except KeyboardInterrupt:
        say("\nDesligando…")
        try:
            child.wait(timeout=15)
        except subprocess.TimeoutExpired:
            child.kill()


if __name__ == "__main__":
    main()
