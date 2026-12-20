"""The recent messages listed by the panel's ⚠ (toolbelt/messages.py)."""

from homeQGIS.toolbelt.messages import MAX_MESSAGES, MessageLog, plain


def test_plain_text():
    assert plain("<b>Robot</b> unreachable<br>Check&nbsp;it") == "Robot unreachable Check it"


def test_newest_first_and_bounded():
    log = MessageLog()
    for i in range(MAX_MESSAGES + 5):
        log.add(f"message {i}")
    entries = log.entries()
    assert len(entries) == MAX_MESSAGES
    assert entries[0]["text"] == f"message {MAX_MESSAGES + 4}"


def test_same_message_again_is_counted():
    log = MessageLog()
    log.add("Dock bag full", "warning", "maintenance")
    log.add("Dock bag full", "warning", "maintenance")
    assert len(log.entries()) == 1
    assert log.entries()[0]["count"] == 2
    assert log.entries()[0]["tab"] == "maintenance"


def test_alerts_unseen_until_opened():
    log = MessageLog()
    log.add("Saved", "success")
    log.add("Robot unreachable", "warning")
    assert log.unseen_alerts() == 1
    log.mark_seen()
    assert log.unseen_alerts() == 0
    log.clear()
    assert log.entries() == []


def test_empty_message_ignored():
    log = MessageLog()
    log.add("   ")
    assert log.entries() == []
