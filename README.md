# Dotfiles

My personal dotfiles, managed with chezmoi on an Omarchy Dell and a MacBook.
Native package managers install and upgrade global tools and applications;
Nix supplies project dependencies.

| Machine | Shell | Global packages | Appearance |
| --- | --- | --- | --- |
| Omarchy Dell | Bash | Omarchy/Arch, with selected AUR packages | Omarchy controls desktop, terminal, Neovim, and theme |
| Personal MacBook | Zsh | Homebrew formulae/casks and Mac App Store | Ghostty uses the shared Dracula palette |

Both machines share shell aliases, Git preferences, Herdr configuration, and
minidev integration. `~/Work` is the session root; repositories live under
`~/src/github.com/<owner>/<repo>`.

## Setup

Install chezmoi using the machine's package manager (`omarchy pkg add chezmoi`
on Omarchy or `brew install chezmoi` on the Mac), then clone this repository:

```bash
git clone https://github.com/georgef-dev/dotfiles.git ~/src/github.com/georgef-dev/dotfiles
cd ~/src/github.com/georgef-dev/dotfiles
chezmoi --source "$PWD" init
chezmoi diff
chezmoi apply --dry-run --verbose
chezmoi apply
```

Choose `omarchy` or `personal-mac`, preserve the machine's Git identity, and
inspect existing configuration before applying on a new machine. Local identity
and signing settings stay in `~/.config/chezmoi/chezmoi.toml`, outside Git.
See [Using chezmoi](docs/using-chezmoi.md) for prerequisites, ownership, minidev
setup, backups, and recovery.

## Daily use

```bash
chezmoi diff                         # preview changes
chezmoi apply                        # apply this checkout
chezmoi verify --exclude scripts     # verify managed files
chezmoi update                       # pull and apply the checkout's current branch
```

Edit the source, commit and push it, then update the other machine. Open a new
terminal after shell changes. Synchronization is deliberate, not automatic.

- [Package inventory](chezmoi/.chezmoidata/packages.yaml): native package names,
  Homebrew casks/taps, and reviewed AUR selections.
- [Mac App Store inventory](chezmoi/.chezmoidata/mas-apps.yaml): selected store apps.
- [Shared preferences](chezmoi/.chezmoidata/preferences.yaml): aliases, editor,
  and portable color palette.
- [Package decisions](docs/package-cleanup.md): what stays and what was dropped.

Normal upgrades belong to the native package manager. Omarchy applies only install
missing packages; Homebrew applies may upgrade outdated formulae. Removing an
inventory entry does not uninstall software. Review AUR recipe changes on upgrades.

## Themes and terminals

The Dell follows the theme selected in Omarchy. Chezmoi leaves it alone by
default, and Herdr uses the terminal palette. Shared-theme application is an
explicit per-machine opt-in; generated Omarchy theme files stay Omarchy-owned.
The Mac's Ghostty configuration reads the shared palette. See the
[theme settings](docs/using-chezmoi.md#shared-preferences-and-themes).

The Dell keeps Omarchy's Neovim configuration. The Mac deploys the personal
editor configuration through chezmoi. `nvim/` stays as the Stow source for the
VM, so edit both copies.

## Project dependencies

Keep language runtimes project-scoped through Nix and direnv. Native Python and
Ruby remain tool dependencies for Herdr helpers and minidev.

```bash
cd ~/src/github.com/georgef-dev/dotfiles
nix develop .#default
```

For a project, put the relevant shell reference in its `.envrc`, then run
`direnv allow`:

```bash
use flake "$HOME/src/github.com/georgef-dev/dotfiles#node"
```

Available shells: `default` (Python/Node/Go), `node`, `python`, `ruby`, and `rust`.
Nix installation and daemon setup are described in the
[usage guide](docs/using-chezmoi.md#project-dependencies).

## Commit signing and secrets

Git uses per-machine SSH signing keys. Private keys, credentials, and application
runtime state stay outside Git. Register the machine's existing public key for
both authentication and signing:

```bash
gh ssh-key add ~/.ssh/id_ed25519.pub --type authentication
gh ssh-key add ~/.ssh/id_ed25519.pub --type signing
./helpers/allowed-signers
```

`helpers/allowed-signers` maintains local verification identities. GitHub verifies
signatures separately using the registered signing key; a locally signed commit
can still appear unverified there until that key is registered.

## Other hosts and legacy configuration

The development VM and Shopify work Mac have not adopted this chezmoi setup;
their profiles remain guarded. The VM and infra-nuc retain the existing
Home Manager/Stow configuration. Legacy files and helpers remain for those hosts;
they are not the normal workflow on either migrated personal machine.

See [legacy Home Manager usage](docs/using-nix-home-manager.md) before working on
those hosts. Keep Nix project shells when changing global package ownership.

## The GPG key — REVOKED

`020388768FEBD380` is **compromised and revoked**. Its unencrypted private key
(`secret-key.asc`, no passphrase) was tracked in this public repository from
commit `b970fe1` in 2022 until it was removed. Anyone who cloned the repo in
that window holds a fully usable copy.

Do not use this key. Do not re-import it. Commits it signed should be treated
as unverifiable regardless of what GitHub displays — once the revocation
certificate propagates, GitHub marks them unverified anyway.

Commit signing is now per-machine SSH keys (see above), which is the reason
this key has no remaining job. Nothing in `nix/` references it.

SEE: https://docs.github.com/en/authentication/managing-commit-signature-verification
