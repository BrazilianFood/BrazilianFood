"""Operações com pastas do computador servidor.

* :func:`mostrar_na_pasta` — abre o gerenciador de arquivos com o arquivo selecionado;
* :func:`listar_pastas` / :func:`raizes` — alimentam o seletor de pasta da interface web
  (funciona também pelo celular, pois quem lista é o servidor);
* :func:`criar_pasta` — cria uma subpasta a partir do seletor;
* :func:`dialogo_nativo` — abre a janela "Selecionar pasta" do próprio sistema operacional
  (só faz sentido quando o navegador está no mesmo computador do servidor).

Nenhuma função monta comandos de shell: os programas externos recebem listas de argumentos.
"""

from __future__ import annotations

import os
import platform
import string
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


class PastaError(Exception):
    """Erro amigável (em português) ao lidar com pastas."""


def mostrar_na_pasta(path: Path) -> None:
    """Abre o gerenciador de arquivos do sistema com ``path`` selecionado.

    Raises:
        PastaError: se o caminho não existe ou o gerenciador não pôde ser aberto.
    """
    path = Path(path)
    if not path.exists():
        raise PastaError("O arquivo não existe mais no disco.")
    path = path.resolve()
    system = platform.system()
    cmd: list[str] | str
    if system == "Windows":
        # O Explorer só entende /select,"C:\caminho com espaços" — se a lista de argumentos for
        # convertida pelo Python, vira "/select,C:\caminho com espaços" (tudo entre aspas) e o
        # Explorer desiste e abre "Documentos". Por isso a linha é montada aqui; caminhos do
        # Windows não podem conter aspas, então não há como injetar nada.
        cmd = f'explorer /select,"{path}"' if path.is_file() else f'explorer "{path}"'
    elif system == "Darwin":
        cmd = ["open", "-R", str(path)] if path.is_file() else ["open", str(path)]
    else:
        cmd = ["xdg-open", str(path.parent if path.is_file() else path)]
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
    except OSError as exc:
        raise PastaError(f"Não foi possível abrir a pasta: {exc}") from exc


#: Pastas que nunca valem a busca de um vídeo movido (enormes e sem vídeos do usuário).
_PULAR_NA_BUSCA = {"appdata", "node_modules", ".git", ".venv", "venv", "__pycache__", "$recycle.bin",
                   "windows", "program files", "program files (x86)", "programdata"}


def localizar_arquivo(original: Path, raizes_busca: list[Path], video_id: str | None = None,
                      limite_segundos: float = 4.0) -> Path | None:
    """Procura um arquivo baixado que foi movido ou renomeado depois do download.

    Percorre ``raizes_busca`` em ordem (primeiro as pastas de destino, depois as pastas acima
    delas) atrás de um arquivo com o mesmo nome, ou com o mesmo ``[id do vídeo]`` e a mesma
    extensão. A busca tem tempo máximo para nunca travar o servidor.

    Returns:
        O novo caminho, ou ``None`` se não encontrou dentro do tempo.
    """
    nome = original.name
    marca = f"[{video_id}]" if video_id else None
    sufixo = original.suffix.lower()
    fim = time.monotonic() + limite_segundos
    vistas: set[str] = set()
    for raiz in raizes_busca:
        if not raiz.is_dir():
            continue
        for pasta, subpastas, arquivos in os.walk(raiz):
            if time.monotonic() > fim:
                return None
            chave = os.path.normcase(pasta)
            if chave in vistas:
                subpastas[:] = []
                continue
            vistas.add(chave)
            subpastas[:] = [d for d in subpastas if d.lower() not in _PULAR_NA_BUSCA and not d.startswith((".", "$"))]
            for arquivo in arquivos:
                if arquivo == nome or (marca and marca in arquivo and arquivo.lower().endswith(sufixo)
                                       and not arquivo.endswith(".part")):
                    return Path(pasta) / arquivo
    return None


def pasta_existente_mais_proxima(path: Path) -> Path | None:
    """A pasta mais funda de ``path`` que ainda existe (para abrir quando o arquivo sumiu)."""
    for pasta in Path(path).parents:
        if pasta.is_dir():
            return pasta
    return None


def raizes(extras: list[Path] | None = None) -> list[dict[str, str]]:
    """Atalhos para o seletor: unidades (Windows) ou ``/``, pasta pessoal, Downloads, Vídeos."""
    itens: list[dict[str, str]] = []
    vistos: set[str] = set()

    def add(nome: str, caminho: Path) -> None:
        chave = str(caminho).lower()
        if chave not in vistos and caminho.is_dir():
            vistos.add(chave)
            itens.append({"nome": nome, "caminho": str(caminho)})

    for extra in extras or []:
        add(f"Atual: {extra.name or extra}", extra)
    home = Path.home()
    add("Pasta pessoal", home)
    for nome in ("Downloads", "Videos", "Vídeos", "Movies", "Desktop", "Área de Trabalho"):
        add(nome, home / nome)
    if os.name == "nt":
        for letra in string.ascii_uppercase:
            drive = Path(f"{letra}:\\")
            try:
                if drive.exists():
                    add(f"Unidade {letra}:", drive)
            except OSError:
                continue
    else:
        add("/ (raiz)", Path("/"))
        for mnt in (Path("/mnt"), Path("/media"), Path("/Volumes")):
            add(str(mnt), mnt)
    return itens


def listar_pastas(caminho: str | None, padrao: Path) -> dict[str, Any]:
    """Lista as subpastas de ``caminho`` (ou de ``padrao`` se vazio/inexistente).

    Pastas ocultas e de sistema (começando com ``.`` ou ``$``) são omitidas.

    Returns:
        ``{"caminho", "pai", "pastas": [{"nome", "caminho"}], "gravavel"}``.

    Raises:
        PastaError: sem permissão de leitura.
    """
    alvo = Path(caminho).expanduser() if caminho else padrao
    if not alvo.is_dir():
        alvo = alvo.parent if alvo.parent.is_dir() else Path.home()
    alvo = alvo.resolve()
    try:
        entradas = sorted(
            (e for e in os.scandir(alvo) if not e.name.startswith((".", "$"))),
            key=lambda e: e.name.lower(),
        )
        pastas = []
        for e in entradas:
            try:
                if e.is_dir():
                    pastas.append({"nome": e.name, "caminho": str(Path(e.path))})
            except OSError:
                continue
    except PermissionError as exc:
        raise PastaError(f"Sem permissão para ler {alvo}.") from exc
    except OSError as exc:
        raise PastaError(f"Não foi possível ler {alvo}: {exc}") from exc
    pai = alvo.parent if alvo.parent != alvo else None
    return {
        "caminho": str(alvo),
        "pai": str(pai) if pai else None,
        "pastas": pastas,
        "gravavel": os.access(alvo, os.W_OK),
    }


_NOME_INVALIDO = set('<>:"/\\|?*')


def criar_pasta(pai: str, nome: str) -> str:
    """Cria a subpasta ``nome`` dentro de ``pai`` e devolve o caminho completo.

    Raises:
        PastaError: nome inválido, pasta já existente ou sem permissão.
    """
    nome = (nome or "").strip()
    if not nome or nome in (".", "..") or any(c in _NOME_INVALIDO or ord(c) < 32 for c in nome):
        raise PastaError('Nome de pasta inválido (não use < > : " / \\ | ? *).')
    destino = Path(pai) / nome
    if destino.exists():
        raise PastaError("Já existe uma pasta com esse nome.")
    try:
        destino.mkdir(parents=False)
    except OSError as exc:
        raise PastaError(f"Não foi possível criar a pasta: {exc}") from exc
    return str(destino)


_SCRIPT_DIALOGO = """
import sys, tkinter
from tkinter import filedialog
root = tkinter.Tk()
root.withdraw()
root.attributes('-topmost', True)
root.update()
escolhida = filedialog.askdirectory(initialdir=sys.argv[1], title='Coxinha de Frango - escolha a pasta de destino', mustexist=False, parent=root)
root.destroy()
sys.stdout.write(escolhida or '')
"""


#: Janela "Selecionar pasta" do Windows (Windows Forms) quando o Python não tem tkinter — é o caso
#: do Python portátil instalado pelo CoxinhadeFrango.exe. Script fixo: o caminho inicial chega pela
#: variável de ambiente COXINHA_PASTA_INICIAL, nunca interpolado no comando.
_SCRIPT_DIALOGO_WINDOWS = (
    "[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
    "Add-Type -AssemblyName System.Windows.Forms; "
    "$d = New-Object System.Windows.Forms.FolderBrowserDialog; "
    "$d.Description = 'Coxinha de Frango - escolha a pasta de destino'; "
    "$d.ShowNewFolderButton = $true; "
    "if (Test-Path -LiteralPath $env:COXINHA_PASTA_INICIAL) { $d.SelectedPath = $env:COXINHA_PASTA_INICIAL }; "
    "$f = New-Object System.Windows.Forms.Form -Property @{TopMost = $true}; "
    "if ($d.ShowDialog($f) -eq [System.Windows.Forms.DialogResult]::OK) { [Console]::Out.Write($d.SelectedPath) }"
)


def tkinter_disponivel() -> bool:
    """Verdadeiro se este Python tem o tkinter (o Python portátil do Windows não tem)."""
    import importlib.util

    return importlib.util.find_spec("tkinter") is not None

def dialogo_nativo(inicial: Path, timeout: float = 600.0) -> str | None:
    """Abre a janela nativa "Selecionar pasta" (tkinter) num processo separado.

    Roda em subprocesso porque o Tk precisa da thread principal de um processo e o
    servidor é assíncrono. O caminho inicial vai como argumento, nunca interpolado em código.

    Returns:
        O caminho escolhido, ou ``None`` se o usuário cancelar.

    Raises:
        PastaError: tkinter indisponível ou a janela não pôde ser aberta.
    """
    if os.name == "nt" and not tkinter_disponivel():
        cmd = ["powershell", "-NoProfile", "-NonInteractive", "-STA", "-Command", _SCRIPT_DIALOGO_WINDOWS]
    else:
        cmd = [sys.executable, "-c", _SCRIPT_DIALOGO, str(inicial)]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "COXINHA_PASTA_INICIAL": str(inicial)},
        )
    except subprocess.TimeoutExpired as exc:
        raise PastaError("A janela de seleção ficou aberta tempo demais.") from exc
    except OSError as exc:
        raise PastaError(f"Não foi possível abrir a janela de seleção: {exc}") from exc
    if result.returncode != 0:
        raise PastaError("A janela de seleção do sistema não está disponível; use o navegador de pastas.")
    escolhida = result.stdout.strip()
    return str(Path(escolhida)) if escolhida else None
