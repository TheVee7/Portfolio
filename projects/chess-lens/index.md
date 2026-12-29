---
title: "Chess Lens — AI Chess Game Analyser"
slug: "chess-lens"
category: "Solo build · Flutter, Stockfish, Gemini"
year: "v1 live"
status: "Open source · GPL-3.0"
canonical_url: "https://thevee7.github.io/Portfolio/projects/chess-lens/"
markdown_url: "https://thevee7.github.io/Portfolio/projects/chess-lens/index.md"
last_updated: "2026-12-27"
skills: ["Flutter", "Stockfish 16", "Offline engine analysis", "Gemini API", "GPL-3.0"]
---

# Chess Lens — AI Chess Game Analyser

> I lost 10 games in a row, so I built an app that explains why.

[Home](https://thevee7.github.io/Portfolio/index.md) / [Projects](https://thevee7.github.io/Portfolio/projects/index.md) / Chess Lens · [HTML version](https://thevee7.github.io/Portfolio/projects/chess-lens/)

**Status:** Solo build · Flutter, Stockfish, Gemini · v1 live · Open source · GPL-3.0

## Problem

I lost 10 games, and the useful review was paywalled. Free tools I tried had weak interfaces and mostly showed numbers like +1.8 — what happened, not why.

## My role

Solo build (Flutter, Stockfish, Gemini · Open source · GPL-3.0).

## What I did

- Built moves labelled Best to Blunder, accuracy scores, evaluation graph, plain-English explanations, PGN import and replay.
- Tested with 6-7 testers: without a Gemini key the app showed nothing useful, so I added rule-based explanations. A key adds deeper coaching.

## Result

- v1 live (open source, GPL-3.0). About 140 MB.

## Full detail

- Solo build · Flutter, Stockfish, Gemini · Open source · GPL-3.0 · v1 live.
- Numbers: 6-7 testers · about 140 MB (large because Stockfish's neural network is bundled).
- The trigger: I lost 10 games, and the useful review was paywalled.
- Who it's for: beginners below about 1,000 rating, like me.
- The gap: free tools I tried had weak interfaces and mostly showed numbers like +1.8. That tells you what happened, not why.
- What I built: moves labelled Best to Blunder, accuracy scores, evaluation graph, plain-English explanations, PGN import and replay.
- Technical engine: Stockfish 16 offline engine analysis runs on the phone, with no server for me to run.
- Call: Stockfish calculates; AI only explains, so advice stays grounded.
- Call: Analysis runs on the phone, with no server for me to run.
- Call: Time per move instead of depth — easier to understand, and faster to control.
- Call: Users bring their own Gemini key, so the app stays free.
- What users changed: without a key the app showed nothing useful, so I added rule-based explanations. A key adds deeper coaching.
- What I gave up: game history, puzzles and iOS, to ship v1. The app is large because Stockfish's neural network is bundled.
- What I learned: an optional feature shouldn't break the core experience when it's missing.
- Next: fixing rough edges over the next one or two releases.
- Data note: engine analysis is offline on the phone, but AI coaching calls the Gemini API (game data is sent to Gemini when using AI coaching).

## Skills

Flutter, Stockfish 16, Offline engine analysis, Gemini API, GPL-3.0

## Links

- [Try ChessLens](https://thevee7.github.io/Chess-lens/)
- [Download for Android (arm64 APK)](https://github.com/TheVee7/Chess-lens/releases/download/0.1.0/ChessLens-arm64-v8a-release.apk)
- [Demo video](https://youtu.be/hi1pc6OsTMk)
- [GitHub](https://github.com/TheVee7/Chess-lens)

## Media

- (illustration) Chess Lens brand icon (not an in-app screenshot). — https://thevee7.github.io/Portfolio/assets/images/projects/chess-lens/chess-lens-icon.jpg
