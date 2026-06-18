import sys
from importlib import reload
from io import StringIO
from pathlib import Path

import pytest

from main import main


def test_main_help(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "--help"])
    with pytest.raises(SystemExit):
        main()
    captured = capsys.readouterr()
    assert "TaskManagerCLI" in captured.out
