# MATH 1410 study site

A static study site that lines up the Fall 2026 MATH 1410 Canvas course (exported Oct 29, 2026) with Kat's TA notes, week by week.

Student-made. Not run by or affiliated with Penn, the Math Department or Canvas. Course material belongs to the MATH 1410 instructors, and the notes belong to Kat.

## What is where

| Folder | Contents |
| --- | --- |
| `index.html`, `weeks/` | Home page and one page per week, Canvas on the left and Kat on the right |
| `practice.html`, `final-review.html` | Exam prep pages |
| `canvas/` | Canvas-only pages: modules, watching guides, study guides, syllabus, announcements |
| `kat/` | Kat-only pages |
| `files/canvas/` | Files from Canvas, by week |
| `files/kat/` | Kat's notebook, recitations, office hours, final review and extras |
| `tools/` | The content list and the script that builds the pages |

File names start with the **Canvas** week (`W05-...`). Kat's course started at Week 0, so her "Week 4" is Canvas Week 5.

## Putting it online

1. Create an empty repository on GitHub, for example `math1410`.
2. In this folder, run:

   ```
   git init -b main
   git config http.postBuffer 524288000
   git add .
   git commit -m "MATH 1410 study site"
   git remote add origin https://github.com/YOUR-USERNAME/math1410.git
   git push -u origin main
   ```

3. On GitHub, open **Settings > Pages**. Under **Build and deployment**, choose **Deploy from a branch**, then `main` and `/ (root)`, and save.
4. The site appears at `https://YOUR-USERNAME.github.io/math1410/` after a few minutes.

On a free account the repository must be public for Pages to work. A Pages site is public to the whole internet even when its repository is private.

To use the site without publishing it, download this folder and open `index.html`. Everything works that way except the zip buttons and possibly the embedded videos, which have a YouTube link under each one.

## Adding a file later

1. Put the file in the matching folder, for example `files/canvas/week-10/W10-canvas-quiz-10-solutions.pdf`.
2. Add an entry to the `items` list in `tools/course.json`:

   ```json
   {"id": "quiz-10-solutions", "src": "canvas", "kind": "solutions", "group": "quiz", "weeks": [10],
    "title": "Quiz 10 solutions", "file": "files/canvas/week-10/W10-canvas-quiz-10-solutions.pdf"}
   ```

3. Run `python3 tools/build.py` (no packages needed), then commit and push.

`src` is `canvas` or `kat`. For quiz material, `group` is `quiz` and `kind` is `practice`, `worked` or `solutions`. For Kat's class notes, `group` is `class` and `kind` is `recitation`, `oh`, `lecture` or `extra`.

## Left out on purpose

- **The textbook.** The three Calculus BLUE PDFs and the Markdown guide are marked "All rights reserved", and the PDFs are over GitHub's 100 MB file limit. Students can get them from the Resources module on Canvas.
- **PrepQuiz and practice bank questions.** They were not in the Canvas export. The site links to them on Canvas.
- Staff email addresses, expired study hall flyers, old grade charts, a research consent form, and the raw Canvas data dump.

## Credits

Math is set with [KaTeX](https://katex.org) (MIT). The typeface is Lato (SIL Open Font License).
