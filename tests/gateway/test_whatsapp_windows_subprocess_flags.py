"""Regression coverage for hidden short-lived WhatsApp subprocesses on Windows.

The gateway commonly runs under pythonw.exe. A synchronous console application
spawned from that console-less process will create a visible console window
unless it receives CREATE_NO_WINDOW. These three calls are Windows-reachable:
the Node requirements probe (every monitor cycle), bridge taskkill cleanup, and
npm install during bridge setup.
"""

import ast
import inspect
import textwrap

from plugins.platforms.whatsapp import adapter


def _subprocess_run_calls(function):
    """Return direct ``subprocess.run`` call nodes from *function*."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(function)))
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "subprocess"
        and node.func.attr == "run"
    ]


def _has_windows_hide_flags(call):
    return any(
        keyword.arg == "creationflags"
        and isinstance(keyword.value, ast.Call)
        and isinstance(keyword.value.func, ast.Name)
        and keyword.value.func.id == "windows_hide_flags"
        for keyword in call.keywords
    )


def test_windows_reachable_whatsapp_run_calls_hide_console_windows():
    """Every synchronous Windows-reachable adapter command suppresses a console."""
    calls = [
        *_subprocess_run_calls(adapter.check_whatsapp_requirements),
        *_subprocess_run_calls(adapter._terminate_bridge_process),
        *_subprocess_run_calls(adapter.WhatsAppAdapter.connect),
    ]

    assert len(calls) == 3
    assert all(_has_windows_hide_flags(call) for call in calls)
