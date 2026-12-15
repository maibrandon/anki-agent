# anki-agent

I want to turn my study notes into Anki cards with Codex or Claude Code, without having an agent click through Anki every time.

This project gives AI agents a simple way to work with Anki through MCP (Model Context Protocol). Anki stays open in the background, while a local add-on and MCP server let the agent work with the collection through Anki's own API.

The add-on checks the connection, lists and creates decks, lists note types, searches notes, and previews and creates Basic and Cloze notes in batches. It also previews and deletes cards or decks, but only after you click Yes in Anki. A recovery backup must finish before anything is deleted. The connection is local and authenticated. Decks can be renamed or moved in the hierarchy, and selected cards can move between normal decks while keeping their IDs and scheduling.

The MVP has been tested with Anki 25.9.2 in a disposable profile, including a real MCP client. Preview shows proposed note content; it does not render card templates. Use the image tool after creation to attach figures.

## Default study prompt

The [`study_prompts` folder](study_prompts/) includes a [default prompt for turning course material into Anki Cloze cards](study_prompts/course-material-to-anki-cloze.md). Fill in the deck, topic, assessment scope, and sources before using it with your agent.

[Setup for Codex and Claude Code](docs/setup.md) · [Deck organization](docs/deck-organization.md) · [Deletion and backups](docs/deletion-and-backups.md) · [Local text example](examples/from_text.py) · [Architecture](docs/architecture.md) · [Testing and packaging](docs/development.md)

Licensed under [AGPL-3.0-or-later](LICENSE). No public release or AnkiWeb upload yet.

An independent project, not affiliated with Anki, OpenAI, or Anthropic.

## Suspending cards

Use `search_notes` to resolve the exact card IDs, then call `suspend_cards` with those IDs. Suspended cards leave the review queue and retain their notes and review history. The operation is undoable in Anki, and repeating it skips cards already suspended. Verify the result with `is:suspended` in a search. Update both the add-on and MCP server to 0.4.2 to use this operation. Avoid accessibility automation in Anki Browse, which can crash on macOS.

## Editing existing note fields

`update_note_fields` edits 1-100 existing notes in place after user authorization. Inspect the current note IDs and HTML fields with `search_notes`, then supply plain-text replacements and matching `expected_fields` containing the exact current HTML. You can edit non-first fields and rewrite Cloze prompts while preserving their existing cloze deletion numbers. Other first fields are protected. Changes use a single undoable Anki transaction; note/card IDs, tags, decks, and scheduling are preserved. Stale fields abort the entire batch. Identical retries are safe. Restart Anki after installing an upgraded add-on, with the user’s approval.

## Attaching diagrams and photos

Install both components at 0.5.0 or later. After creating or searching a note, call
`attach_note_image(note_id, field, expected_html, image_base64)`. Pass the exact HTML
from `search_notes` and raw base64 of one PNG or JPEG (up to 1,200,000 bytes and
12 megapixels). No data URI, URL or local path is accepted. Use Front or Back on
Basic and Text or Back Extra on Cloze. This affects every card sharing the field.

Anki stores the image under a content hash and appends an image tag below the
existing content. Repeat identical arguments after a timeout. Changed fields are
rejected. Undo restores the field. An unreferenced file may remain after undo or
an interrupted write. Review it with Anki's Check Media feature. Plain text edits
of fields containing attached images are blocked to avoid losing the image.
