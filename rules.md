# Project Rules — Retetar (Recipe App)

How we work on this project. Read this before starting a session.

## 1. Roles

**Ciprian (developer)** writes all the code, makes the technical decisions, and commits the work.

**Melania (brainstorming & UI/UX review)** proposes features and reviews the look and feel of the UI, and has the final say on UX.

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
5. **UI/UX review:** For visible changes, Melania checks the result and gives feedback.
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
- 1b [ ] Dev `invoke` task that generates a filler `recipes.db` from a seed (only `--count`, the seed is hard-coded): title 2-3 words, ingredients and instructions 30-70 words, words from `lorem_ipsum.py`, categories = 3/4 of the recipe count (may stay empty), one `random.Random(seed)` for everything, written to the app-data folder (depends on the "DB in app-data folder" task), asks a yes/no question before overwriting an existing DB. Depends on 3b (`add_category` must return the id). Open question: category titles are unique but `lorem_ipsum.py` has only 64 distinct words, so decide how to guarantee unique titles for 3/4 x N categories
- 2 [x] Fix `fetch_all_recipes` returning ingredients as `description`: the card shows only the title (and later an image), so drop `description` from the service and the card
- 3 [ ] Move recipe/category creation out of `add_recipe_form.py` into `services/` (the UI must never open a `Session`, see section 5). Today `add_recipe` and `add_category` in `services/` are dead code and the form duplicates their logic. Split into small steps:
  - 3a [ ] Design the service API on paper first: the form has a category *name*, not an id. Decide the signature of `add_recipe` (name or id?) and whether `categories.py` gets a find-or-create function. Done when: you can say in one sentence who is responsible for "create the category if missing".
  - 3b [ ] Fix `add_category`: `return session.get` returns a method, not data, and sits outside the `with`. Decide what it should return (the id? the title?) and fix the `-> None` hint to match. Learn: detached objects after a session closes.
  - 3c [ ] Implement find-or-create for categories in `services/categories.py`. Done when: calling it twice with the same title gives one row.
  - 3d [ ] Make `add_recipe` in `services/recipes.py` use it, in one session/commit if possible (learn why: if the recipe insert fails, should the new category stay?).
  - 3e [ ] Slim `submit_recipe` down to UI work only: validate, call the service, close the dialog, run the callback.
  - 3f [ ] Remove the DB imports (`engine`, `Category`, `Recipe`, `Session`, `select`) from `add_recipe_form.py`. Done when: nothing under `ui/` imports from `db`.
  - 3g [ ] Manual test in the app: new recipe with a new category, with an existing category, with an empty required field. Then `poetry run invoke lint`.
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
