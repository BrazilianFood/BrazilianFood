"""Autocorreção: quando o YouTube/yt-dlp falha, a Coxinha tenta resolver sozinha.

Ordem das tentativas (a que funcionar é lembrada e passa a ser usada por padrão):

1. a estratégia que funcionou da última vez (ou a padrão);
2. clientes alternativos do YouTube (``player_client``: tv, web_safari, mweb, android_vr…);
3. cookies: o ``cookies.txt`` salvo e — **só com autorização do usuário** — os cookies do
   YouTube lidos direto do navegador (Firefox, Edge, Chrome, Brave, Opera, Vivaldi);
4. atualizar o yt-dlp (estável e, se preciso, *nightly*) e recarregá-lo **sem reiniciar**;
5. se nada funcionar e o problema for temporário (bloqueio anti-robô, rede), os downloads
   ficam aguardando e tentam de novo sozinhos com espera crescente
   (:class:`AguardandoCorrecao`).

Cada passo vira uma **notificação** (painel de notificações da Home), enviada em tempo real.
"""

from __future__ import annotations

import importlib
import json
import logging
import os
import subprocess
import sys
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, TypeVar

from .config import Settings, get_settings

log = logging.getLogger(__name__)
T = TypeVar("T")

#: Clientes alternativos do YouTube, na ordem em que são tentados.
CLIENTES_ALTERNATIVOS: list[tuple[str, list[str]]] = [
    ("Cliente TV", ["tv", "web_safari"]),
    ("Cliente web móvel", ["mweb"]),
    ("Cliente Android VR", ["android_vr"]),
    ("Cliente web incorporado", ["web_embedded"]),
    ("Cliente iOS", ["ios"]),
]

#: Rotas de rede (endereço de origem do yt-dlp). O bloqueio anti-robô é por endereço IP, e muitas
#: VPNs só cobrem o IPv4: o IPv6 do provedor continua aparecendo para o YouTube mesmo trocando de
#: VPN. Forçar uma das famílias faz o YouTube ver o outro endereço.
ROTAS: list[tuple[str, str, str]] = [
    ("rota:ipv4", "Rota IPv4 (VPN/provedor)", "0.0.0.0"),
    ("rota:ipv6", "Rota IPv6", "::"),
]

#: Navegadores dos quais o yt-dlp sabe ler cookies (ordem: os que costumam funcionar no Windows primeiro).
NAVEGADORES = ["firefox", "edge", "chrome", "brave", "opera", "vivaldi", "chromium", "safari"]

#: Trechos de mensagens que indicam erros que a autocorreção tenta resolver.
ERROS_CORRIGIVEIS = (
    "not a bot", "sign in to confirm", "http error 403", "forbidden", "requested format is not available",
    "failed to extract any player response", "unable to extract", "nsig", "signature", "po token",
    "this video is not available", "http error 429", "precondition", "player response",
)

ESPERA_BLOQUEIO_INICIAL = 10 * 60  # segundos
ESPERA_BLOQUEIO_MAXIMA = 60 * 60
INTERVALO_ATUALIZACAO = 6 * 3600  # não reinstala o yt-dlp mais de uma vez a cada 6 h


class AguardandoCorrecao(Exception):
    """Falha temporária que a Coxinha não conseguiu resolver agora: tentar de novo depois.

    Attributes:
        espera: segundos até a próxima tentativa.
        mensagem: explicação em português.
    """

    def __init__(self, mensagem: str, espera: float) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.espera = espera


@dataclass
class Estrategia:
    """Uma forma de chamar o yt-dlp: opções extras que são somadas às normais."""

    chave: str
    nome: str
    opcoes: dict[str, Any] = field(default_factory=dict)


def agora_iso() -> str:
    """Data/hora atual (UTC) em ISO 8601."""
    return datetime.now(timezone.utc).isoformat()


def navegadores_instalados() -> list[str]:
    """Navegadores com perfil encontrado neste computador (só verifica se as pastas existem)."""
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    roaming = Path(os.environ.get("APPDATA", ""))
    home = Path.home()
    caminhos = {
        "firefox": [roaming / "Mozilla/Firefox/Profiles", home / ".mozilla/firefox",
                    home / "Library/Application Support/Firefox/Profiles", home / "snap/firefox/common/.mozilla/firefox"],
        "edge": [local / "Microsoft/Edge/User Data", home / ".config/microsoft-edge",
                 home / "Library/Application Support/Microsoft Edge"],
        "chrome": [local / "Google/Chrome/User Data", home / ".config/google-chrome",
                   home / "Library/Application Support/Google/Chrome"],
        "brave": [local / "BraveSoftware/Brave-Browser/User Data", home / ".config/BraveSoftware/Brave-Browser"],
        "opera": [roaming / "Opera Software/Opera Stable", home / ".config/opera"],
        "vivaldi": [local / "Vivaldi/User Data", home / ".config/vivaldi"],
        "chromium": [local / "Chromium/User Data", home / ".config/chromium"],
        "safari": [home / "Library/Cookies"],
    }
    return [nav for nav in NAVEGADORES if any(p.is_dir() for p in caminhos[nav])]


def cookies_guardados_path(settings: Settings) -> Path:
    """Cópia dos cookies lidos do navegador (só existe se o usuário autorizou ler o navegador)."""
    return settings.data_dir / "cookies_navegador.txt"


def explicar_falha_cookies(navegador: str, erro: BaseException | str) -> str | None:
    """Explica em português por que não deu para ler os cookies de um navegador (ou ``None``)."""
    texto = str(erro).lower()
    nome = navegador.capitalize()
    if "could not copy" in texto and "cookie database" in texto:
        return (f"o {nome} está aberto e trava o arquivo de cookies — feche o {nome} totalmente (inclusive na "
                f"bandeja do sistema) e clique em “Tentar de novo”; depois disso a Coxinha guarda uma cópia e "
                f"o {nome} pode ficar aberto")
    if "dpapi" in texto or "app-bound" in texto or "app_bound" in texto:
        return (f"o {nome} usa uma criptografia de cookies que o yt-dlp não consegue abrir — use o Firefox "
                f"ou envie um cookies.txt em Configurações")
    return None


def erro_corrigivel(erro: BaseException | str) -> bool:
    """Verdadeiro se o erro é do tipo que a autocorreção sabe tentar resolver."""
    texto = str(erro).lower()
    return any(trecho in texto for trecho in ERROS_CORRIGIVEIS)


def erro_de_bloqueio(erro: BaseException | str) -> bool:
    """Verdadeiro para o bloqueio anti-robô do YouTube (o IP foi marcado)."""
    texto = str(erro).lower()
    return "not a bot" in texto or ("sign in to confirm" in texto and "age" not in texto)


def internet_ok(timeout: float = 6.0) -> bool:
    """Testa se o YouTube responde (sem baixar nada)."""
    import httpx

    try:
        return httpx.get("https://www.youtube.com/generate_204", timeout=timeout).status_code < 500
    except httpx.HTTPError:
        return False


def desfazer_patch_urllib3() -> None:
    """Devolve ao urllib3 a expressão original que o yt-dlp embrulha ao ser importado.

    Sem isso, recarregar o yt-dlp embrulha o embrulho, e toda requisição falha com
    ``'Urllib3PercentREOverride' object has no attribute 'sub'`` (visto no log em 21/11/2026).
    """
    try:
        import urllib3.util.url as url_mod
    except ImportError:
        return
    atual = getattr(url_mod, "_PERCENT_RE", None)
    while atual is not None and type(atual).__name__ == "Urllib3PercentREOverride":
        atual = atual.__dict__.get("re")
    if atual is not None:
        url_mod._PERCENT_RE = atual


def recarregar_ytdlp() -> str:
    """Descarrega o yt-dlp da memória e o importa de novo (usa a versão recém-instalada sem reiniciar)."""
    desfazer_patch_urllib3()
    for nome in [m for m in sys.modules if m == "yt_dlp" or m.startswith(("yt_dlp.", "yt_dlp_ejs"))]:
        del sys.modules[nome]
    importlib.invalidate_caches()
    modulo = importlib.import_module("yt_dlp")
    return str(modulo.version.__version__)


def instalar_ytdlp(nightly: bool) -> tuple[bool, str]:
    """Instala a versão mais nova do yt-dlp (estável ou nightly) com o pip (argumentos fixos)."""
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "--disable-pip-version-check"]
    if nightly:
        cmd.append("--pre")
    cmd.append("yt-dlp[default,deno,curl-cffi]")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)
    return r.returncode == 0, (r.stdout + r.stderr)[-1500:]


class Autocorrecao:
    """Motor de autocorreção (um por processo). Seguro para uso em várias threads."""

    def __init__(self, settings_provider: Callable[[], Settings] = get_settings) -> None:
        self._settings = settings_provider
        self._lock = threading.RLock()
        self._lock_cura = threading.Lock()
        self.notificacoes: deque[dict[str, Any]] = deque(maxlen=120)
        self.emitir: Callable[[dict[str, Any]], None] = lambda msg: None
        self._contador = 0
        self.bloqueado_ate = 0.0
        self.espera_atual = ESPERA_BLOQUEIO_INICIAL
        self._estado: dict[str, Any] | None = None

    # ------------------------------------------------------------------ estado persistido

    @property
    def estado(self) -> dict[str, Any]:
        """Estado persistido (estratégia vencedora, última atualização), lido na 1ª vez que é usado."""
        if self._estado is None:
            self._estado = self._carregar()
        return self._estado

    @property
    def _arquivo(self) -> Path:
        return self._settings().data_dir / "autocorrecao.json"

    def _carregar(self) -> dict[str, Any]:
        try:
            return json.loads(self._arquivo.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    def _salvar(self) -> None:
        try:
            self._arquivo.write_text(json.dumps(self.estado, indent=2, ensure_ascii=False), encoding="utf-8")
        except OSError as exc:
            log.warning("Não foi possível salvar o estado da autocorreção: %s", exc)

    # ------------------------------------------------------------------ notificações

    def notificar(self, titulo: str, mensagem: str, status: str = "info", acao: dict[str, Any] | None = None,
                  id_existente: int | None = None) -> int:
        """Cria (ou atualiza) uma notificação e a envia em tempo real.

        Args:
            status: ``trabalhando`` | ``resolvido`` | ``falhou`` | ``acao`` | ``info``.
            acao: botão opcional ``{"rotulo", "tipo"}`` (ex.: autorizar cookies do navegador).
        """
        with self._lock:
            if id_existente is not None:
                for n in self.notificacoes:
                    if n["id"] == id_existente:
                        n.update(titulo=titulo, mensagem=mensagem, status=status, acao=acao, hora=agora_iso())
                        self.emitir({"type": "notificacao", "notificacao": dict(n)})
                        return id_existente
            self._contador += 1
            n = {"id": self._contador, "hora": agora_iso(), "titulo": titulo, "mensagem": mensagem,
                 "status": status, "acao": acao}
            self.notificacoes.appendleft(n)
        log.info("[autocorreção] %s — %s", titulo, mensagem)
        self.emitir({"type": "notificacao", "notificacao": dict(n)})
        return n["id"]

    def resumo(self) -> dict[str, Any]:
        """Estado para o painel: notificações, estratégia em uso, bloqueio e navegadores."""
        restante = max(0, round(self.bloqueado_ate - time.time()))
        return {
            "notificacoes": list(self.notificacoes),
            "estrategia": self.estado.get("estrategia"),
            "estrategia_nome": self.estado.get("estrategia_nome", "Padrão"),
            "bloqueio_restante": restante,
            "navegadores": navegadores_instalados(),
            "cookies_navegador": self._settings().cookies_navegador,
            "ultima_atualizacao": self.estado.get("ultima_atualizacao"),
        }

    # ------------------------------------------------------------------ estratégias

    def estrategias(self) -> list[Estrategia]:
        """Lista ordenada de estratégias a tentar (a vencedora anterior vem primeiro)."""
        s = self._settings()
        lista = [Estrategia("padrao", "Padrão")]
        lista += [Estrategia(chave, nome, {"source_address": origem}) for chave, nome, origem in ROTAS]
        lista += [Estrategia(f"cliente:{'+'.join(c)}", nome, {"extractor_args": {"youtube": {"player_client": c}}})
                  for nome, c in CLIENTES_ALTERNATIVOS]
        # Clientes alternativos também pela rota IPv4 (a que costuma escapar do bloqueio com VPN).
        lista += [Estrategia(f"rota:ipv4+cliente:{'+'.join(c)}", f"{nome} pela rota IPv4",
                             {"source_address": "0.0.0.0", "extractor_args": {"youtube": {"player_client": c}}})
                  for nome, c in CLIENTES_ALTERNATIVOS[:2]]
        if s.cookies_path.exists():
            lista.append(Estrategia("cookies:arquivo", "cookies.txt salvo", {"cookiefile": str(s.cookies_path)}))
        if s.cookies_navegador:
            guardados = cookies_guardados_path(s)
            if guardados.exists():
                lista.append(Estrategia("cookies:guardados", "Cookies guardados do navegador",
                                        {"cookiefile": str(guardados)}))
            navs = navegadores_instalados() if s.cookies_navegador == "auto" else [s.cookies_navegador]
            # Lê do navegador e grava uma cópia (o yt-dlp salva o cookiefile ao fechar): da próxima
            # vez funciona mesmo com o navegador aberto travando o banco de cookies.
            lista += [Estrategia(f"cookies:{n}", f"Cookies do {n.capitalize()}",
                                 {"cookiesfrombrowser": (n, None, None, None), "cookiefile": str(guardados)})
                      for n in navs]
        vencedora = self.estado.get("estrategia")
        lista.sort(key=lambda e: e.chave != vencedora)
        return lista

    def opcoes_atuais(self) -> dict[str, Any]:
        """Opções extras da estratégia vencedora (somadas a toda chamada ao yt-dlp)."""
        chave = self.estado.get("estrategia")
        for e in self.estrategias():
            if e.chave == chave:
                return dict(e.opcoes)
        return {}

    def _lembrar(self, e: Estrategia) -> None:
        with self._lock:
            mudou = self.estado.get("estrategia") != e.chave
            self.estado.update(estrategia=e.chave, estrategia_nome=e.nome)
            self._salvar()
        if mudou:
            log.info("Autocorreção: estratégia %s passa a ser a padrão.", e.nome)

    # ------------------------------------------------------------------ execução

    def executar(self, funcao: Callable[[dict[str, Any]], T], contexto: str) -> T:
        """Executa ``funcao(opcoes_extras)``; se falhar com erro corrigível, tenta resolver.

        Raises:
            AguardandoCorrecao: bloqueio/rede — tentar de novo após ``espera`` segundos.
            Exception: o erro original, se não for corrigível ou nada funcionar.
        """
        if time.time() < self.bloqueado_ate:
            # Já sabemos que está bloqueado: não martela o YouTube; só tenta a estratégia atual.
            try:
                resultado = funcao(self.opcoes_atuais())
            except Exception as exc:  # noqa: BLE001
                if erro_de_bloqueio(exc):
                    raise AguardandoCorrecao(self._mensagem_bloqueio(), self.bloqueado_ate - time.time()) from exc
                raise
            self._desbloquear(contexto)
            return resultado
        try:
            resultado = funcao(self.opcoes_atuais())
        except Exception as exc:  # noqa: BLE001
            if not erro_corrigivel(exc):
                raise
            return self._curar(funcao, contexto, exc)
        return resultado

    def _curar(self, funcao: Callable[[dict[str, Any]], T], contexto: str, erro: Exception) -> T:
        from .downloader import translate_error

        with self._lock_cura:  # uma cura por vez; as outras threads esperam e aproveitam o resultado
            if time.time() < self.bloqueado_ate:
                raise AguardandoCorrecao(self._mensagem_bloqueio(), self.bloqueado_ate - time.time()) from erro
            nid = self.notificar("Problema detectado", f"{contexto}: {translate_error(erro)[0]} Tentando resolver…",
                                 "trabalhando")
            if not internet_ok():
                self.notificar("Sem conexão com o YouTube", "Vou tentar de novo em alguns minutos.", "falhou",
                               id_existente=nid)
                raise AguardandoCorrecao("Sem conexão com o YouTube.", 120) from erro
            ultimo: Exception = erro
            self._falhas_cookies: dict[str, str] = {}
            for rodada in range(2):
                for e in self.estrategias():
                    if e.chave == (self.estado.get("estrategia") or "padrao") and rodada == 0 and ultimo is erro:
                        continue  # acabou de falhar
                    self.notificar("Trabalhando para corrigir", f"{contexto}: tentando “{e.nome}”…", "trabalhando",
                                   id_existente=nid)
                    try:
                        resultado = funcao(e.opcoes)
                    except Exception as exc:  # noqa: BLE001
                        # Erro de outro tipo (ex.: navegador não deixou ler cookies): registra e segue.
                        if erro_corrigivel(exc) or ultimo is erro:
                            ultimo = exc if erro_corrigivel(exc) else ultimo
                        log.info("Autocorreção: “%s” falhou: %s", e.nome, str(exc)[:200])
                        nav = e.opcoes.get("cookiesfrombrowser")
                        if nav and (motivo := explicar_falha_cookies(nav[0], exc)):
                            self._falhas_cookies[nav[0]] = motivo
                        continue
                    self._lembrar(e)
                    self._desbloquear(contexto)
                    self.notificar("Resolvido ✔", f"{contexto}: funcionou com “{e.nome}”. Vou usar essa forma daqui em diante.",
                                   "resolvido", id_existente=nid)
                    return resultado
                if rodada == 0 and not self._atualizar_ytdlp(nid):
                    break
            return self._desistir(nid, contexto, ultimo)

    def _atualizar_ytdlp(self, nid: int) -> bool:
        """Instala a versão mais nova (estável, depois nightly) e recarrega. Devolve se mudou algo."""
        ultima = self.estado.get("ultima_atualizacao_ts", 0)
        if time.time() - ultima < INTERVALO_ATUALIZACAO:
            return False
        from .downloader import installed_ytdlp_version

        antes = installed_ytdlp_version()
        for nightly in (False, True):
            canal = "nightly" if nightly else "estável"
            self.notificar("Trabalhando para corrigir", f"Atualizando o yt-dlp (versão {canal})…", "trabalhando",
                           id_existente=nid)
            ok, _saida = instalar_ytdlp(nightly)
            depois = installed_ytdlp_version()
            if ok and depois != antes:
                versao = recarregar_ytdlp()
                with self._lock:
                    self.estado.update(ultima_atualizacao_ts=time.time(), ultima_atualizacao=agora_iso(), canal=canal)
                    self._salvar()
                self.notificar("yt-dlp atualizado", f"Versão {versao} ({canal}) carregada sem reiniciar.",
                               "info")
                return True
        with self._lock:
            self.estado.update(ultima_atualizacao_ts=time.time(), ultima_atualizacao=agora_iso())
            self._salvar()
        return False

    def _desistir(self, nid: int, contexto: str, erro: Exception) -> Any:
        from .downloader import translate_error

        if erro_de_bloqueio(erro):
            self.bloqueado_ate = time.time() + self.espera_atual
            minutos = round(self.espera_atual / 60)
            self.espera_atual = min(ESPERA_BLOQUEIO_MAXIMA, self.espera_atual * 2)
            s = self._settings()
            acao = None
            msg = (f"O YouTube bloqueou temporariamente os endereços de internet deste computador (“confirme que "
                   f"você não é um robô”). Tentei as rotas IPv4 e IPv6, clientes alternativos e atualizar o yt-dlp. "
                   f"Vou tentar de novo sozinho em {minutos} min. Se usa VPN, troque de servidor: a Coxinha testa "
                   f"o novo endereço na próxima tentativa.")
            falhas = getattr(self, "_falhas_cookies", {})
            if not s.cookies_navegador and navegadores_instalados():
                acao = {"rotulo": "Autorizar cookies do navegador", "tipo": "cookies_navegador"}
                msg += " Para resolver agora, autorize usar a sessão do YouTube do seu navegador."
            elif falhas:
                msg += " Cookies do navegador: " + "; ".join(falhas.values()) + "."
                acao = {"rotulo": "Tentar de novo", "tipo": "tentar_agora"}
            elif not s.cookies_path.exists():
                msg += " Para resolver agora, envie seu cookies.txt em Configurações."
            self.notificar("Bloqueio do YouTube", msg, "acao" if acao else "falhou", acao=acao, id_existente=nid)
            raise AguardandoCorrecao(self._mensagem_bloqueio(), self.bloqueado_ate - time.time()) from erro
        self.notificar("Não consegui corrigir", f"{contexto}: {translate_error(erro)[0]}", "falhou", id_existente=nid)
        raise erro

    def _desbloquear(self, contexto: str) -> None:
        if self.bloqueado_ate:
            self.bloqueado_ate = 0.0
            self.espera_atual = ESPERA_BLOQUEIO_INICIAL
            self.notificar("Bloqueio encerrado ✔", f"{contexto}: o YouTube voltou a responder.", "resolvido")

    def _mensagem_bloqueio(self) -> str:
        restante = max(1, round((self.bloqueado_ate - time.time()) / 60))
        return f"YouTube bloqueou este endereço temporariamente; nova tentativa automática em ~{restante} min."

    def liberar_agora(self) -> None:
        """Zera a espera de bloqueio (ex.: o usuário autorizou cookies) para tentar já."""
        self.bloqueado_ate = 0.0
        self.espera_atual = ESPERA_BLOQUEIO_INICIAL


#: Instância única usada pela aplicação.
autocorrecao = Autocorrecao()
