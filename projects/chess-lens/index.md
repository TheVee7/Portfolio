## Chess Lens

AI · Android

Oct 2026 · Open source · GPL-3.0

https://thevee7.github.io/Portfolio/projects/chess-lens/

I built a free Android app that explains chess mistakes for players who struggle with engine scores.

Players can now review a game and read explanations offline without a Gemini key.

### The problem

A chess engine can tell a beginner that a position is worth +1.8. How does that help them spot what they missed? The free tools I tried showed scores, while the explanations I wanted were behind a paywall.

### My role

I designed and built the Android app independently in Flutter.

### What I built

Players import a saved game in PGN format and replay it move by move. Stockfish 16 analyses the game on the phone. The app labels moves from Best to Blunder and shows accuracy scores and a graph of how the position changed.

### What testing revealed

I tested the app with six or seven players. Without a Gemini API key, players could see the engine analysis but missed the explanations that made it useful.

### Key decisions

I added rules that explain mistakes offline. Players who opt into deeper coaching supply their own key and send game data to Gemini.

I let players choose how many seconds to spend analysing each move. That’s a choice a beginner can make without knowing what engine search depth means.

I left puzzles, game history and iOS out of the first release to finish the review experience.

### Outcome

I released version one as a free, open-source Android app. A player can review a whole game and read basic explanations offline. Bundling Stockfish’s neural network brought the app to about 140 MB.

### What I learned

The most useful test was trying the app without a key. It showed me exactly which part of the experience had to work without AI.

Chess Lens website — https://thevee7.github.io/Chess-lens/

Try the sample review — https://thevee7.github.io/Chess-lens/#review

Download for Android (arm64 APK) — https://github.com/TheVee7/Chess-lens/releases/download/0.1.0/ChessLens-arm64-v8a-release.apk

Demo video — https://youtu.be/hi1pc6OsTMk

GitHub — https://github.com/TheVee7/Chess-lens

Skills · Flutter, Stockfish 16, Offline engine analysis, Gemini API, GPL-3.0

Screenshot of the Chess Lens website. https://thevee7.github.io/Portfolio/assets/images/projects/chess-lens/chess-lens-website.png

Screenshot of the interactive review on the Chess Lens website. https://thevee7.github.io/Portfolio/assets/images/projects/chess-lens/chess-lens-move.png
