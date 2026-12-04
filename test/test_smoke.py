from arquivix_notas import VERSION, __version__


def test_version() -> None:
    assert VERSION == "0.8.0"
    assert __version__ == VERSION
