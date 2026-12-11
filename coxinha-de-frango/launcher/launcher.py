"""Inicializador da Coxinha de Frango 🍗 (vira o CoxinhadeFrango.exe).

Fica na raiz do projeto e, com um duplo clique:

1. se a Coxinha já estiver rodando, apenas abre o navegador;
2. se não existir o ambiente ``.venv``, cria e instala as dependências (só na 1ª vez);
3. sobe o servidor (``.venv\\Scripts\\python -m app``) nesta janela e abre o navegador.

Fechar a janela desliga a Coxinha. Usa apenas a biblioteca padrão do Python.
"""

from __future__ import annotations

import json
import re
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

APP_NAME = "Coxinha de Frango"


def project_root() -> Path:
    """Pasta do projeto: onde está o .exe (ou a pasta acima deste script)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


ROOT = project_root()
VENV_PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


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


def versao_no_disco() -> str | None:
    """Versão da Coxinha que está na pasta (``app/__init__.py``)."""
    try:
        texto = (ROOT / "app" / "__init__.py").read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r'__version__\s*=\s*["\']([^"\']+)', texto)
    return m.group(1) if m else None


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
        return f"é a versão {info.get('versao')}, mas a pasta tem a {disco}"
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


# ---------------------------------------------------------------- ambiente Python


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


def deps_ok() -> bool:
    """Verifica se o .venv tem as dependências principais."""
    try:
        out = subprocess.run(
            [str(VENV_PY), "-c", "import fastapi, uvicorn, yt_dlp, sqlmodel, pydantic_settings"],
            capture_output=True, timeout=60, check=False, cwd=ROOT,
        )
        return out.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def ensure_venv() -> None:
    """Cria o .venv e instala requirements.txt quando necessário (primeira execução)."""
    if not (ROOT / "app" / "__main__.py").exists():
        fail(f"Não encontrei a pasta 'app' ao lado do executável.\nO CoxinhadeFrango.exe precisa ficar na pasta do projeto:\n{ROOT}")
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
        say("🍗 Primeira execução: preparando o ambiente (só desta vez, leva alguns minutos)…")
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
    set_title(f"🍗 {APP_NAME}")
    url = app_url()

    status = coxinha_status(url)
    if status == "coxinha":
        motivo = motivo_desatualizada(url)
        if motivo:
            say(f"🍗 Encontrei uma Coxinha já aberta que {motivo}.")
            say("   Trocando pela versão atual (downloads em andamento continuam de onde pararam)…")
            if desligar_antiga(url):
                status = "livre"
            else:
                fail("Não consegui fechar a Coxinha antiga. Feche a janela dela (ou reinicie o computador) e tente de novo.")
    if status == "coxinha":
        say(f"🍗 A Coxinha já está rodando. Abrindo {url}")
        webbrowser.open(url)
        time.sleep(1.5)
        return
    if status == "outro":
        fail(
            f"A porta de {url} já está sendo usada por outro programa.\n"
            "Crie um arquivo .env na pasta da Coxinha com, por exemplo:  COXINHA_PORT=8010"
        )

    ensure_venv()

    say(f"🍗 {APP_NAME}")
    say(f"   Endereço: {url}")
    say("   Para desligar, feche esta janela (ou Ctrl+C).")
    say()
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    child = subprocess.Popen([str(VENV_PY), "-m", "app"], cwd=ROOT, env=env)
    try:
        if wait_until(url, up=True, timeout=60):
            webbrowser.open(url)
        elif child.poll() is not None:
            fail("A Coxinha não conseguiu iniciar. Veja as mensagens acima e o arquivo data\\logs\\coxinha.log.")
        while True:
            code = child.wait()
            # "Reiniciar a Coxinha" (após atualizar o yt-dlp) encerra o processo e sobe outro:
            # continua com a janela aberta enquanto a nova instância estiver no ar.
            if code == 0 and wait_until(url, up=True, timeout=15):
                say("🍗 Coxinha reiniciada.")
                while coxinha_status(url) == "coxinha":
                    time.sleep(2)
            if code not in (0, None) and coxinha_status(url) != "coxinha":
                fail(f"A Coxinha parou com erro (código {code}). Veja data\\logs\\coxinha.log.")
            break
    except KeyboardInterrupt:
        say("\nDesligando…")
        try:
            child.wait(timeout=15)
        except subprocess.TimeoutExpired:
            child.kill()


if __name__ == "__main__":
    main()
