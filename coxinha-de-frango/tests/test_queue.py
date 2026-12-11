"""Testes da fila e do agendador com mocks (nenhum vídeo real é baixado)."""

from __future__ import annotations

import asyncio
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from sqlmodel import select

from app.config import Settings
from app.downloader import DownloadCancelled, DownloadOptions, DownloadResult, IntegrityError, JobContext
from app.models import Job, LibraryItem, Subscription, session_scope
from app.queue import DownloadQueue
from app.scheduler import SubscriptionScheduler, archived_ids

URL = "https://www.youtube.com/watch?v=jNQXAC9IVRw"


def vid_url(n: int) -> str:
    return f"https://www.youtube.com/watch?v=video{n:06d}"


async def wait_for(pred: Callable[[], bool], timeout: float = 5.0) -> None:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return
        await asyncio.sleep(0.02)
    raise AssertionError("condição não atingida a tempo")


def status_of(job_id: int) -> str:
    with session_scope() as s:
        job = s.get(Job, job_id)
        return job.status if job else "removido"


def make_queue(settings: Settings, runner: Any, **kw: Any) -> DownloadQueue:
    return DownloadQueue(runner=runner, settings_provider=lambda: settings, backoff_base=0.01, **kw)


def ok_runner(tmp: Path) -> Callable[[JobContext, Settings], DownloadResult]:
    def run(ctx: JobContext, _s: Settings) -> DownloadResult:
        ctx.report({"status": "baixando", "progress": 50.0, "speed": 1000, "eta": 1, "stage": "Baixando vídeo"})
        f = tmp / f"{ctx.job_id}.mkv"
        f.write_bytes(b"x" * 100)
        info = {"id": ctx.video_id, "title": "Título", "channel": "Canal", "height": 2160, "width": 3840,
                "fps": 60, "vcodec": "vp09", "acodec": "opus", "upload_date": "20240131", "duration": 10}
        return DownloadResult(skipped=False, filepath=f, info=info, integrity="ok")
    return run


def test_download_concluido_vai_para_biblioteca(db: None, settings: Settings, tmp_path: Path) -> None:
    async def main() -> None:
        q = make_queue(settings, ok_runner(tmp_path))
        events = q.subscribe()
        await q.start()
        job = q.add(URL, DownloadOptions())
        await wait_for(lambda: status_of(job.id) == "concluido")
        await q.stop()
        msgs = []
        while not events.empty():
            msgs.append(events.get_nowait())
        assert any(m["type"] == "job" and m["job"]["status"] == "baixando" for m in msgs)
        assert any(m["type"] == "library_changed" for m in msgs)

    asyncio.run(main())
    with session_scope() as s:
        item = s.exec(select(LibraryItem)).one()
        job = s.exec(select(Job)).one()
    assert item.height == 2160 and item.upload_date == "2024-01-31" and item.filesize == 100
    assert item.integrity == "ok" and not item.audio_only
    assert job.title == "Título" and job.progress == 100.0 and job.attempts == 1


def test_ja_baixado_fica_ignorado(db: None, settings: Settings) -> None:
    async def main() -> int:
        q = make_queue(settings, lambda ctx, s: DownloadResult(skipped=True))
        await q.start()
        job = q.add(URL, DownloadOptions())
        await wait_for(lambda: status_of(job.id) == "ignorado")
        await q.stop()
        return job.id

    asyncio.run(main())


def test_erro_de_rede_tenta_de_novo_com_backoff(db: None, settings: Settings, tmp_path: Path) -> None:
    calls: list[float] = []
    good = ok_runner(tmp_path)

    def flaky(ctx: JobContext, s: Settings) -> DownloadResult:
        calls.append(time.monotonic())
        if len(calls) < 3:
            raise RuntimeError("ERROR: unable to download webpage: <urlopen error timed out>")
        return good(ctx, s)

    async def main() -> int:
        q = make_queue(settings, flaky)
        await q.start()
        job = q.add(URL, DownloadOptions())
        await wait_for(lambda: status_of(job.id) == "concluido")
        await q.stop()
        return job.id

    job_id = asyncio.run(main())
    assert len(calls) == 3
    assert calls[2] - calls[1] >= 0.015  # 2ª espera = backoff_base × 2 (0,02 s), com folga para o relógio
    with session_scope() as s:
        assert s.get(Job, job_id).attempts == 3


def test_erro_de_rede_desiste_apos_maximo(db: None, settings: Settings) -> None:
    settings.max_retries = 2
    calls = []

    def always_fail(ctx: JobContext, s: Settings) -> DownloadResult:
        calls.append(1)
        raise RuntimeError("HTTP Error 503: Service Unavailable connection reset")

    async def main() -> int:
        q = make_queue(settings, always_fail)
        await q.start()
        job = q.add(URL, DownloadOptions())
        await wait_for(lambda: status_of(job.id) == "erro")
        await q.stop()
        return job.id

    job_id = asyncio.run(main())
    assert len(calls) == 3  # 1 tentativa + 2 novas tentativas
    with session_scope() as s:
        assert "rede" in (s.get(Job, job_id).error or "")


def test_erro_definitivo_nao_repete(db: None, settings: Settings) -> None:
    calls = []

    def fail(ctx: JobContext, s: Settings) -> DownloadResult:
        calls.append(1)
        raise RuntimeError("ERROR: [youtube] x: Private video")

    def integrity_fail(ctx: JobContext, s: Settings) -> DownloadResult:
        raise IntegrityError("Duração inesperada")

    async def main() -> tuple[int, int]:
        q = make_queue(settings, fail)
        await q.start()
        a = q.add(URL, DownloadOptions())
        await wait_for(lambda: status_of(a.id) == "erro")
        q._runner = integrity_fail
        b = q.add(URL, DownloadOptions())
        await wait_for(lambda: status_of(b.id) == "erro")
        await q.stop()
        return a.id, b.id

    a, b = asyncio.run(main())
    assert len(calls) == 1
    with session_scope() as s:
        assert "privado" in s.get(Job, a).error
        assert "integridade" in s.get(Job, b).error


def test_respeita_concorrencia(db: None, settings: Settings) -> None:
    settings.concurrency = 2
    lock = threading.Lock()
    running = 0
    peak = 0
    release = threading.Event()

    def slow(ctx: JobContext, s: Settings) -> DownloadResult:
        nonlocal running, peak
        with lock:
            running += 1
            peak = max(peak, running)
        release.wait(5)
        with lock:
            running -= 1
        return DownloadResult(skipped=True)

    async def main() -> None:
        q = make_queue(settings, slow)
        await q.start()
        ids = [q.add(vid_url(i), DownloadOptions()).id for i in range(5)]
        await wait_for(lambda: running == 2)
        await asyncio.sleep(0.2)
        assert [status_of(i) for i in ids].count("aguardando") == 3
        release.set()
        await wait_for(lambda: all(status_of(i) == "ignorado" for i in ids))
        await q.stop()

    asyncio.run(main())
    assert peak == 2


def blocking_runner(started: threading.Event) -> Callable[[JobContext, Settings], DownloadResult]:
    def run(ctx: JobContext, s: Settings) -> DownloadResult:
        started.set()
        while not ctx.cancel_event.wait(0.01):
            ctx.report({"status": "baixando", "progress": 10.0})
        raise DownloadCancelled()
    return run


def test_pausar_e_retomar(db: None, settings: Settings, tmp_path: Path) -> None:
    started = threading.Event()

    async def main() -> None:
        q = make_queue(settings, blocking_runner(started))
        await q.start()
        job = q.add(URL, DownloadOptions())
        await wait_for(started.is_set)
        assert q.pause(job.id)
        await wait_for(lambda: status_of(job.id) == "pausado")
        q._runner = ok_runner(tmp_path)
        assert q.retry(job.id)
        await wait_for(lambda: status_of(job.id) == "concluido")
        await q.stop()

    asyncio.run(main())


def test_cancelar_e_remover(db: None, settings: Settings) -> None:
    started = threading.Event()

    async def main() -> None:
        settings.concurrency = 1
        q = make_queue(settings, blocking_runner(started))
        await q.start()
        running = q.add(vid_url(1), DownloadOptions())
        waiting = q.add(vid_url(2), DownloadOptions())
        await wait_for(started.is_set)
        assert q.cancel(waiting.id)  # cancelar quem ainda aguarda
        assert status_of(waiting.id) == "cancelado"
        assert q.remove(running.id)  # remover quem está rodando
        await wait_for(lambda: status_of(running.id) == "removido")
        assert not q.pause(waiting.id)  # já finalizado
        assert q.clear_finished() == 1
        assert status_of(waiting.id) == "removido"
        await q.stop()

    asyncio.run(main())


def test_reinicio_recupera_tarefas_interrompidas(db: None, settings: Settings, tmp_path: Path) -> None:
    with session_scope() as s:
        s.add(Job(url=URL, video_id="jNQXAC9IVRw", status="baixando", progress=42.0))

    async def main() -> None:
        q = make_queue(settings, ok_runner(tmp_path))
        await q.start()
        await wait_for(lambda: status_of(1) == "concluido")
        await q.stop()

    asyncio.run(main())


def test_options_chegam_ao_runner(db: None, settings: Settings) -> None:
    seen: list[DownloadOptions] = []

    def capture(ctx: JobContext, s: Settings) -> DownloadResult:
        seen.append(ctx.options)
        return DownloadResult(skipped=True)

    async def main() -> None:
        q = make_queue(settings, capture)
        await q.start()
        job = q.add(URL, DownloadOptions(quality="1080", container="mp4", subtitles=True))
        await wait_for(lambda: status_of(job.id) == "ignorado")
        await q.stop()

    asyncio.run(main())
    assert seen[0].quality == "1080" and seen[0].container == "mp4" and seen[0].subtitles


# ---------------------------------------------------------------- agendador


def _listing(*ids: str) -> dict[str, Any]:
    return {"title": "Canal X", "channel": "Canal X",
            "entries": [{"id": i, "title": f"V {i}", "channel": "Canal X"} for i in ids]}


def test_assinatura_baixa_so_o_que_falta(db: None, settings: Settings) -> None:
    settings.archive_path.write_text("youtube aaaaaaaaaaa\nyoutube bbbbbbbbbbb\n", encoding="utf-8")
    assert archived_ids(settings) == {"aaaaaaaaaaa", "bbbbbbbbbbb"}
    with session_scope() as s:
        sub = Subscription(url="https://www.youtube.com/@x", options_json=DownloadOptions(quality="720").model_dump_json())
        s.add(sub)
        s.flush()
        sub_id = sub.id

    listing = _listing("aaaaaaaaaaa", "bbbbbbbbbbb", "ccccccccccc", "ddddddddddd")

    async def main() -> None:
        q = make_queue(settings, lambda c, s: DownloadResult(skipped=True))  # fila não iniciada: tarefas ficam aguardando
        sched = SubscriptionScheduler(q, lister=lambda url, st, limit=None: listing, settings_provider=lambda: settings)
        assert sched.due_subscriptions() == [sub_id]
        r1 = await sched.check(sub_id)
        assert r1["added"] == 2
        r2 = await sched.check(sub_id)  # já estão na fila: nada novo
        assert r2["added"] == 0
        assert sched.due_subscriptions() == []

    asyncio.run(main())
    with session_scope() as s:
        jobs = s.exec(select(Job)).all()
        sub = s.get(Subscription, sub_id)
    assert sorted(j.video_id for j in jobs) == ["ccccccccccc", "ddddddddddd"]
    assert all(j.subscription_id == sub_id for j in jobs)
    assert DownloadOptions.model_validate_json(jobs[0].options_json).quality == "720"
    assert sub.name == "Canal X" and sub.last_checked is not None


def test_assinatura_somente_novos(db: None, settings: Settings) -> None:
    with session_scope() as s:
        sub = Subscription(url="https://www.youtube.com/@x", only_new=True)
        s.add(sub)
        s.flush()
        sub_id = sub.id
    listing = _listing("aaaaaaaaaaa", "bbbbbbbbbbb")

    async def main() -> None:
        q = make_queue(settings, lambda c, s: DownloadResult(skipped=True))
        sched = SubscriptionScheduler(q, lister=lambda url, st, limit=None: listing, settings_provider=lambda: settings)
        r1 = await sched.check(sub_id)
        assert r1["added"] == 0  # linha de base
        listing["entries"].append({"id": "nnnnnnnnnnn", "title": "Novo"})
        r2 = await sched.check(sub_id)
        assert r2["added"] == 1

    asyncio.run(main())


def test_assinatura_com_erro_de_listagem(db: None, settings: Settings) -> None:
    with session_scope() as s:
        sub = Subscription(url="https://www.youtube.com/@x")
        s.add(sub)
        s.flush()
        sub_id = sub.id

    def boom(url: str, st: Settings, limit: int | None = None) -> dict[str, Any]:
        raise RuntimeError("ERROR: This channel does not exist")

    async def main() -> dict[str, Any]:
        q = make_queue(settings, lambda c, s: DownloadResult(skipped=True))
        return await SubscriptionScheduler(q, lister=boom, settings_provider=lambda: settings).check(sub_id)

    result = asyncio.run(main())
    assert result["ok"] is False
    with session_scope() as s:
        assert s.get(Subscription, sub_id).last_result.startswith("Erro")


@pytest.mark.parametrize("pct", [0.0, 50.0])
def test_snapshot_inclui_progresso_ao_vivo(db: None, settings: Settings, pct: float) -> None:
    q = make_queue(settings, lambda c, s: DownloadResult(skipped=True))
    job = q.add(URL, DownloadOptions())
    job.status = "baixando"
    q._live[job.id] = {"speed": 123, "eta": 4, "progress": pct}
    snap = q.snapshot(job)
    assert snap["speed"] == 123 and snap["progress"] == pct and snap["options"]["quality"] == "best"
