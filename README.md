# anki-agent

Turn study notes into Anki cards with Codex or Claude Code. A local MCP server lets your agent create, edit, and organize cards while Anki runs in the background.

## Changelog

| Version | Feature | What changed |
| :--- | :--- | :--- |
| **0.6.1** | Unbury cards | Use `unbury_cards` with 1–500 exact card IDs to restore manual or sibling burials. Suspended cards stay suspended. Supports Anki Undo. |
| **0.6.0** | Restore suspended cards | Use `unsuspend_cards` with 1–500 exact card IDs from `search_notes`. Active and buried cards stay unchanged. Supports Anki Undo. Upgrade both the add-on and MCP server. |
| [**0.5.0**](https://github.com/maibrandon/anki-agent/pull/6) | Image attachments | Add diagrams and photos to existing notes without losing review history. |
| [**0.4.2**](https://github.com/maibrandon/anki-agent/pull/5) | Card suspension | Pause selected cards and keep their review history. |
| [**0.4.1**](https://github.com/maibrandon/anki-agent/pull/3) | Cloze editing | Rewrite prompts in place while preserving cloze numbers. |
| [**0.4.0**](https://github.com/maibrandon/anki-agent/commit/07e72f1) | Note editing | Update fields in batches with checks for conflicting edits. |

<details>
<summary><strong>Earlier versions</strong> · Deck organization, recovery, and the local bridge</summary>

- [**0.3.0**](https://github.com/maibrandon/anki-agent/commit/3d3641b) · Rename or reorganize decks and move selected cards without resetting scheduling.
- [**0.2.0**](https://github.com/maibrandon/anki-agent/commit/b117fe9) · Preview deletions, confirm them inside Anki, and create a recovery backup before removal.
- [**0.1.0**](https://github.com/maibrandon/anki-agent/commit/935a650) · Connect through an authenticated local bridge, search notes, and preview and create batches of Basic and Cloze notes.

</details>
