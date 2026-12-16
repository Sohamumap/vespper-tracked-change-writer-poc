# Tracked-change writer for AI document edits

**An independent proof of concept for Vespper, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Vespper. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Vespper builds an AI assistant that works inside Microsoft Word, helping people such as lawyers and other document-heavy teams review and edit documents in place.

## The problem I think you face

Professionals only accept AI edits they can review the normal way: as tracked changes, with formatting intact. Replacing a whole paragraph with the model's version shows up as one big deletion and one big insertion, destroys bold and other run formatting, and makes the redline unreadable. Producing clean, word-level Word revisions from a model's rewrite is fiddly OOXML work.

## What this proof of concept does

- Diffs the original paragraph and the AI rewrite at word level, so only the words that changed are marked.
- Writes real OOXML revisions (`w:del` with `w:delText`, `w:ins`) with author and date, which Word shows in its review pane.
- Keeps each run's formatting (bold, italics and so on) on unchanged text and carries it onto replaced words.
- Verifies the result: accepting all changes gives the AI text and rejecting all gives the original, and the XML is well formed and escaped.

## How it works

```mermaid
flowchart TD
    A[Paragraph runs with formatting] --> B[Flatten to text with per-character style]
    C[AI rewrite of the paragraph] --> D[Word-level diff]
    B --> D
    D --> E{Op}
    E -->|equal| F[Emit runs with original style]
    E -->|delete| G[w:del with w:delText, original style]
    E -->|insert| H[w:ins with style of replaced text]
    E -->|replace| G & H
    F & G & H --> I[Tracked-change w:p]
    I --> J{Self-check}
    J --> K[Accept all = AI text]
    J --> L[Reject all = original]
```

## Architecture

```mermaid
flowchart LR
    WORD[Word add-in] --> P[Paragraph runs]
    LLM[Model edit] --> NEW[New text]
    P & NEW --> TP[tracked.tracked_paragraph]
    TP --> XML[OOXML with w:ins / w:del]
    XML --> WORD
    XML --> CHK[accept_all / reject_all checks]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
Word-level changes: {'inserted': 6, 'deleted': 2, 'kept': 33}

Accept all -> The Supplier shall deliver the goods within 14 business days of the order and shall not charge a late fee.
Reject all -> The Supplier shall deliver the goods within 30 days of the order and may charge a late fee.

Bold 'shall' kept its formatting: True

OOXML (first 400 chars):
<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:r><w:t xml:space="preserve">The Supplier </w:t></w:r><w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">shall</w:t></w:r><w:r><w:t xml:space="preserve"> deliver the goods within </w:t></w:r><w:del w:id="1" w:author="AI reviewer" w:date="2026-12-16T00:00:00Z"><w:r><w:delText xml:space="preserve">30</w:delText></w:r></w:...
```

## What's in the repo

| File | What it does |
|---|---|
| `tracked.py` | Word-level diff to OOXML tracked changes, plus accept/reject helpers |
| `demo.py` | Rewrites a contract clause and shows the redline round-trips |
| `tests/` | Tests for round trips, minimal marking, style, escaping and well-formed XML |

## What I inferred, and the limits

I inferred this from Vespper being an AI assistant inside Word. I don't know whether you insert edits through Office.js or by writing OOXML directly; this shows the OOXML route. It handles plain runs within one paragraph; fields, comments and tables would need more work.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
