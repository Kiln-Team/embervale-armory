# Contributing

## No secrets, no personal data, no game files

This repository may be public one day, with its whole history. What is committed once stays in it, so none of this may go in, not even for one commit:

- **secrets**: passwords, tokens, keys, webhook addresses
- **personal data**: real names, e-mail addresses, the user name of your PC, absolute paths, names of servers, worlds, characters and saves; also inside pictures, project files and built files
- **files from the game** or made from it: exports, models, skeletons, animations, textures, icons. The README says which ones you need and how to export your own

Built files, models and pictures do not belong here either; the only exception are the moving pictures of the mod's page in `docs/media`. Paths outside the repository come from `gear_paths.py` and `settings.sh`.

`check_repo.py` looks for all this. Switch its hook on once in every clone, then every push is checked first:

```
git config core.hooksPath hooks
```

By hand: `python check_repo.py`. It prints file and line, and ends with 1 if it finds something. GitHub runs it again on every push and pull request.

Put words that only you know to be private (your name, your server) into a file called `.private-words`, one a line. Git ignores it and the check refuses it if it is ever added.

If the check finds something in a commit you have not pushed, take it out of that commit (amend or rebase); a second commit that deletes it is not enough. If a secret was pushed, replace the secret itself first.

Commits are made as `matenm` with the GitHub noreply address. The check refuses every other author and committer; a new contributor's noreply address has to be added to it first.
Merge on your PC, not with the button on GitHub: that makes a commit in GitHub's name, which the check refuses too.

## Changes

- GUIDs are fixed for ever, see the README.
- `python -m py_compile` for a changed script, `dotnet run -c Release` in `effects/tests` for the C# part.
- `sets/sets_v1/sets_v1.json` and `sets_v1_content.lua` are written by `gen_pack.py`: change the tables, not these.
