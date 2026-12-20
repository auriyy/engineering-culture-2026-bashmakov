from types import SimpleNamespace

from app import archive


def test_archive_window_rotation(monkeypatch):
    """Перевіряє обчислення середнього після оновлення вікна."""

    now = 0.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))

    window = archive.RecentWindow()

    assert window.observe(100) is None
    assert window.observe(200) is None

    now = archive.WINDOW_SECONDS

    assert window.observe(3) == 3.0

    assert window.observe(5) is None
    assert window.observe(7) is None
    assert window.observe(9) == 6.0

    now += archive.WINDOW_SECONDS

    assert window.observe(0) is None
    assert window.observe(0) is None
    assert window.observe(0) == 0.0
