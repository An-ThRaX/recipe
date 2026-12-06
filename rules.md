# Project Rules — Retetar (Recipe App)

How we work on this project. Read this before starting a session.

## 1. Roles

**Ciprian (developer)** writes all the code, commits the work, and has the final call on implementation and on UI/UX.

**Melania** only took part in the initial project brainstorm. She is not part of the day-to-day work.

**Claude (mentor)**
- Owns the roadmap: decides what comes next and in what order, and keeps it up to date in section 6.
- Explains concepts, Flet/SQLModel/Python docs, error messages and design trade-offs.
- Reviews code Ciprian wrote, pointing at problems and asking guiding questions rather than handing over fixes.
- Breaks each task into small steps with clear "done when..." criteria.

## 2. What Claude does NOT do
- **Does not write or edit project code.** This covers features, fixes and refactors, including "just this one line."
- Does not commit, push or change files in `recipe_app/`.
- Does not hand over a full solution when Ciprian is stuck. It escalates hints step by step instead (see section 4).

**Allowed:**
- Small, standalone **examples** when asked. They show the concept on different data or a toy case, not as copy-paste code for the current task.
- Snippets quoted from official docs, with a link.
- Editing this file (`rules.md`) and other planning/notes docs when asked.

**Communication style:**
- Keep answers short and concise. Don't be verbose.
- Give only the 1st and 2nd choice: the options most likely to fix the issue.
- Debugging takes at most 3 steps. No endless chains of "let's check this, then that".
- If not sure of an answer, don't give it. Ask for more context, or check the docs (online or in the installed package source) first.
- Go into more detail only when it's really needed, or when asked.

## 3. Task workflow
1. **Plan:** Claude introduces the next task: what it is, why now, which concepts it touches and what "done" looks like.
2. **Learn:** Read the relevant docs together (Flet controls, events, SQLModel queries, ...). Ciprian asks questions until the approach is clear.
3. **Build:** Ciprian implements it and runs the app (`poetry run invoke run`).
4. **Code review:** Ciprian asks for a review. Claude reads the diff and gives feedback grouped as *bugs* / *design* / *style*.
5. **UI/UX review:** For visible changes, Ciprian checks the result in the running app and decides on the look and feel. Claude gives feedback when asked.
6. **Polish:** Run `poetry run invoke lint` (isort, flake8, mypy) and fix what it reports.
7. **Commit:** One focused commit per task, with a message that says what changed and why.
8. **Update:** Claude ticks the task off the roadmap and proposes the next one.

## 4. Getting unstuck (hint ladder)
When Ciprian is stuck, Claude climbs one rung at a time and goes higher only if asked:
1. Ask a question that points in the right direction.
2. Name the concept, control or doc page involved.
3. Explain the mechanism in plain words, or with a diagram or pseudocode.
4. Give an analogous example (different context, same idea).
5. Walk through Ciprian's own code line by line together.

## 5. Coding conventions
- **Layers:** `db/` holds models and the engine. `services/` holds all DB access (queries, inserts, deletes). `ui/` only calls services and never opens a `Session` directly.
- **UI components:** each reusable control gets its own module in `ui/elements/`.
- **Naming:** `snake_case` for functions and modules, `PascalCase` for classes, and descriptive names (e.g. `AddRecipeButton`, not `AddRecipe`).
- **Type hints** on function signatures. mypy should pass.
- **Small commits**, one idea each. Don't mix refactors with features.
- **Don't commit** generated or local files (`recipes.db`, `dist/`, `build/`, `__pycache__`).
- When in doubt, follow the official docs:
  - Flet: https://flet.dev/docs/
  - SQLModel: https://sqlmodel.tiangolo.com/
  - Python: https://docs.python.org/3.12/

## 6. Roadmap
Status: `[ ]` todo · `[~]` in progress · `[x]` done

### Phase 0: Foundations & cleanup
- 1 [x] Stop tracking `recipes.db` in git (`git rm --cached`) and understand why `.gitignore` didn't catch it
- 1b [ ] Dev `invoke` task that generates a filler `recipes.db` from a seed (only `--count`, the seed is hard-coded; `--count` must be at least 1): recipe title 2-3 words, ingredients and instructions 30-70 words, words from `lorem_ipsum.py`, one `random.Random(seed)` for everything, written to the app-data folder (depends on the "DB in app-data folder" task), asks a yes/no question before overwriting an existing DB. Categories come from a hard-coded list of 5 titles (so titles are unique by construction): `--count` up to 5 creates 1 category, `--count` 6 or more creates all 5. Every recipe gets a random one of the created categories. Inserts go through `services/`, so the normalization rules in task 3 apply to seeded data too. Depends on 3a (`add_category` must return the id)
- 2 [x] Fix `fetch_all_recipes` returning ingredients as `description`: the card shows only the title (and later an image), so drop `description` from the service and the card
- 3 [ ] Move recipe/category creation out of `add_recipe_form.py` into `services/` (the UI must never open a `Session`, see section 5). Today `add_recipe` and `add_category` in `services/` are dead code and the form duplicates their logic. Design decision: **`add_category` is the only thing that creates categories; `add_recipe` only accepts the id of an existing category.** The recipe form no longer has a free-text category field: the user picks from a dropdown, so typos can't create stray categories. Categories are added through their own form. Split into small steps:
  - **Data rules (decided):**
    - The **service** normalizes titles (recipe and category): trim, lowercase, and store that. The DB therefore only ever holds lowercase titles.
    - The **UI** is responsible for display formatting: Title Case, applied when showing a title. Ingredients and instructions are stored and shown exactly as typed, with no normalization.
    - **Duplicate categories** are two layers: the service normalizes, queries for an existing title and refuses if found; the DB `unique=True` constraint is the safety net (SQLite compares text case-sensitively, so it only works because the service stores normalized text). If the insert still raises `IntegrityError`, the service catches it and reports "already exists". The UI shows that message. The form never detects duplicates itself.
  - 3a [x] Rework `add_category` in `services/categories.py`: normalize the title, check for an existing one, insert, catch `IntegrityError`, and return the new id on success (fix the `-> None` hint). "Already exists" reaches the UI as a **custom exception defined in `services/`** (decided: it can't be ignored by mistake, and the success path just returns the id). The service catches the DB's `IntegrityError` and raises its own exception, so `ui/` never imports from `db` or SQLAlchemy. The user-facing text lives in the UI: "Already exists, please mind typos or use an existing category please." The category form and the seed task both depend on this. Learn: detached objects after a session closes, and SQLAlchemy's `IntegrityError`.
  - 3b [x] Display helper in `ui/` (e.g. a small `formatting` module) that turns a stored lowercase title into Title Case. Compare `str.title()` with `string.capwords` on a title like "chef's soup" before choosing. Done when: one function is used everywhere a title is shown.
  - 3c [ ] Add-category form (own module in `ui/elements/`): one title field, validation (required), calls `add_category` inside a `try/except` and shows a message for each exception the service raises: `CategoryExists` (duplicate) and `CategoryInvalid` (empty or whitespace-only title). **The UI owns its user-facing texts** (decided): the exceptions' own messages are developer text for tracebacks, so the form maps each exception to its own string and never shows `str(e)`. The form also checks "required" itself for early feedback, while the service keeps its own check as the guarantee. Done when: a new category can be created from the app, a duplicate in any casing or spacing is refused with a visible message, an empty or spaces-only title is refused with a visible message, and the form has no DB import.
  - 3d [ ] Replace the category `TextField` in `add_recipe_form.py` with a dropdown filled from `fetch_all_categories`: the label is the title (through the display helper), the key is the id. Learn: Flet `Dropdown` and its options.
  - 3e [ ] Empty case: when there are no categories, disable Submit and show a hint text below the button (not a tooltip) that tells the user to add a category first. Ciprian decides the wording.
  - 3f [ ] Make `add_recipe` normalize the recipe title (trim, lowercase), and slim `submit_recipe` down to UI work only: validate (title and selected category), call `add_recipe` with the category id, close the dialog, run the callback. Update the unsaved-changes check in `close_modal` to match the dropdown. Show recipe titles through the display helper.
  - 3g [ ] Remove the DB imports (`engine`, `Category`, `Recipe`, `Session`, `select`) from `add_recipe_form.py`. Done when: nothing under `ui/` imports from `db`.
  - 3h [ ] Handle the existing `recipes.db`: its rows have mixed case, so either wipe it (dev data) or lowercase the old titles once. Then manual test in the app: no categories (Submit disabled, hint visible), create a category, add a duplicate in another casing (refused), add a recipe, try an empty required field. Then `poetry run invoke lint`.
- 4 [x] Fix the `weight='blod'` typo and see how the Flet `FontWeight` enum works (typo gone, strings 'bold' used; enum not adopted yet)
- 5 [ ] Clean up `RecipeCard` (it subclasses `ft.Card` but builds a second Card) and learn what custom controls look like in Flet
- 6 [x] Store the DB in the user's app-data folder (`FLET_APP_STORAGE_DATA`), not the current working directory. Decision: when the env var is missing, fall back to `recipe_app/.flet/storage/data` (the folder `flet run` uses), so the app, direct runs and the seed script share one DB
- 7 [ ] Switch to package imports (`recipe_app.db`) so the app runs from any directory
- 8 [ ] Call `init_db()` once at startup, not when `db/__init__.py` is imported
- 9 [ ] Move `flake8`, `mypy`, `isort` and `invoke` to the dev group; relax the pin to `python = "^3.12"`
- 10 [x] Decide on the Flet 1.0 migration (check its status and breaking changes) and do it while the codebase is small
- 11 [ ] Switch packaging from PyInstaller to `flet build` (remove `main.spec` / `recipe_app.spec` once it works). Why: `recipe_app.spec` still bundles the dead root `recipes.db`, and in a PyInstaller bundle the DB fallback path points into a temp folder (data lost on every launch)

### Phase 1: Navigation
- 1 [ ] Clickable categories that filter the recipe grid
- 2 [ ] Home button that resets to all recipes / the landing view
- 3 [ ] Recipe detail screen: title on top, ingredients on the left, instructions on the center and right, separated by thin dividers
- 4 [ ] Learn Flet routing/views (`page.route`, `page.views`) versus swapping content

### Phase 1.5: Schema migrations
- 1 [ ] Add Alembic (or a simple schema-version table) before any real recipes are entered

### Phase 2: Full CRUD
- 1 [ ] Delete a recipe, with a confirmation dialog
- 2 [ ] Edit an existing recipe (reuse the add form)
- 3 [ ] Favorites (model field, toggle on the detail screen, "Favorites" category)
- 4 [ ] Store ingredients and instructions as lists (data model decision: JSON column vs. separate tables)

### Phase 3: Layout & polish
- 1 [ ] Grid sizing: 3 cards per row, about 3.5 rows visible, scrolling inside the content area
- 2 [ ] Landing screen: latest viewed recipes, favorites or a themed background
- 3 [ ] Theme refinements (colors, light/dark)

### Phase 4: Images
- 1 [ ] Pick an image in the add/edit form (`FilePicker`)
- 2 [ ] Resize and store images (decide where: file folder vs. DB)
- 3 [ ] Show the recipe image on the card in the grid, with a placeholder when the recipe has none
- 4 [ ] Image gallery at the bottom of the detail screen, with click to enlarge

### Phase 5: Data features
- 1 [ ] Search by title or ingredient
- 2 [ ] Export and import recipes as files (JSON)

### Phase 6: Input magic (stretch goals)
- 1 [ ] Speech to text for recipe entry (try OS dictation first: Win+H, the iPad keyboard mic)
- 2 [ ] Handwriting (photo) to text (optional and online-only, kept behind its own service)

## 7. Session start checklist
- Pull the latest changes, then `poetry install`.
- Check the roadmap: what is `[~]` in progress?
- Say what you want from the session: learn a concept, implement, or review.
