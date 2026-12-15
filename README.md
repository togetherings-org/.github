# .github

The togetherings-org organization's shared files:

- **`profile/README.md`**: the organization's profile page on GitHub. Its introduction and "Plans and ideas" are
  written by hand. The **Lessons, Games, Tools, and Make your own** lists between the two `lists:` markers are
  written by `tools/make_profile.py` from the website's catalogue (https://faya.togetherings.org/catalogue.json),
  so the page always says what the website says. Never edit them by hand: change the game (its manifest's
  `catalogue` section) or the website's `catalogue.json`, and the lists follow.
- **`.github/ISSUE_TEMPLATE/`**: the issue forms every repository uses unless it has its own (report a problem,
  suggest an idea, offer a translation, ask a question).

## How the lists stay up to date

When the website is built and published, its GitHub Pages workflow tells this repository ("site-built"). The
**Profile lists** workflow (`.github/workflows/profile.yml`) then writes the lists and, when they changed, opens a
pull request (or updates the open one) for the owner to merge. It can also be run from the Actions tab. It uses the
organization's "Togetherings plans" GitHub App, which needs Contents and Pull requests: read and write.

```sh
python tools/make_profile.py                         # write the lists from the website's catalogue
python tools/make_profile.py --check                 # only say whether they're up to date
python -m unittest discover -s tests                 # the tests
```
