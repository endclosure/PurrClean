# PurrClean

PurrClean is a small command line cleaner for Linux. It finds temporary files and removes them. It does not touch your documents, photos or code.

## What it cleans

| Key | Name | Path | Default age |
| --- | --- | --- | --- |
| `temp` | Temporary files | `/tmp`, `/var/tmp` | 7 days |
| `cache` | User cache | `~/.cache` | 7 days |
| `trash` | Trash | `~/.local/share/Trash` | all files |
| `packages` | Package cache | apt, pacman, dnf, zypp | 7 days |

## Requirements

- Linux
- Python 3.8 or newer

PurrClean uses only the Python standard library. You do not need `pip`.

## Install

```bash
git clone https://github.com/<your-user>/PurrClean.git
cd PurrClean
chmod +x main.py
mkdir -p ~/.local/bin
ln -s "$PWD/main.py" ~/.local/bin/purrclean
```

Check that `~/.local/bin` is in your `PATH`:

```bash
echo $PATH | grep -q "$HOME/.local/bin" && echo ok
```

If the output is empty, add this line to `~/.bashrc` or `~/.zshrc`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

You can also run it without a link:

```bash
python3 main.py --help
```

## Use

PurrClean shows what it would delete. It deletes only after you confirm.

```bash
purrclean                     # show the list and the size
purrclean --clean             # show the list, ask, then delete
purrclean --clean --yes       # delete without a question
purrclean --older-than 30     # only files older than 30 days
purrclean --only temp,trash   # clean selected categories
purrclean --skip cache        # clean all except one category
purrclean --list              # show the categories
```

`/tmp`, `/var/tmp` and the package cache can belong to other users. Use `sudo purrclean --clean` to clean them too.

## Safety

- It deletes files only inside the paths in the table above.
- It never follows a symbolic link to a directory.
- Files newer than the age limit stay.
- Trash is cleaned completely, so check your trash first if you need it.

## Uninstall

```bash
rm ~/.local/bin/purrclean
rm -rf ~/PurrClean
```

## Upload to Git as PurrClean

1. Make an empty repository on GitHub with the name `PurrClean`. Do not add a README, a license or a `.gitignore`.
2. In the project folder, run:

```bash
git init
git add .
git commit -m "Initial commit: PurrClean"
git branch -M main
git remote add origin git@github.com:<your-user>/PurrClean.git
git push -u origin main
```

Use the HTTPS URL if you do not use SSH keys:

```bash
git remote add origin https://github.com/<your-user>/PurrClean.git
```

If you have the GitHub CLI, you can do steps 1 and 2 at once:

```bash
gh repo create PurrClean --public --source . --push
```

## License

MIT
