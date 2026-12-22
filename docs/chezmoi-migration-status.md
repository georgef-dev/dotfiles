# Migration status

## Omarchy Dell: CLI and core Herdr migration

The first implementation is on `plan/chezmoi-migration`, following the
[goal](chezmoi-migration-goal.md) and [plan](chezmoi-migration-plan.md).
See [Using chezmoi](using-chezmoi.md) for daily commands and recovery.

### Starting state and ownership

- Host `gf-omarchy`, Omarchy 4.5.0, Bash login shell.
- No Nix, Home Manager, chezmoi, or existing `~/dotfiles` link.
- Neovim and Herdr already installed, with ordinary Omarchy configuration
  directories. Herdr's live directory also contains runtime state and sockets.
- Git used `George Ferreira <gf@georgeferreira.com>`; the legacy Nix configuration
  uses a different email. The Dell's existing identity is preserved in local
  chezmoi data rather than copied into shared source.
- SSH authentication key already existed. No private keys were generated or moved.

### Implemented and verified

- `.chezmoiroot` isolates deployable source under `chezmoi/`, allowing legacy
  Home Manager/Stow files and the project flake to coexist during migration.
- One tool-oriented inventory defines the initial native CLI baseline: chezmoi,
  Git, Neovim, ripgrep, jq, GitHub CLI, direnv, fzf, bat, ShellCheck, and Nix for
  projects. Native packages are installed. No existing packages were removed.
- Chezmoi owns `.bashrc`, a personal Bash fragment, Git preferences/global ignores,
  the user Nix flakes setting, and a mise override for native GitHub CLI.
- Bash still loads Omarchy's environment and maintained defaults before personal
  settings. Editor variables and the direnv hook work in a fresh session.
- Git retains Omarchy's aliases, diff settings, rerere, sorting, and push behavior;
  shared preferences select `main` and Neovim. Local SSH signing is enabled and
  a signed commit verifies using the machine's public key. Local allowed-signers
  data stays outside Git. GitHub key registration status was not changed.
- Native Nix and its socket-activated daemon work without Home Manager. The
  existing `default` devShell ran Node, Python, and Go from the pinned flake.
- Dry-run inspected; live apply and reapply succeeded; `chezmoi diff` is empty
  and `chezmoi verify` succeeds.
- `tests/check-chezmoi.py` passes all four profile renders, non-migrated-host guards,
  temporary-HOME apply/reapply, and shell syntax checks. An independent agent
  reviewed initial configuration and package integration.

The original checkout under `~/src/github.com/georgef-dev/dotfiles` was left
untouched. The active chezmoi checkout is `~/Work/dotfiles` on the PR branch.

That arrangement is now outstanding work rather than the intended layout.
`~/Work` is a session root holding no code on both personal machines, and
`Work/AGENTS.md` says so, so the Dell's source has to move to the `~/src`
checkout it already has. See the usage document for what the move involves.
Backups of the initial target files are outside Git; see the usage document.

### Dell audit: 2026-11-12

The selected Dell baseline is working. All 34 inventory packages are installed;
`chezmoi verify` succeeds and file-only diff is empty. The four-profile migration
check passes, as do all eight workspace-launcher and eight sidebar tests.

An interactive Bash startup selects Neovim and loads minidev; real `dev cd`
navigation succeeds. Herdr configuration validates, all three plugins are enabled,
and all six plugin actions are registered. Docker service/socket and the Nix
socket are active; both sockets are enabled for boot. Nix's existing default
project shell runs Node, Python, and Go. The current commit's SSH signature verifies.
RTK reports its global Codex hook, instructions, and reference configured.

A scan of the current contents of branch-changed files found no common private-key
or credential-token patterns. This is a limited pattern check, not proof that
all possible secrets are absent. Credentials and application runtime state remain
outside chezmoi ownership.

### Deliberate deferrals and remaining decisions

- Keep trying Omarchy's Neovim setup; personal editor migration and editor-side
  Herdr navigation handoff remain deferred.
- Bash remains in use. No switch to Zsh is needed to finish this baseline.
- Keybase account login and other application sign-ins are user-local steps;
  this audit did not inspect credentials or exercise authenticated services.
- RTK's Codex setup was checked; automatic command rewriting and integration
  with each other agent were not exercised by this audit.
- Selected GUI packages are installed, and Etcher's desktop entry was checked
  during setup. Interactive GUI behavior and the nonworking Docker hotkey were
  not retested.
  Use `sudo lazydocker` from a terminal with Omarchy's default access model.
- Remaining legacy Homebrew formulae and Mac App Store selections need review
  on the Mac. They are not implicitly retained or dropped. Linux service choices
  beyond the selected Docker/Nix baseline have not been newly migrated.

### Personal Mac handoff

**Status: COMPLETE.** Home Manager is uninstalled on the Mac. The `mac` host
(`hosts.mac`, `gf@mac`, its `HOST_TABLE` row, the Darwin branch of `hms()`, and
`nix/home/darwin.nix`) is removed from the repository. Nix stays on the Mac for
project devshells only (`devShells.aarch64-darwin`). The text below records the
earlier stages and is kept as history.

Continue on `plan/chezmoi-migration`, draft PR #13. Read the goal, plan, usage
instructions, and [package decisions](package-cleanup.md) before implementation.
The personal-Mac profile's package install is no longer guarded; its config
targets (`.bashrc`, Git, Herdr, theme) remain guarded and ignored, same as the VM
and work Mac, pending a separate configuration-ownership transfer.

Homebrew formula/cask/tap selection and `mas` app selection are implemented from
the shared inventory (`chezmoi/.chezmoidata/packages.yaml` and the new
`mas-apps.yaml`), including Mac-only decisions recorded in
[package decisions](package-cleanup.md#mac-package-triage). Two `brew: null`
entries remain, both deliberate: `nix` (Homebrew carries neither a formula nor a
cask for it) and `tla-tools` (deferred, no Homebrew package).

Rendering, `shellcheck`, and a stubbed-command run of the `personal-mac` branch
of `run_onchange_before_install-packages.sh.tmpl` pass in
`tests/check-chezmoi.py`, and the Omarchy render was diffed against the base
revision to confirm it is byte-identical. Individual commands were exercised
against live Homebrew during review. A full `chezmoi apply` on this Mac still
has not run.

Preserve Colima as the Mac Docker backend, project-scoped runtimes, local
identity/signing, and Nix project dependencies. Transfer configuration ownership
in small verified steps before retiring Home Manager/Stow on that host. Mac
config transfer, VM, and work-machine validation are still pending.

#### Stage A: Zsh behavior ported from Home Manager

The remaining Zsh behavior from `nix/home/programs/zsh/default.nix` and
`cleanup.zsh` is now in chezmoi, so retiring Home Manager on the Mac will not
lose it. The `cleanup()` branch-cleanup function moved to the new non-template
fragment `chezmoi/dot_config/dotfiles/zsh-cleanup.sh`, sourced from
`zsh.sh.tmpl`. The `gitdeletenontrackingbranches`, `cleanlocalbranches`, and
`set-secrets` aliases, plus the `schema_status` and `ghcr-login` functions,
moved into `zsh.sh.tmpl` itself, kept zsh-only like the other Git aliases so
Omarchy's bash fragment is untouched. `ghcr-login` stays a function, not an
alias, for the same reason the old Home Manager module gives: a double-quoted
alias would expand `$GITHUB_TOKEN` at definition time, when it is empty.
`.chezmoiignore` ignores the new fragment for every profile except
`personal-mac`, the same way it already ignores `zsh.sh`.

Two items from the old module are deliberately not ported:

- `mkd()`, the Markdown reader. It needs `glow`, and `glow` is excluded from
  the native package inventory (see [Package cleanup](#package-cleanup)
  above). Dropping `glow` means dropping `mkd()` too.
- The `GPG_TTY` export. GnuPG is being retired as a personal tool, so nothing
  needs `GPG_TTY` set.

`nix/home/programs/zsh/default.nix` and `cleanup.zsh` are untouched. The
`vm-dev-01` and `infra-nuc` hosts still read them, and will until they migrate.

#### Stage B: last Home-Manager-owned and Stow-owned targets moved into source

`chezmoi/.chezmoiignore` now lists `.p10k.zsh`, `.config/nvim`, and
`.config/ghostty` as managed, and `personal-mac` now owns all of those plus
`.config/nix` (already managed, only missing from this profile's owned list).

- `nix/home/programs/zsh/p10k.zsh` was COPIED, not moved, to
  `chezmoi/dot_p10k.zsh`, byte-identical. The Nix file stays, because
  `vm-dev-01` and `infra-nuc` are not migrated and still read it through
  `nix/home/programs/zsh/default.nix`. `chezmoi/dot_zshrc.tmpl` now sources
  `~/.p10k.zsh` directly instead of probing the Nix store path first; the
  comment above it says so.
- `nvim/.config/nvim/` (28 files) was COPIED, not moved, to
  `chezmoi/dot_config/nvim/`. The `nvim` Stow package stays, because
  `vm-dev-01` shares it through the `dev` bundle. `lazy-lock.json` copied
  byte-identical. No runtime state, cache, or lock file inside that directory
  needed exclusion; nvim's own caches live outside `~/.config/nvim`. After this
  stage, a `:Lazy update` on the Mac writes to the deployed file, not the
  chezmoi source; copy the updated `lazy-lock.json` back into
  `chezmoi/dot_config/nvim/` by hand, the same way other chezmoi-managed files
  already work.
- `ghostty/.config/ghostty/` (2 files) was COPIED, not moved, to
  `chezmoi/dot_config/ghostty/`. `ghostty/.config/ghostty/config` already
  pointed `config-file` at the chezmoi-rendered `~/.config/dotfiles/ghostty-theme`,
  so no theme rework was needed. The bundled `themes/Dracula Dusk` file has no
  matching `theme = ` line in `config`, so Ghostty has no instruction to load
  it; it is dead weight carried over unchanged for this stage, not newly
  assessed as needed.
- `joplin` was DROPPED, not migrated. `~/.config/joplin` does not exist on
  this Mac, so there was nothing to transfer. `joplin` was removed from
  `ALL_STOW_PACKAGES` and from the `mac` row of `host_stow_packages` in
  `helpers/lib/host.sh`, and the `joplin/` directory was deleted from the
  repository.

#### Homebrew tap trust

This Homebrew installation refuses to load formulae and casks from non-official
taps until they are trusted, recording decisions in `~/.homebrew/trust.json`.
Naming a tap-qualified entry on the command line is itself the grant: a
`brew install hashicorp/tap/terraform` prints `Trusted formula
hashicorp/tap/terraform` and records it, and the same holds for
`brew install --cask terraform-linters/tap/tflint`. Both were observed directly.

The installer therefore needs no `brew trust` step, and an earlier version's
trust-caching helper was removed as accidental complexity. `brew cu` from
`buo/cask-upgrade` is the one exception: it is a tap *command*, which package
trust does not cover, so it needs a one-time
`brew trust --command buo/cask-upgrade/brew-cu`. That is a pre-existing gap in
the `brew-update` alias, not something this change introduces.

#### Formula upgrades are accepted

`brew install` on an already-installed but outdated formula **upgrades it**, and
may also upgrade a dependency or a dependent. Measured on this Mac with
`brew install --dry-run` against the rendered formula list: 3 formulae would be
newly installed and 13 upgraded, including `rtk` 0.45.0 to 1.3.0 and
`solargraph`, which the decision log drops.

An earlier revision of this document claimed Casks are unaffected. That was
wrong: `brew install --cask` on an outdated cask also upgrades it, and a cask
whose only artifact is a manual installer app cannot be upgraded this way at
all. Homebrew instead refuses the call outright, printing "Error: Not
upgrading 1 `installer manual` cask.", which exits 1 and, under this script's
`set -eu`, aborted the whole apply before any file was written.
`logi-options+` and `logitune` are the only two such casks in the inventory;
each is flagged `brew_installer_manual: true` in
`chezmoi/.chezmoidata/packages.yaml` and installs on its own, guarded by a
`brew list --cask` presence check, instead of joining the batched cask call.

The user accepted the remaining upgrade behaviour rather than filtering the
list, on the grounds that Homebrew owns versions on this host.
`HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1` narrows an apply to the named
packages. An earlier revision of this document also claimed the installer
never upgrades anything; that was wrong too, and was inferred from a single
already-current package rather than measured.

Removal remains forbidden and is now asserted: `tests/check-chezmoi.py` fails if
the rendered script contains `uninstall`, `remove`, `untap`, `autoremove`, or
`cleanup`. That assertion was mutation-tested.

#### Verified against this Mac's live Homebrew

Mapping names were checked against the actual installation rather than assumed.
Every formula and cask name in the inventory exists in Homebrew with the kind
the inventory claims. `brew tap` on an existing tap exits 0, and `mas install`
on an already-installed app exits 0 with a warning, so a repeat apply is quiet.
A real apply would newly install `bat`, `btop`, and `docker-credential-helper`
as formulae plus `temurin@21` as a cask; `python` resolves to the already-present
`python@3.15` and is only marked install-on-request. All 17 inventory App Store
apps are already present.

A `brew bundle dump` audit then reconciled the inventory against everything
actually installed; see [package decisions](package-cleanup.md). The legacy
Brewfile had drifted to 26 declared casks against 41 installed. That audit
caught three gaps worth naming:

- The AI CLIs (`claude-code`, `codex`, `opencode`) were decided Keep but had no
  Mac mapping, so the inventory would have installed none of them.
- `mas` was missing even though the installer runs `mas install`, which would
  have broken the installer once the Nix profile is retired.
- Ghostty was missing even though this repository manages its configuration.
- `herdr` was left `brew: null` although homebrew-core carries it (0.9.5). Review
  caught this after the audit had already missed it; it is now mapped. Only
  `nix` (no Homebrew package) and `tla-tools` (deferred) remain null.

The audit also showed the shadowing problem concretely: `claude`, `codex`,
`opencode`, and `rtk` all resolve to `~/.nix-profile/bin`, so the Homebrew copies
sit unused and fall behind (`claude-code` 2.1.223 against 2.1.326 available).
Nothing upgrades what nothing runs, which is the argument for completing the
PATH handover rather than leaving the two package managers coexisting.

Two machine problems surfaced and are not fixed by this change:

- `brew bundle dump` fails on this Mac. It enumerates global npm packages, and
  `npm` resolves to a Nix profile entry whose store path has been garbage
  collected, so the dump needs explicit `--formula --cask --tap --mas` selectors.
- `tflint` was installed as a formula from the delisted homebrew-core copy while
  the inventory installs the tap's cask. This was resolved during review rather
  than left as a risk. The collision turned out to be mild: Homebrew prints
  `Warning: It seems there is already a Binary at '/opt/homebrew/bin/tflint'
  from formula tflint; skipping link` and the cask install still exits 0, so it
  would not have failed an apply. An earlier revision of this document predicted
  a hard failure; that was wrong. The stale formula was removed and the cask
  relinked, so `/opt/homebrew/bin/tflint` is now the tap's cask at 0.66.0.
  Removing the formula also triggered Homebrew's autoremove, which swept three
  orphaned dependencies (`icu4c@77`, `node@24`, `python@3.14`). None were
  install-on-request, `brew missing` is clean, and `node`/`python3` still resolve
  to newer kegs, so nothing broke — but it is a reminder that `brew uninstall`
  is not surgical.

## Other machines

| Machine | Status |
| --- | --- |
| Personal MacBook | Migration COMPLETE. Chezmoi owns packages and configuration. Home Manager is uninstalled and the `mac` host is removed from the repository. |
| Development VM | Not migrated; existing HM/Stow setup retained. apt mappings are provisional. |
| Shopify work MacBook | Not migrated; selective future adoption only. |
| infra-nuc | Existing setup retained; migration scope still unresolved. |

The VM and work-Mac profiles still fail before package installation and ignore
the new managed files — rendered/guard checks only, not real platform validation.
The `mac` host and `nix/home/darwin.nix` were removed in Stage C. The VM and
infra-nuc keep their Home Manager modules and Stow packages.

## Herdr migration details

The core Herdr config is rendered from the existing source with portable popup
paths and Ctrl+S bindings. Ctrl+S then lowercase `v` opens the user-selected personal layout:
a workspace-name prompt, Neovim on the left, and two shells on the right in the
invoking directory. This launcher uses native Herdr APIs rather than the
Shopify-specific Spreader wrapper, which remains for legacy hosts. Chezmoi deploys the pinned navigation archive outside
Git and registers it plus the personal sidebar and PR-board plugins. A Bash
prompt hook replaces the legacy Zsh sidebar refresh for this host. Herdr, Python,
and lazygit are included in the native inventory.

The focused integration check covers config schema, portable paths, plugin source
registration, archive deployment with a local fixture, apply/reapply, unchanged
session data, rejection of folded directory symlinks, and prompt-hook idempotence.
Eight focused launcher tests cover the returned workspace/pane IDs, cwd and
layout, default naming, cancellation, failure cleanup, readiness timeout, and
argument quoting. Interactive popup behavior and crossing Neovim boundaries remain
separate from static configuration validation. No existing workspace or pane is closed.

## Package cleanup

The first [cleanup decisions](package-cleanup.md) select btop instead of htop,
and retain tree, wget, and mosh. Glow, nmap, and lolcat are excluded from the new
inventory. The legacy sources remain available until their hosts migrate.

Keybase is retained through the reviewed AUR `keybase-bin` package. GnuPG is
excluded as a personal tool; the OS package remains because pacman requires it.
Legacy GnuPG package/agent/pinentry and GPG_TTY declarations, plus an old PGP-import
warning in the health check, remain to be retired during legacy-host migration.
These configuration references do not establish active personal use.

AI-tool cleanup retains Claude Code, Codex, and OpenCode through Omarchy's existing
mise providers. rtk is kept through the reviewed AUR `rtk-bin` package. Keeping
OpenCode does not deploy the legacy shell/editor integrations.

## Shared preference layer after the Dell audit

The user selected Dracula as the shared color preference. The new data source
`chezmoi/.chezmoidata/preferences.yaml` supplies editor/alias settings, an Omarchy
palette-only Dracula theme, and a matching portable Ghostty palette fragment.
Omarchy retains ownership of generated app theming; personal Neovim migration
remains deferred. Bash loads the shared shell fragment after Omarchy defaults.
Mac shell/Ghostty integration is prepared in source and documented, but profile
activation and transfer from Home Manager/Stow still require the Mac migration.
