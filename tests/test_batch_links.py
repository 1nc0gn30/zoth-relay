"""Tests for Shareable Audit Batch Links (v0.6.0).

Pins the ?cmds= contract between the copy control, the one-shot prefill +
auto-audit applier, the caps, the real control IDs in public/index.html, plus
the 0.6.0 release version pins.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HTML = (REPO / "public" / "index.html").read_text()


def test_share_button_present_and_delegated():
    assert 'data-action="copy-batch-link"' in HTML
    assert 'aria-label="Copy shareable audit batch link"' in HTML
    assert "action === 'copy-batch-link'" in HTML


def test_oneshot_prefill_applier():
    assert "function applyBatchFromURL()" in HTML
    assert "function copyBatchLink(" in HTML
    assert "__batchLinkConsumed" in HTML
    assert "applyBatchFromURL();" in HTML


def test_batch_capped():
    assert ".slice(0, 50)" in HTML
    assert ".slice(0, 4000)" in HTML


def test_prefill_feeds_boot_audit():
    # Prefill runs immediately before the boot audit so a shared link replays
    # the batch end to end through the audited sanitizer. The boot call is the
    # final top-level auditBatchCommands() invocation (not the click handler).
    prefill = HTML.index("applyBatchFromURL();")
    boot = HTML.rindex("auditBatchCommands();")
    tail = HTML[boot:boot + 200]
    assert 0 < prefill < boot and "data-action" not in tail


def test_no_new_innerhtml_sinks():
    assert HTML.count("innerHTML") == 0


def test_version_pinned():
    assert "Zoth Relay v0.6.0" in HTML
    assert "0.5.0" not in HTML
