# CSE472s: Artificial Intelligence
## Fall 2026 | Term Project: Quoridor with Classical AI

| | |
|---|---|
| **Final deadline** | Thursday, 24 December 2026, 11:59 PM (Cairo time) |
| **Team size** | 4 to 5 students |
| **Submission** | One report PDF per team on the course LMS, with the repository link and the demo video link |
| **Oral discussion** | None. Grading is from the report, the repository and the video |

---

## 1. Project Overview

You will build a complete two-player implementation of the board game Quoridor, with a graphical interface and a computer opponent built on classical search. This term the project is about the AI: your computer player must use **minimax, alpha-beta pruning and iterative deepening**, a **hand-designed evaluation function**, and you must measure it with experiments that you report. All teams build the same game with the same standard rules (Section 2).

---

## 2. Game Rules

- **Board:** 9x9 square grid.
- **Players:** you implement the 2-player game. Each pawn starts at the center of its own base line.
- **Walls:** each player has 10 walls.
- **Objective:** be the first to move your pawn to any square on the opposite base line.
- **Turn:** a player must either move the pawn or place one wall.
- **Pawn movement:** one square orthogonally, not diagonally. A pawn cannot move through walls or through the opponent pawn.
- **Jumping:** if the pawns are adjacent, you may jump over the opponent pawn when no wall blocks the jump. If a wall (or the board edge) blocks the straight jump, you may move diagonally around the opponent pawn.
- **Walls:** a wall is two squares long and lies on the edges between squares. Walls cannot overlap or cross other walls, and cannot be moved once placed.
- **Path rule:** a wall may never completely block any player from reaching the goal. A valid path must always exist for both players. You must check this with a path-finding algorithm (BFS or A*).

---

## 3. Requirements

### 3.1 Game implementation

- The full ruleset of Section 2.
- Game modes: Human vs Human (same computer) and Human vs Computer.
- A path-finding algorithm that enforces the path rule for wall placement.

### 3.2 User interface (GUI)

- Clear display of the board, pawns and walls.
- Intuitive controls for moving the pawn and placing walls.
- Turn indicator and the number of walls left for each player.
- Valid move highlighting, and prevention of illegal moves and illegal walls.
- Game messages: whose turn, invalid move, winner announcement.
- Game reset.
- Any language and GUI framework is allowed (for example Python with Pygame, Tkinter or PyQt; Java with JavaFX or Swing; JavaScript with HTML5 Canvas; C++ with SFML or Qt).

### 3.3 Required AI: three levels

| Level | Required algorithm |
|---|---|
| Easy | Random legal move, or greedy move that follows the shortest path to the goal. |
| Medium | Minimax with a fixed search depth (at least depth 3), using your evaluation function. |
| Hard | Minimax with alpha-beta pruning and iterative deepening, with a time limit of 2 seconds per move. Move ordering is strongly recommended. |

The user must be able to choose the level in Human vs Computer mode. The Hard AI must always return a legal move inside the time limit.

### 3.4 Evaluation function

Design your own evaluation function. A typical starting point is the difference between the two players' shortest path lengths, combined with walls left and other features you justify (for example mobility or distance after a jump). In the report explain each feature, why you included it, and how you chose its weight. Show at least one example where changing a weight changes the AI's decision.

### 3.5 Experiments and strength (in the report)

- **Win rates:** Easy vs Medium, Easy vs Hard and Medium vs Hard, at least 50 games each, with sides alternating. Show a table and a chart.
- **Strength targets:** over at least 50 games with sides alternating, the Hard AI should beat the Random AI in at least 90% of games and the Greedy AI in at least 70% of games. Report the real numbers even if you miss a target.
- **Pruning:** average number of nodes searched per move with and without alpha-beta at the same depth, on at least 20 positions. Show a table or chart and discuss the savings.
- **Iterative deepening:** average depth reached by the Hard AI within the time limit.
- A short discussion of the results: what surprised you, and what you would improve.

### 3.6 Documentation

- **README.md** in the repository: game description, screenshots, installation and run instructions, controls, and the link to the demo video.
- **Project report** (PDF, 6 to 10 pages) containing:
  - design and architecture;
  - implementation challenges and solutions;
  - explanation of each AI level;
  - the evaluation function and its weights (3.4);
  - the experiments and strength results (3.5);
  - assumptions;
  - references.

### 3.7 Demo video

3 to 5 minutes, uploaded to YouTube, Google Drive or similar, showing:

- game setup and UI overview,
- Human vs Human play,
- Human vs Computer play at each AI level.

Put the link in the report and in the README.

---

## 4. Technical Requirements

- **Version control:** a GitHub repository with regular, meaningful commits from all members, and a suitable `.gitignore`.
- **Code quality:** readable code with comments; separate game logic, UI and AI; avoid duplication.
- **Originality:** code from other teams, public Quoridor repositories or AI-generated code that you do not understand is not acceptable unless it is cited, and then it earns no marks for that part. Every member must be able to explain any part of the code.
- **Similarity check:** submissions may be checked with software tools for similarity with other teams and with public projects.

---

## 5. Bonus (+10%)

Choose one or more (marks are proportional to quantity and quality).

- Game state saving and loading.
- Undo and redo.
- 4-player mode.
- Custom board sizes and wall counts, selectable in the GUI.
- AI innovation: Monte Carlo tree search, transposition table, opening book, or an improved move ordering, compared against plain alpha-beta in your experiments.

---

## 6. Deliverables and Submission

- Repository link (source code, assets and README).
- Project report (PDF, 6 to 10 pages) containing the repository link and the demo video link.
- Demo video link, also in the README.

---

## 7. Grading (100% + 10% bonus)

| Component | % | Description |
|---|---|---|
| Game implementation | 25 | Correctness and completeness of the rules, including the path rule. |
| User interface | 15 | Usability, clarity and visual appeal of the GUI. |
| AI implementation | 35 | Easy, Medium and Hard algorithms (15). Evaluation function and strength targets (10). Experiments and their analysis (10). |
| Documentation | 15 | README, report, and demo video. |
| Code quality and repository | 10 | Organization, readability, maintainability, commit history. |
| Bonus | +10 | Bonus features, proportional to quantity and quality. |

---

## 8. Helpful Resources

- Official Quoridor rules and the BoardGameGeek page for Quoridor.
- Tutorials on path-finding (BFS, A*), game trees, and minimax with alpha-beta pruning.
- GUI documentation for your chosen language (Pygame, Tkinter, PyQt, JavaFX, Swing, HTML5 Canvas, SFML, Qt).
- Git and GitHub tutorials.

Submit one report per team, by one member only, on the course LMS.
The team's member names and IDs must appear on the top page of the submitted report.

**Final deadline: Thursday, 24 December 2026, 11:59 PM.**
