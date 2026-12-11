"""Ponto de entrada: ``python -m app`` sobe o servidor web."""

from __future__ import annotations

import os
import sys
import time

import uvicorn

from .config import get_settings


def main() -> None:
    """Inicia o uvicorn com host/porta das configurações."""
    for stream in (sys.stdout, sys.stderr):
        try:  # nunca quebrar por causa de emoji num console sem UTF-8
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
        except Exception:  # noqa: BLE001
            pass
    delay = float(os.environ.pop("COXINHA_RESTART_DELAY", "0") or 0)
    if delay:
        time.sleep(delay)  # reinício: espera o processo anterior liberar a porta
    settings = get_settings()
    shown = "localhost" if settings.host in ("127.0.0.1", "0.0.0.0") else settings.host
    print(f"🍗 Coxinha de Frango em http://{shown}:{settings.port}")
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, log_level="warning")


if __name__ == "__main__":
    main()
