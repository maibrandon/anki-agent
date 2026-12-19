import pytest

from anki.consts import QUEUE_TYPE_SUSPENDED

from anki_agent.errors import AgentError


def test_suspend_exact_card_is_retryable_and_undoable(service, col):
    note = col.new_note(col.models.by_name("Cloze"))
    note["Text"] = "{{c1::first}} and {{c2::second}}"
    col.add_note(note, 1)
    first, sibling = note.cards()
    result = service.dispatch(col, "suspend_cards", {"card_ids": [first.id]})
    assert result.payload["suspended_count"] == 1
    assert col.get_card(first.id).queue == QUEUE_TYPE_SUSPENDED
    assert col.get_card(sibling.id).queue == sibling.queue
    assert service.suspend_cards(col, [first.id]).payload["already_applied"]
    col.undo()
    assert col.get_card(first.id).queue == first.queue


def test_suspend_missing_card_rejects_entire_batch(service, col):
    note = col.new_note(col.models.by_name("Basic"))
    note["Front"] = "Question"
    col.add_note(note, 1)
    card, = note.cards()
    with pytest.raises(AgentError, match="no cards were suspended"):
        service.suspend_cards(col, [card.id, 1])
    assert col.get_card(card.id).queue == card.queue


def test_unsuspend_exact_cards_skips_active_and_buried(service, col):
    note = col.new_note(col.models.by_name("Cloze"))
    note["Text"] = "{{c1::restore}} {{c2::keep}} {{c3::active}} {{c4::buried}}"
    col.add_note(note, 1)
    first, sibling, active, buried = note.cards()
    col.sched.bury_cards([buried.id])
    buried_queue = col.get_card(buried.id).queue
    service.suspend_cards(col, [first.id, sibling.id])
    ids = [first.id, active.id, buried.id]
    result = service.dispatch(col, "unsuspend_cards", {"card_ids": ids})
    assert result.payload["unsuspended_count"] == 1
    assert col.get_card(first.id).queue == first.queue
    assert col.get_card(first.id).due == first.due
    assert col.get_card(active.id).queue == active.queue
    assert col.get_card(buried.id).queue == buried_queue
    assert col.get_card(sibling.id).queue == QUEUE_TYPE_SUSPENDED
    assert service.unsuspend_cards(col, ids).payload["already_applied"]
    col.undo()
    assert col.get_card(first.id).queue == QUEUE_TYPE_SUSPENDED


def test_unsuspend_validates_before_writing(service, col):
    note = col.new_note(col.models.by_name("Basic"))
    note["Front"] = "Question"
    col.add_note(note, 1)
    card, = note.cards()
    service.suspend_cards(col, [card.id])
    for ids in ([], [True], [card.id, card.id], [card.id, 1], list(range(1, 502))):
        with pytest.raises(AgentError):
            service.unsuspend_cards(col, ids)
        assert col.get_card(card.id).queue == QUEUE_TYPE_SUSPENDED


def test_unbury_only_selected_manual_and_sibling_burials(service, col):
    note = col.new_note(col.models.by_name("Cloze"))
    note["Text"] = "{{c1::manual}} {{c2::auto}} {{c3::held}} {{c4::active}} {{c5::other}}"
    col.add_note(note, 1)
    manual, auto, held, active, other = note.cards()
    col.sched.bury_cards([manual.id, other.id])
    col.sched.bury_cards([auto.id], manual=False)
    service.suspend_cards(col, [held.id])
    before = [c.queue for c in note.cards()]
    ids = [manual.id, auto.id, held.id, active.id]
    with pytest.raises(AgentError, match="no cards were unburied"):
        service.unbury_cards(col, ids + [1])
    assert [c.queue for c in note.cards()] == before
    result = service.dispatch(col, "unbury_cards", {"card_ids": ids})
    assert result.payload["unburied_count"] == 2
    assert [c.queue for c in note.cards()] == [
        manual.queue, auto.queue, QUEUE_TYPE_SUSPENDED, active.queue, before[4]]
    assert service.unbury_cards(col, ids).payload["already_applied"]
    col.undo()
    assert [c.queue for c in note.cards()] == before
