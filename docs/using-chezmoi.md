# Using chezmoi on the Omarchy Dell and personal MacBook

Both the Omarchy Dell and personal MacBook use chezmoi for their migrated
configuration and native package managers for global software. Shared preferences
cover aliases, Git, and Herdr. The Dell uses Bash and preserves Omarchy's desktop,
terminal, Neovim, and theme integration; the Mac uses Zsh and a shared Ghostty
palette. The VM and infra-nuc retain their existing Home Manager/Stow setups.

## Source and local settings

The repository's `.chezmoiroot` selects `chezmoi/` as the deployable source.
Documentation, legacy Stow directories, and Nix modules are not copied into HOME.
`chezmoi source-path` shows the source directory in use.

Every checkout belongs at `~/src/github.com/<owner>/<repo>`, and `~/Work` is a
session root. Both personal machines use `~/src/github.com/georgef-dev/dotfiles`
as the active checkout. `Work/AGENTS.md` describes this layout to agent sessions.

The Dell's former checkout under `~/Work` was relocated intact. Its previous
`~/src` checkout and local chezmoi config were preserved under
`~/.local/state/dotfiles/backups/layout-20261203T020252Z/`. Chezmoi's `sourceDir`
and rendered plugin/helper paths now use the canonical location. No project
`.envrc` references to the old absolute checkout path were found under `~/src`
or `~/Work` during relocation. Future moves must update those references too.

Machine settings live outside Git in `~/.config/chezmoi/chezmoi.toml`: profile,
Git name/email, and an optional SSH signing public-key path. Initialization prompts
for these settings rather than inferring identity from the operating system.
An empty signing-key setting leaves signing disabled; test a key before enabling
it. `helpers/allowed-signers` can maintain local verification identities once Git
identity is configured. Never track private keys or credentials.

`omarchy` manages Bash/shared preferences, Git, Herdr, Nix/mise overrides, and
`Work/AGENTS.md`. `personal-mac` manages Zsh/shared preferences, Git, Herdr,
`Work/AGENTS.md`, and native packages. It also manages the prompt config
(`~/.p10k.zsh`), Neovim, Ghostty (which includes the shared palette), the Nix
user config, and `~/.local/bin`. Omarchy's terminal/editor theme remains OS-owned by default.
`dev-vm` and `work-mac` still ignore managed configuration and reject installation.
The ownership table in `.chezmoiignore` is authoritative.

## Everyday commands

```bash
chezmoi diff                  # preview files and pending scripts
chezmoi apply --dry-run --verbose
chezmoi apply
chezmoi verify                # compare managed files with their desired state
chezmoi edit ~/.config/git/config
chezmoi edit ~/.config/dotfiles/bash.sh
```

Edit the managed source, preview, and apply. Direct edits to deployed files do not
automatically update the source. Commit and push changes from the repository as
usual. `chezmoi update` pulls and applies changes from the current branch; use it
only when ready to apply that branch. No automatic commits or pushes are enabled.
Open a new terminal to load shell changes.

## Packages and upgrades

`chezmoi/.chezmoidata/packages.yaml` is the authoritative inventory for this first
CLI slice. Each tool records native package names; the installer uses the Arch
mapping on Omarchy. Homebrew mappings are used on the personal Mac; apt mappings
remain provisional until the VM migration. Entries marked
`source: aur` use `omarchy pkg aur add`; unmarked entries use repository packages.
AUR recipe changes should be reviewed during normal package upgrades.
`nix` is project infrastructure. On the Mac it stays only for project devShells.

When the rendered package list changes, the before-install script calls
`omarchy pkg add` to install missing packages. It does not remove software or
upgrade the system. A manually removed package can be restored with
`omarchy pkg add <package>` for repository packages, or
`omarchy pkg aur add <package>` for AUR packages; an unchanged apply does not
rerun the installer.
Continue normal Omarchy updates through `omarchy update`.

Omarchy also declares GitHub CLI through mise. A user override disables mise management
for `gh`, so the installed Arch package supplies it while other Omarchy mise
integrations continue to work. Claude Code, Codex, and OpenCode retain their
Omarchy mise providers. No existing mise installations are deleted.

On the personal Mac, the same inventory's `brew` and `brew_cask` fields drive
`brew install`/`brew install --cask`, `brew_taps` drives `brew tap`, and the
sibling `chezmoi/.chezmoidata/mas-apps.yaml` drives `mas install`. See
[package decisions](package-cleanup.md#mac-package-triage) for what was kept,
dropped, and deferred (`tla-tools` has no Homebrew package).

Unlike the Omarchy installer, **an apply upgrades outdated formulae**. `brew
install` on an already-installed but outdated formula upgrades it, and may also
upgrade one of its dependencies or a dependent of one. Homebrew owns versions on
this host, so this is accepted rather than worked around. To limit an apply to
the named packages only, export `HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1`
first. Casks are not affected, and nothing is ever removed: the installer has no
`uninstall`, `remove`, `untap`, `autoremove`, or `bundle --cleanup` call, and
`tests/check-chezmoi.py` asserts that.

Naming a tap-qualified entry such as `hashicorp/tap/terraform` is itself the
trust grant: Homebrew prints `Trusted formula <name>` and records it in
`~/.homebrew/trust.json`, so the installer needs no separate `brew trust` step.
Inspect current grants with `brew trust --json v1`. One exception: `brew cu`
from `buo/cask-upgrade` is a tap *command*, which package trust does not cover.
It needs a one-time `brew trust --command buo/cask-upgrade/brew-cu`.

Beware `brew uninstall` when doing manual cleanup: it also runs autoremove, so
removing one formula can sweep unrelated orphaned dependencies in the same
command. Check its output rather than assuming it removed only what you named.

## The Mac

The Mac's source is its own checkout, `~/src/github.com/georgef-dev/dotfiles`,
so `~/dotfiles` and the paths the helpers and Herdr plugins expect keep working.
Its machine settings are in `~/.config/chezmoi/chezmoi.toml`, profile
`personal-mac`.

Chezmoi owns every configuration target on the Mac: the shell, the p10k prompt
config, shared preferences, Git, Herdr, Neovim, Ghostty, the Nix user config and
`~/.local/bin`. `chezmoi/.chezmoiignore` holds the ownership table; a profile
ignores every target it does not own, so a host that has not migrated keeps its
existing configuration.

Home Manager is uninstalled on the Mac and the `mac` host is gone from the flake.
There is no `hms` there, and the Stow packages are not linked. Nix stays for
project devShells, so `devShells` in `flake.nix` keeps `aarch64-darwin`.
`~/.local/bin/keybase` is a chezmoi-managed symlink into the Keybase app.

The prompt and Neovim configs are copies. `vm-dev-01` and `infra-nuc` still
install the originals from `nix/home/programs/zsh/p10k.zsh` and the `nvim` Stow
package, so change both when you edit either.

Apply one target at a time to avoid running the package installer as a side
effect, because a bare `chezmoi apply` also runs it:

```bash
chezmoi diff  ~/.config/git     # preview one target
chezmoi apply ~/.config/git     # apply just that target, no scripts
chezmoi verify ~/.config/git
```

Naming a target skips every `run_` script, which is what keeps the package
installer out of the way. It also means the plugin-registration script does not
run, so after a targeted Herdr apply the three `herdr plugin link` commands have
to be run by hand. They are idempotent, and the script re-runs harmlessly on the
first full apply.

### Herdr on the Mac

Chezmoi owns `~/.config/herdr/config.toml`, and the pinned navigation plugin is
deployed to `~/.local/share/dotfiles/herdr/` from the same archive the Nix
package used. No plugin comes from `/nix/store` any more:

| Plugin | Source |
| --- | --- |
| `georgef.active-pane-sidebar` | this checkout |
| `georgef.pr-status` | this checkout |
| `vim-herdr-navigation` | the chezmoi-deployed archive |
| `waycar` | `~/.local/share/waycar/plugin`, not managed here |

`waycar` is installed outside this repository. Plugin registration only links
the three sources above, so it is never touched.

`herdr-spreader` was unlinked. `Ctrl+S` then `v` now uses the native workspace
launcher instead, so the Mac needs no Spreader build and no Shopify dev tooling.
`Ctrl+S` then `u` opens the PR status board, which was bound in the config but
had no registered plugin before this.

Herdr's own runtime state -- logs, sockets, `session.json`, `plugins.json` and
any `herdr plugin install` checkout -- stays in `~/.config/herdr` and outside
Git. Before this migration `~/.config/herdr` was a folded Stow symlink into the
repository, so all of it was being written into the working tree; `.gitignore`
hid it. A before-apply check now refuses to apply while that path is a symlink.

**Stow and chezmoi now disagree about this file.** Re-stowing the `herdr`
package aborts, because `config.toml` is a real file rather than a link:

```
cannot stow .../herdr/.config/herdr/config.toml over existing target
.config/herdr/config.toml since neither a link nor a directory
```

That is a safe failure -- nothing is overwritten -- but `helpers/sync --apply`
and `helpers/bootstrap` will stop on it. The Mac does not use Stow, so this
affects only hosts that still stow `herdr`.

## Adopting this branch on another Omarchy installation

Install chezmoi through `omarchy pkg add chezmoi`. Check out this branch, then run
from the checkout root:

```bash
chezmoi --source "$PWD" init
chezmoi diff
chezmoi apply --dry-run --verbose
chezmoi apply
```

Choose the `omarchy` profile and preserve the machine's Git identity. Inspect and
back up existing target files first, especially `.bashrc`, Git configuration, and
any existing mise/Nix user config. This initial source is based on the Dell's
starting defaults and is not an automatic merge of arbitrary local preferences.
Do not apply over Home Manager or Stow ownership without first transferring it.

## Project dependencies

The native Arch Nix package supplies Nix. Its daemon is enabled through
`nix-daemon.socket`; on a new installation enable it once after package installation:

```bash
sudo systemctl enable --now nix-daemon.socket
nix store info
```

Chezmoi enables flakes in the user Nix configuration. Home Manager is not installed
on the Dell and there are no global Nix profiles to activate. Existing devShells
remain in the root flake:

```bash
cd ~/src/github.com/georgef-dev/dotfiles
nix develop .#default
```

For a project, use an absolute reference to your actual checkout in `.envrc`, for
example `use flake /home/georgeferreira/src/github.com/georgef-dev/dotfiles#node`,
then run `direnv allow` in that project. The Bash hook loads direnv after Omarchy
initializes its shell. The existing `~/dotfiles` references on legacy hosts
remain valid there.

## Checks and recovery

```bash
python3 tests/check-chezmoi.py --profile omarchy
python3 -m unittest discover -s tests -p test_herdr_workspace.py
shellcheck chezmoi/dot_bashrc
chezmoi execute-template < chezmoi/dot_config/dotfiles/bash.sh.tmpl | shellcheck -s bash -
chezmoi verify
```

Without `--profile`, the integration check covers all profiles and requires
`zsh` for the Mac syntax checks. A Bash-only Dell can select `--profile omarchy`;
this does not silently skip any checks within that profile. The check verifies
non-migrated profile guards, and on Omarchy applies twice to a temporary HOME with
package/plugin command stubs and a local archive fixture. It never downloads
third-party code, installs packages, or changes the real HOME.

Before the Dell's first apply, affected files were backed up under
`~/.local/state/dotfiles/backups/20261112T023556Z/`. The accompanying
`previously-absent.txt` lists files that did not exist. To recover, restore backed
up files to their original HOME paths, remove only newly created files identified
in that list (also `.config/mise/config.toml`, added just afterward), and open a
new terminal. Stop applying this source until its desired state is corrected.
Installed native packages and the Nix socket are separate from file recovery;
no package removal is required to restore the previous shell and Git behavior.

## Herdr on the Dell

Chezmoi renders `herdr/.config/herdr/config.toml` into the real
`~/.config/herdr/config.toml`, substituting checkout-relative popup paths. The
legacy Stow source stays in place for the VM. Only the config file is
managed: logs, sockets, sessions, and `plugins.json` remain Herdr-owned and outside
Git. A before-apply check refuses a symlinked Herdr directory.

Your bindings now use Ctrl+S as the prefix:

| Keys | Action |
| --- | --- |
| Ctrl+S, then `?` | Active keybinding help |
| Ctrl+S, then `%` / `"` | Split right / down |
| Ctrl+S, then `h/j/k/l` | Focus a neighboring pane |
| Ctrl+S, then `b` / `w` | Toggle sidebar / select workspace |
| Ctrl+S, then `v` | Name a workspace; Neovim left, two shells right |
| Ctrl+S, then `g` | Lazygit popup in the focused pane's directory |
| Ctrl+S, then `Alt+g` | Built-in pane search |
| Ctrl+S, then `u` | GitHub PR status popup |

Ctrl+H/J/K/L uses the pinned navigation plugin: shells change Herdr panes and
Neovim receives its usual window-navigation keys. Leaving Neovim at a split edge
still requires the prefix bindings because its configuration is intentionally
unchanged. The workspace launcher uses native Herdr commands in the invoking
pane's directory. It waits for the editor shell to start and closes only its new
workspace if setup fails. The old Shopify Spreader wrapper remains for legacy
hosts; the Dell needs no Spreader build or Shopify dev tooling.

The navigation archive is pinned and checksum-verified, then deployed under
`~/.local/share/dotfiles/herdr/`. The two personal Python plugins are linked from
this checkout. The after-apply script registers these sources with Herdr, so no
plugin registry or downloaded source enters the repository. The Bash prompt
refreshes the sidebar's directory/worktree/Git metadata inside Herdr panes.

`chezmoi diff` always displays the directory safety-check script. To see file-only
drift, use `chezmoi diff --exclude scripts`. Plugin registration runs only when
its rendered script changes. No server stop or restart is part of apply.

Check with `herdr config check`, `herdr plugin list`, and
`herdr plugin action list`. If an existing client hasn't picked up the new
settings, reload config from Herdr's menu or run `herdr server reload-config`
inside a Herdr pane. Keep the server and its existing processes running.

## Minidev

Minidev is retained as an editable checkout, outside chezmoi ownership. On a new
personal machine, clone it once before opening a fresh terminal:

```bash
git clone https://github.com/georgef-dev/minidev.git ~/src/github.com/georgef-dev/minidev
```

The personal Bash fragment sources that checkout's `dev.sh` when present. Native
Ruby is included in the package inventory to run minidev outside project shells;
project-specific Ruby versions still come from project environments. Update
minidev through its own checkout. Chezmoi does not overwrite or update it.

On this Dell, open a new terminal or run
`source ~/.config/dotfiles/bash.sh` to load the `dev` shell function.

## Containers on the Dell

Docker uses Omarchy's existing socket activation and authorization model. The
socket is enabled for boot; an inactive daemon can be normal before first use.
Run `sudo docker ...` or `sudo lazydocker` from a terminal. No docker-group access
was granted during migration. Docker CLI, Compose, Buildx, and lazydocker are
selected across personal machines; the Mac uses Colima as its Docker backend.

## Shared preferences and themes

`chezmoi/.chezmoidata/preferences.yaml` holds the shared editor, aliases, and
Dracula palette. Chezmoi renders `~/.config/dotfiles/shared.sh`, sourced after
Omarchy's Bash defaults. It is also written using shell syntax usable from Zsh;
the Mac's Zsh fragment sources it as well.
Portable Mac aliases are shared with the Dell, including `la`, `ll`, `l`, `md`,
`gst`, `ga`, `gaa`, `gc`, `gco`, `gd`, `gf`, `gl`, `gp`, `gr`, `grs`, `grst`,
`grep`, `inv`, and `matrix`, alongside `tf`, `fzc`, `newtask`, `rebasemain`, and
`oops`. The `dps` function respects Omarchy's Docker authorization requirement.
Listing shortcuts call `ls`, so they retain Omarchy's `eza` integration when
available. Shell-specific prompt and startup hooks stay in their own fragments.
`oops` still means `git reset --soft HEAD~1`, so use it deliberately. The Mac's
Zsh fragment alone adds the secret loader, branch-deletion helpers, `brew-update`,
`idrive`, `ghcr-login`, `schema_status` and `cleanup`. The old `glow` reader is
not migrated.

The Dell follows whichever theme you select in Omarchy. By default,
`preferences.manage_omarchy_theme` is `false`: chezmoi does not deploy the custom
Dracula palette or run a theme-switch command. Palette changes from the Mac
therefore do not change the Dell's active theme. Herdr uses its `terminal` theme
in this mode, matching Omarchy's defaults rather than pinning Dracula. The Mac
keeps its Dracula Herdr theme. Existing local Dracula theme
files are left in place, not removed.

To explicitly opt a host into the shared theme, add the following under
`[data.preferences]` in that host's local chezmoi config:

```toml
manage_omarchy_theme = true
```

In that mode chezmoi renders `~/.config/omarchy/themes/dracula/colors.toml` and
calls `omarchy theme set` when the preference/palette changes. Generated app
files under `~/.local/state/omarchy/current/theme` always remain Omarchy-owned.
The Mac deploys the personal Neovim configuration; the Dell keeps Omarchy's.

For the Mac, colors render into `~/.config/dotfiles/ghostty-theme`, included by
its Ghostty config. Do not include that fragment on Omarchy: its terminal already
loads Omarchy's dynamic theme. Commit/push preferences and pull/apply on other
migrated hosts for deliberate synchronization; there is no background sync.

The VM/work-Mac profiles remain guarded. App settings stored
in databases or cloud accounts still use each app's own synchronization.
