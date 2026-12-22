# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Personal dotfiles: the Omarchy Dell and personal MacBook use chezmoi and native
global packages, with Nix retained for project dependencies. Read the README,
`docs/using-chezmoi.md`, and `docs/package-cleanup.md` for the current setup. Home Manager/Stow files remain for legacy hosts; read
`docs/using-nix-home-manager.md` before non-trivial legacy Nix changes.

## Chezmoi setup (Omarchy Dell and personal MacBook)

The personal machines use native global packages and chezmoi-managed configuration,
retaining Nix for project dependencies. Read `docs/using-chezmoi.md` and
`docs/package-cleanup.md` before changing this setup.
`.chezmoiroot` selects `chezmoi/`. The `omarchy` profile is ready to apply in
full; `personal-mac` owns packages, Zsh/shared preferences, the p10k prompt,
Git, Herdr, Neovim, Ghostty, `~/.local/bin`, and `Work/AGENTS.md`. Home Manager
is uninstalled on the Mac; Nix remains there for project devShells only, so
`devShells` keeps `aarch64-darwin`. The VM and work-Mac profiles remain guarded. Omarchy owns
its theme selection by default; shared-theme application is opt-in.
Machine identity belongs in local chezmoi data, not shared templates.
Use `python3 tests/check-chezmoi.py` and `chezmoi diff` for this slice; preserve
Omarchy's maintained startup/defaults. The Nix/Home Manager conventions below
remain in force for legacy hosts until their ownership is explicitly migrated.
Do not activate the existing Debian bootstrap or `hms` on this Dell.

## Commands

```bash
nix flake check                 # validate a change (do this before hms)
hms                             # rebuild + activate this host (zsh function in nix/home/programs/zsh/default.nix)
hms --show-trace                # extra flags pass through to home-manager switch
./helpers/doctor                # read-only health check; exit code = failure count
./helpers/sync                  # report drift after changing a host's bundles; --apply to fix
./helpers/bootstrap --host <h> --dry-run   # bootstrap plan; --host is mandatory
nix flake update [nixpkgs|home-manager]    # update inputs (separately: they fail differently)

# herdr sidebar plugin tests (stdlib unittest, no deps)
python3 -m unittest discover -s herdr/plugins/active-pane-sidebar/tests
python3 -m unittest herdr/plugins/active-pane-sidebar/tests/test_active_pane_sidebar.py -k <name>
```

The flake reads the working tree, but **new files must be `git add`ed** or Nix cannot see them ("file not found").

## Architecture

**Hosts × bundles.** `flake.nix` defines `hosts` (vm-dev-01, infra-nuc), each = `nix/home/core.nix` (always) + a platform module (`linux.nix` / `server.nix`, importing `linux-base.nix`) + a list of bundles from `nix/home/extras/` (`dev ai infra containers media terminal`). Outputs are `homeConfigurations."gf@<host>"`. Bundles may import modules from `nix/home/programs/`. Name bundles by purpose, not tool.

**The host table is duplicated in three places that must stay in sync:**
1. `hosts` in `flake.nix`
2. `HOST_TABLE` in `helpers/lib/host.sh` (used by bootstrap, doctor, sync)
3. the `case` in the `hms()` function in `nix/home/programs/zsh/default.nix`

Adding a host or changing a host's bundles means editing all relevant ones.

**Stow packages** (`nvim`, `herdr`) are top-level dirs mirroring `$HOME`. Which ones a host gets is derived from its bundles in `host_stow_packages` in `helpers/lib/host.sh` — teach that function about any new bundle→stow mapping so bootstrap and sync agree. Don't tell the user to `stow` by hand; bootstrap/sync do it.

**herdr** is stowed with `--no-folding` so `~/.config/herdr` is a real dir and herdr's runtime state (logs, `session.json`, `plugins.json`, sockets) never lands in the repo. Only `herdr/.config/` is stowed; `plugins/`, `spreader/`, `lazygit/` are referenced by absolute `~/dotfiles/herdr/...` paths and excluded via `.stow-local-ignore`. Plugin registration is done by the activation script in `nix/home/programs/herdr.nix` — never `herdr plugin install`. See `herdr/README.md`.

**Packages not in nixpkgs** live in `nix/pkgs/` (pinned to a commit, pulled in with `callPackage`). They pin their own versions/hashes, so `nix flake update` doesn't touch them; bump recipes are in each file's header.

**Per-project toolchains** come from `nix/devshells/default.nix` via `use flake ~/dotfiles#<shell>` in `.envrc`. No version managers. Give each devShell a `name` — the p10k prompt displays it.

## Conventions and gotchas

- On legacy hosts, CLI tools come from Nix and Homebrew (`brew/.Brewfile`) is GUI casks and `mas` only. Omarchy uses the native inventory under `chezmoi/`.
- Daemon+CLI pairs (docker daemon, tailscale) are deliberately not in Nix; Home Manager can't own system units.
- Config Home Manager writes is read-only store symlinks; tools that write their own config (e.g. `~/.docker/config.json`, `plugins.json`) are intentionally left unmanaged.
- `nix/home/core.nix` must stay portable and safe on any host, including a work machine.
- `reference/` holds retired configs imported by nothing — don't wire it back in.
- nvim plugins are pinned in `nvim/.config/nvim/lazy-lock.json`; commit it after `:Lazy update`. The Mac uses a copy in `chezmoi/dot_config/nvim/`; keep both in step.
- Commit signing is per-machine SSH keys. GPG key `020388768FEBD380` is compromised and revoked — never reference or re-import it. Never commit key material (see `.gitignore`).
- p10k config has two copies: `nix/home/programs/zsh/p10k.zsh` (VM, NUC) and `chezmoi/dot_p10k.zsh` (Mac). Regenerate with `p10k configure` and copy `~/.p10k.zsh` into both.
