"""Testes de validação e classificação de URLs."""

import pytest

from app.downloader import InvalidUrlError, classify_url, extract_video_id, translate_error, validate_url


@pytest.mark.parametrize(
    "url",
    [
        "https://www.youtube.com/watch?v=jNQXAC9IVRw",
        "http://youtube.com/watch?v=jNQXAC9IVRw&t=10",
        "youtu.be/jNQXAC9IVRw",
        "https://m.youtube.com/watch?v=jNQXAC9IVRw",
        "https://music.youtube.com/watch?v=jNQXAC9IVRw",
        "https://www.youtube.com/shorts/jNQXAC9IVRw",
        "https://www.youtube.com/playlist?list=PL1234567890",
        "https://www.youtube.com/@canal",
        "https://www.youtube.com/channel/UC4QobU6STFB0P71PMvOGN5A",
        "  https://YOUTU.BE/jNQXAC9IVRw  ",
    ],
)
def test_urls_validas(url: str) -> None:
    assert validate_url(url).startswith("https://")


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "https://vimeo.com/123",
        "https://youtube.com.evil.com/watch?v=jNQXAC9IVRw",
        "https://evil.com/?u=youtube.com",
        "ftp://youtube.com/watch?v=jNQXAC9IVRw",
        "javascript:alert(1)",
        "https://youtu.be/",
        "https://youtu.be/curto",
        "https://www.youtube.com/",
        "https://www.youtube.com/watch?v=abc def",
    ],
)
def test_urls_invalidas(url: str) -> None:
    with pytest.raises(InvalidUrlError):
        validate_url(url)


@pytest.mark.parametrize(
    ("url", "kind"),
    [
        ("https://www.youtube.com/watch?v=jNQXAC9IVRw", "video"),
        ("https://www.youtube.com/watch?v=jNQXAC9IVRw&list=PLabc", "video"),
        ("https://youtu.be/jNQXAC9IVRw", "video"),
        ("https://www.youtube.com/shorts/jNQXAC9IVRw", "video"),
        ("https://www.youtube.com/playlist?list=PLabc", "playlist"),
        ("https://www.youtube.com/@canal", "channel"),
        ("https://www.youtube.com/@canal/videos", "channel"),
        ("https://www.youtube.com/c/Canal", "channel"),
    ],
)
def test_classificacao(url: str, kind: str) -> None:
    assert classify_url(url) == kind


def test_extrai_id() -> None:
    assert extract_video_id("https://www.youtube.com/watch?v=jNQXAC9IVRw") == "jNQXAC9IVRw"
    assert extract_video_id("https://youtu.be/jNQXAC9IVRw?t=3") == "jNQXAC9IVRw"
    assert extract_video_id("https://www.youtube.com/shorts/jNQXAC9IVRw") == "jNQXAC9IVRw"
    assert extract_video_id("https://www.youtube.com/@canal") is None


@pytest.mark.parametrize(
    ("message", "expected", "retryable"),
    [
        ("ERROR: [youtube] x: Video unavailable. The uploader has not made this video available in your country", "região", False),
        ("ERROR: Sign in to confirm your age. This video may be inappropriate", "cookies", False),
        ("ERROR: [youtube] x: Private video. Sign in if you've been granted access", "privado", False),
        ("ERROR: unable to download video data: HTTP Error 403: Forbidden", "403", True),
        ("<urlopen error [Errno 11001] getaddrinfo failed>", "rede", True),
        ("ERROR: You have requested merging of multiple formats but ffmpeg is not installed", "ffmpeg", False),
        ("algo totalmente novo", "Erro inesperado", False),
    ],
)
def test_traducao_de_erros(message: str, expected: str, retryable: bool) -> None:
    text, again = translate_error(message)
    assert expected in text
    assert again is retryable
