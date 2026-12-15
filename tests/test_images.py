import base64

import pytest
from PyQt6.QtCore import QBuffer, QIODevice
from PyQt6.QtGui import QImage
from anki_agent.errors import AgentError


def raster(fmt):
    buf = QBuffer()
    buf.open(QIODevice.OpenModeFlag.WriteOnly)
    image = QImage(8, 8, QImage.Format.Format_RGB32)
    image.fill(0)
    assert image.save(buf, fmt)
    return base64.b64encode(buf.data()).decode()


@pytest.mark.parametrize("model,field,fmt", [("Basic","Front","PNG"), ("Cloze","Back Extra","JPEG")])
def test_attach(service, col, model, field, fmt):
    note = col.new_note(col.models.by_name(model))
    note.fields[0] = "A {{c1::test}}" if model == "Cloze" else "Question"
    col.add_note(note, 1)
    before = [(c.id, c.due, c.queue, c.reps) for c in note.cards()]
    args = dict(note_id=note.id, field=field, expected_html=note[field], image_base64=raster(fmt))
    result = service.dispatch(col, "attach_note_image", args).payload
    assert not result["already_applied"]
    assert service.dispatch(col, "attach_note_image", args).payload["already_applied"]
    after = col.get_note(note.id)
    assert after[field] == note[field] + '<br><img src="' + result["filename"] + '">'
    assert [(c.id, c.due, c.queue, c.reps) for c in after.cards()] == before
    with pytest.raises(AgentError):
        service.update_note_fields(col, [dict(note_id=note.id, fields={field: "new"},
                                             expected_fields={field: after[field]})])
    col.undo()
    assert col.get_note(note.id)[field] == note[field]


def test_reject(service, col):
    note = col.new_note(col.models.by_name("Basic"))
    note["Front"] = "Prompt"
    col.add_note(note, 1)
    for data in ("!", "A"*1600004, "PHN2Zz4=", "iVBORw0KGgo="):
        with pytest.raises(AgentError):
            service.attach_note_image(col, note.id, "Front", "Prompt", data)
    with pytest.raises(AgentError, match="changed"):
        service.attach_note_image(col, note.id, "Front", "stale", raster("PNG"))
    assert col.get_note(note.id)["Front"] == "Prompt"
