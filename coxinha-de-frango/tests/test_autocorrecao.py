"""Testes da autocorreção (com mocks: nenhum acesso ao YouTube) e da validação de trechos."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from app import autocorrecao as modulo
from app.autocorrecao import AguardandoCorrecao, Autocorrecao
from app.config import Settings
from app.downloader import DownloadOptions, Trecho, build_ydl_opts

BLOQUEIO = "ERROR: [youtube] abc: Sign in to confirm you’re not a bot. This helps protect our community."


@pytest.fixture
def motor(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> Autocorrecao:
    monkeypatch.setattr(modulo, "internet_ok", lambda timeout=6.0: True)
    monkeypatch.setattr(modulo, "instalar_ytdlp", lambda nightly: (True, "ok"))
    monkeypatch.setattr(modulo, "navegadores_instalados", lambda: ["firefox"])
    a = Autocorrecao(settings_provider=lambda: settings)
    a.recebidas: list[dict[str, Any]] = []  # type: ignore[attr-defined]
    a.emitir = a.recebidas.append  # type: ignore[attr-defined]
    return a


def test_sucesso_direto_nao_notifica(motor: Autocorrecao) -> None:
    assert motor.executar(lambda extras: "ok", "Teste") == "ok"
    assert motor.recebidas == []  # type: ignore[attr-defined]


def test_cura_com_cliente_alternativo_e_lembra(motor: Autocorrecao) -> None:
    chamadas: list[dict[str, Any]] = []

    def funcao(extras: dict[str, Any]) -> str:
        chamadas.append(extras)
        clientes = extras.get("extractor_args", {}).get("youtube", {}).get("player_client")
        if clientes == ["mweb"]:
            return "funcionou"
        raise RuntimeError("ERROR: HTTP Error 403: Forbidden")

    assert motor.executar(funcao, "Análise") == "funcionou"
    assert motor.estado["estrategia"] == "cliente:mweb"
    assert motor.opcoes_atuais()["extractor_args"]["youtube"]["player_client"] == ["mweb"]
    assert motor.recebidas[-1]["notificacao"]["status"] == "resolvido"  # type: ignore[attr-defined]
    # da próxima vez, a estratégia vencedora é usada logo de cara
    chamadas.clear()
    assert motor.executar(funcao, "Análise") == "funcionou"
    assert len(chamadas) == 1


def test_erro_nao_corrigivel_passa_direto(motor: Autocorrecao) -> None:
    def funcao(extras: dict[str, Any]) -> str:
        raise RuntimeError("ERROR: [youtube] x: Private video")

    with pytest.raises(RuntimeError, match="Private"):
        motor.executar(funcao, "Análise")
    assert motor.recebidas == []  # type: ignore[attr-defined]


def test_bloqueio_vira_espera_e_oferece_cookies(motor: Autocorrecao) -> None:
    tentativas = []

    def funcao(extras: dict[str, Any]) -> str:
        tentativas.append(extras)
        raise RuntimeError(BLOQUEIO)

    with pytest.raises(AguardandoCorrecao) as exc:
        motor.executar(funcao, "Download")
    assert exc.value.espera > 500  # ~10 min
    assert len(tentativas) > 5  # padrão + clientes alternativos (+ nova rodada após atualizar)
    final = motor.recebidas[-1]["notificacao"]  # type: ignore[attr-defined]
    assert final["status"] == "acao" and final["acao"]["tipo"] == "cookies_navegador"
    # durante o bloqueio, nova chamada não martela o YouTube: 1 tentativa e espera de novo
    tentativas.clear()
    with pytest.raises(AguardandoCorrecao):
        motor.executar(funcao, "Download")
    assert len(tentativas) == 1


def test_bloqueio_termina_quando_volta_a_funcionar(motor: Autocorrecao) -> None:
    with pytest.raises(AguardandoCorrecao):
        motor.executar(lambda extras: (_ for _ in ()).throw(RuntimeError(BLOQUEIO)), "Download")
    assert motor.executar(lambda extras: "ok", "Download") == "ok"
    assert motor.bloqueado_ate == 0
    assert motor.recebidas[-1]["notificacao"]["titulo"].startswith("Bloqueio encerrado")  # type: ignore[attr-defined]


def test_sem_internet(motor: Autocorrecao, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(modulo, "internet_ok", lambda timeout=6.0: False)
    with pytest.raises(AguardandoCorrecao) as exc:
        motor.executar(lambda extras: (_ for _ in ()).throw(RuntimeError("HTTP Error 403")), "Análise")
    assert exc.value.espera == 120


def test_cookies_do_navegador_so_com_autorizacao(motor: Autocorrecao, settings: Settings) -> None:
    assert not any("cookiesfrombrowser" in e.opcoes for e in motor.estrategias())
    settings.cookies_navegador = "auto"
    nav = [e for e in motor.estrategias() if "cookiesfrombrowser" in e.opcoes]
    assert [e.opcoes["cookiesfrombrowser"][0] for e in nav] == ["firefox"]


def test_configuracao_de_navegador_invalido() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, cookies_navegador="netscape")  # type: ignore[call-arg]
    with pytest.raises(ValidationError):
        Settings(_env_file=None, proxy="ftp://x")  # type: ignore[call-arg]


# ---------------------------------------------------------------- trechos


def test_trecho_valida_ordem_e_minimo() -> None:
    assert Trecho(inicio=5, fim=12).rotulo() == "00:00:05–00:00:12"
    with pytest.raises(ValidationError):
        Trecho(inicio=10, fim=5)
    with pytest.raises(ValidationError):
        Trecho(inicio=10, fim=10.5)
    with pytest.raises(ValidationError):
        DownloadOptions(trechos=[Trecho(inicio=i, fim=i + 2) for i in range(0, 63, 3)])  # 21 > máximo


def test_opcoes_com_trechos(settings: Settings) -> None:
    o = DownloadOptions(trechos=[Trecho(inicio=5, fim=12), Trecho(inicio=30, fim=41)], corte_preciso=True)
    opts = build_ydl_opts(o, settings, extras={})
    assert callable(opts["download_ranges"])
    assert opts["force_keyframes_at_cuts"] is True
    assert "download_archive" not in opts  # trechos não marcam o vídeo como baixado
    assert "%(section_start>%H-%M-%S)s" in opts["outtmpl"]["default"]
    assert "-reconnect_on_network_error" in opts["external_downloader_args"]["ffmpeg_i"]
    secoes = list(opts["download_ranges"]({}, None))
    assert [(s["start_time"], s["end_time"]) for s in secoes] == [(5, 12), (30, 41)]


def test_trechos_pedem_em_pedacos_quando_o_ffmpeg_aceita(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    """Sem -request_size o YouTube limita a ~12 KB/s o pedido único do ffmpeg (trecho travado em 0 bytes)."""
    from app import downloader

    o = DownloadOptions(trechos=[Trecho(inicio=0, fim=3642)])
    monkeypatch.setattr(downloader, "ffmpeg_aceita_request_size", lambda _p: True)
    args = build_ydl_opts(o, settings, extras={})["external_downloader_args"]["ffmpeg_i"]
    assert args[args.index("-request_size") + 1] == str(downloader.FFMPEG_TAMANHO_PEDIDO)
    monkeypatch.setattr(downloader, "ffmpeg_aceita_request_size", lambda _p: False)  # ffmpeg antigo
    args = build_ydl_opts(o, settings, extras={})["external_downloader_args"]["ffmpeg_i"]
    assert "-request_size" not in args and "-reconnect" in args


def test_deteccao_de_request_size_no_ffmpeg_real() -> None:
    from app.downloader import ffmpeg_aceita_request_size, find_binary

    caminho = find_binary("ffmpeg")
    if not caminho:
        pytest.skip("ffmpeg não instalado")
    assert isinstance(ffmpeg_aceita_request_size(caminho), bool)
    assert ffmpeg_aceita_request_size("C:/nao/existe/ffmpeg.exe") is False


def test_sem_trechos_mantem_archive(settings: Settings) -> None:
    opts = build_ydl_opts(DownloadOptions(), settings, extras={})
    assert "download_ranges" not in opts and opts["download_archive"]


def test_encerrar_ffmpegs_nao_deixa_orfaos() -> None:
    """Ao reiniciar/desligar, o ffmpeg de um trecho não pode sobreviver gravando o mesmo .part."""
    import subprocess
    import sys

    from app import downloader

    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    downloader._FFMPEG_POR_THREAD[-1] = proc
    try:
        assert downloader.encerrar_ffmpegs() == 1
        assert proc.wait(timeout=10) is not None
        assert downloader._FFMPEG_POR_THREAD == {}
        assert downloader.encerrar_ffmpegs() == 0
    finally:
        if proc.poll() is None:
            proc.kill()


def test_tracker_estima_tamanho_do_trecho() -> None:
    from app.downloader import JobContext, _ProgressTracker

    ctx = JobContext(job_id=1, url="u", options=DownloadOptions(trechos=[Trecho(inicio=0, fim=3600)]),
                     report=lambda _d: None)
    t = _ProgressTracker(ctx)
    t.inicio_do_trecho({"_filename": "C:/x/v [trecho].mkv", "duration": 7200, "section_start": 0, "section_end": 3600,
                        "requested_formats": [{"filesize": 1000}, {"filesize_approx": 200}]})
    assert t.estimado == 600 and str(t.parte).endswith("v [trecho].mkv.part")


# ---------------------------------------------------------------- rotas, cookies guardados e recarga (1.2.3)


def test_rotas_ipv4_e_ipv6_vem_logo_depois_do_padrao(motor: Autocorrecao) -> None:
    """VPN que só cobre IPv4: o IPv6 do provedor fica bloqueado; forçar a rota IPv4 resolve."""
    chaves = [e.chave for e in motor.estrategias()]
    assert chaves[:3] == ["padrao", "rota:ipv4", "rota:ipv6"]
    rotas = {e.chave: e.opcoes.get("source_address") for e in motor.estrategias()}
    assert rotas["rota:ipv4"] == "0.0.0.0" and rotas["rota:ipv6"] == "::"

    def funcao(extras: dict[str, Any]) -> str:
        if extras.get("source_address") == "0.0.0.0":
            return "ok"
        raise RuntimeError(BLOQUEIO)

    assert motor.executar(funcao, "Download") == "ok"
    assert motor.estado["estrategia"] == "rota:ipv4"
    assert motor.opcoes_atuais() == {"source_address": "0.0.0.0"}


def test_cookies_do_navegador_ficam_guardados(motor: Autocorrecao, settings: Settings) -> None:
    from app.autocorrecao import cookies_guardados_path

    settings.cookies_navegador = "edge"
    edge = next(e for e in motor.estrategias() if e.chave == "cookies:edge")
    assert edge.opcoes["cookiefile"] == str(cookies_guardados_path(settings))  # o yt-dlp grava a cópia ao fechar
    assert not any(e.chave == "cookies:guardados" for e in motor.estrategias())
    cookies_guardados_path(settings).write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    chaves = [e.chave for e in motor.estrategias()]
    assert chaves.index("cookies:guardados") < chaves.index("cookies:edge")


def test_bloqueio_explica_navegador_aberto(motor: Autocorrecao, settings: Settings) -> None:
    from app.autocorrecao import explicar_falha_cookies

    assert "feche o Edge" in (explicar_falha_cookies("edge", "ERROR: Could not copy Chrome cookie database") or "")
    assert "Firefox" in (explicar_falha_cookies("chrome", "ERROR: Failed to decrypt with DPAPI") or "")
    assert explicar_falha_cookies("edge", "outra coisa") is None
    settings.cookies_navegador = "edge"

    def funcao(extras: dict[str, Any]) -> str:
        if "cookiesfrombrowser" in extras:
            raise RuntimeError("ERROR: Could not copy Chrome cookie database. See issues/7271")
        raise RuntimeError(BLOQUEIO)

    with pytest.raises(AguardandoCorrecao):
        motor.executar(funcao, "Download")
    final = motor.recebidas[-1]["notificacao"]  # type: ignore[attr-defined]
    assert "feche o Edge" in final["mensagem"] and final["acao"]["tipo"] == "tentar_agora"


def test_recarregar_ytdlp_nao_embrulha_o_urllib3_duas_vezes() -> None:
    """Regressão: depois de atualizar o yt-dlp sem reiniciar, toda requisição falhava com
    ``'Urllib3PercentREOverride' object has no attribute 'sub'``."""
    import re

    import urllib3.util.url as url_mod

    from app.autocorrecao import recarregar_ytdlp

    recarregar_ytdlp()
    recarregar_ytdlp()
    embrulho = url_mod._PERCENT_RE
    assert type(embrulho).__name__ == "Urllib3PercentREOverride"
    assert isinstance(embrulho.re, re.Pattern)  # um único embrulho
    assert embrulho.sub("x", "%41") == "x"  # o que quebrava


def test_servidor_de_midia_que_nao_responde_e_trocado(monkeypatch: pytest.MonkeyPatch) -> None:
    """Caso real: a rota IPv4 recebeu um servidor googlevideo que não aceitava conexões (download parado)."""
    from app import downloader

    url = ("https://rr1---sn-n25jxm-cnce.googlevideo.com/videoplayback?expire=1&itag=251"
           "&mn=sn-n25jxm-cnce%2Csn-2obg05-j3&fvip=1&ip=1.2.3.4")
    assert downloader.servidores_alternativos(url) == ["rr1---sn-2obg05-j3.googlevideo.com"]
    vivos = {"rr1---sn-2obg05-j3.googlevideo.com"}
    testados: list[tuple[str, str | None]] = []

    def alcance(host: str, origem: str | None = None, timeout: float = 4.0) -> bool:
        testados.append((host, origem))
        return host in vivos

    monkeypatch.setattr(downloader, "servidor_alcancavel", alcance)
    novo = downloader.escolher_servidor(url, "0.0.0.0")
    assert novo.startswith("https://rr1---sn-2obg05-j3.googlevideo.com/videoplayback?") and "itag=251" in novo
    assert testados[0] == ("rr1---sn-n25jxm-cnce.googlevideo.com", "0.0.0.0")
    vivos.add("rr1---sn-n25jxm-cnce.googlevideo.com")
    assert downloader.escolher_servidor(url) == url  # o original responde: nada muda
    assert downloader.escolher_servidor("https://example.com/x.mp4") == "https://example.com/x.mp4"


def test_alcance_do_servidor_usa_cache_e_familia(monkeypatch: pytest.MonkeyPatch) -> None:
    from app import downloader

    downloader._ALCANCE_SERVIDOR.clear()
    assert downloader.servidor_alcancavel("nao-existe.invalid", "0.0.0.0", timeout=1) is False
    assert ("nao-existe.invalid", "0.0.0.0") in downloader._ALCANCE_SERVIDOR
