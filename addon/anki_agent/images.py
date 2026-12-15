"""Append a raster image without accepting arbitrary HTML or file paths."""
import base64
import hashlib

from .errors import AgentError


def validate_image(encoded):
    from PyQt6.QtCore import QBuffer, QIODevice
    from PyQt6.QtGui import QImageReader

    if not isinstance(encoded, str) or not 0 < len(encoded) <= 1_600_000:
        raise AgentError("invalid_image", "Supply up to 1,200,000 bytes as base64.")
    try:
        data = base64.b64decode(encoded, validate=True)
    except ValueError:
        raise AgentError("invalid_image", "Invalid base64.") from None
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        ext = "jpg"
    else:
        raise AgentError("invalid_image", "Use PNG or JPEG only.")
    buf = QBuffer()
    buf.setData(data)
    buf.open(QIODevice.OpenModeFlag.ReadOnly)
    reader = QImageReader(buf, b"png" if ext == "png" else b"jpeg")
    reader.setAutoDetectImageFormat(False)
    size = reader.size()
    if (size.isEmpty() or size.width() * size.height() > 12_000_000
            or reader.read().isNull()):
        raise AgentError("invalid_image", "Invalid image or more than 12 megapixels.")
    return data, ext


def attach(col, note_id, field, expected_html, image_base64):
    if type(note_id) is not int or note_id <= 0:
        raise AgentError("invalid_note", "A positive note ID is required.")
    if not isinstance(field, str) or not isinstance(expected_html, str):
        raise AgentError("invalid_fields", "Supply the field and exact existing HTML.")
    try:
        note = col.get_note(note_id)
    except Exception:
        raise AgentError("note_not_found", "Note no longer exists.") from None
    if field not in note or note.note_type()["name"] not in ("Basic", "Cloze"):
        raise AgentError("invalid_fields", "Select a Basic or Cloze field.")
    data, ext = validate_image(image_base64)
    name = "ankiagent-" + hashlib.sha256(data).hexdigest() + "." + ext
    tag = f'<br><img src="{name}">'
    current = note[field]
    if current not in (expected_html, expected_html + tag):
        raise AgentError("note_changed", "Field changed since inspection.")
    if not current and field == note.note_type()["flds"][0]["name"]:
        raise AgentError("invalid_fields", "Cannot populate an empty prompt.")
    stored = col.media.write_data(name, data)
    if stored != name:
        raise AgentError("media_conflict", "Unexpected media filename. Note unchanged.")
    changes = None
    if tag not in current:
        note[field] = current + tag
        changes = col.update_notes([note])
    return changes, {"note_id": note_id, "field": field, "filename": name,
                     "already_applied": changes is None}
