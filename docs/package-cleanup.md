# Package cleanup decisions

Confirmed choices for the shared personal inventory. This is a
record of decisions, not a second installation manifest. Package names and
platform mappings live in `chezmoi/.chezmoidata/packages.yaml`.

## CLI extras

| Tool | Decision |
| --- | --- |
| btop | Keep across personal machines; replaces htop |
| htop | Leave out; use btop |
| tree | Keep |
| wget | Keep |
| mosh | Keep |
| glow | Drop |
| nmap | Drop |
| lolcat | Drop |

Dropped entries are not migrated into the new inventory. Existing Mac/VM
Home Manager declarations and historical Brewfile entries remain until those
hosts migrate; this decision does not uninstall their existing software.

## Identity and encrypted storage

| Tool | Decision |
| --- | --- |
| Keybase | Keep |
| GnuPG | Leave out of the personal tool inventory; retire legacy personal setup during host migration |

Keybase uses the reviewed AUR `keybase-bin` package on the Dell, including the
GUI and KBFS. Its legacy Mac/VM setup stays in place until those hosts migrate.

GnuPG remains installed on the Dell as an operating-system dependency required
by pacman (and gpgme). Dropping it as a personal tool does not remove that package
or change system package verification. Git already uses SSH commit signing.

Legacy configuration still declares GnuPG, gpg-agent/pinentry, and `GPG_TTY` in
`nix/home/core.nix`, `nix/home/linux.nix`, and
`nix/home/programs/zsh/default.nix`. `helpers/doctor` also mentions an old Keybase
PGP import in a KBFS warning; it does not execute that import. These references
are not proof of active personal use. Revisit them during Mac/VM migration rather
than carrying the legacy PGP setup into the new environment.

## AI tools

| Tool | Decision |
| --- | --- |
| Claude Code | Keep; retain Omarchy's existing mise provider on the Dell |
| Codex | Keep; retain Omarchy's existing mise provider on the Dell |
| rtk | Keep; use the reviewed AUR `rtk-bin` package on the Dell |
| OpenCode | Keep; retain Omarchy's existing mise provider on the Dell |

No duplicate Claude Code, Codex, or OpenCode packages are introduced. OpenCode
remains enabled through Omarchy's mise declaration. Its legacy `schema_status`
helper and custom Neovim integration are separate configuration choices; keeping
the CLI does not deploy those integrations on the Dell.

## Containers

Keep Docker CLI, Compose, Buildx, and lazydocker across personal machines.
Use Colima running Docker on the Mac and native Docker Engine on Omarchy and
Debian. Colima is not needed on the Linux hosts.

The Dell already has Docker, Compose, and Buildx; lazydocker is added through
its native package inventory. This selection does not change Docker services,
contexts, credentials, or existing container data. Mac and Debian installation
sources remain to be verified during their migrations; null apt mappings mark
unresolved package sources rather than dropped tools.

## Media and documents

| Tool | Decision |
| --- | --- |
| ffmpeg | Drop |
| tesseract | Drop |
| pandoc | Drop |
| graphviz | Drop |
| httrack | Drop |

None are selected for the new personal inventory. Existing installations and
legacy Mac/VM declarations remain until those hosts migrate; packages needed by
other applications can remain as dependencies.

## Infrastructure

| Tool | Decision |
| --- | --- |
| terraform | Keep |
| tflint | Keep |
| terraform-docs | Drop |
| terraform-ls | Drop |
| tfsec | Drop |
| cloudflared | Drop |
| istioctl | Drop |

Terraform and tflint use native Arch packages on the Dell. Their Mac and Debian
package sources remain to be verified during host migration; null mappings mark
that pending work. The dropped tools are excluded from the new inventory;
legacy host declarations and existing installations remain until migration.

## Repository workflow

Keep minidev and its native Ruby runtime. The Dell uses the existing personal
checkout path and Bash integration; project environments retain ownership of
project-specific runtime versions.

## Language runtimes

Prefer project-scoped runtimes through Nix development environments. Do not add
Node.js or Go as global fallback runtimes in the new personal inventory.
Project-specific Python and Ruby versions also belong to project environments.

Native Python remains a dependency of the Herdr helpers, and native Ruby remains
a dependency of minidev. These tool dependencies do not select project runtime
versions. Existing OS/application dependencies and legacy host installations are
not removed by this decision.

## Browsers, passwords, and notes

| App | Decision |
| --- | --- |
| 1Password | Keep |
| Google Chrome | Keep |
| Firefox | Keep |
| Chromium | Drop from personal inventory |
| Joplin | Drop |
| Obsidian | Drop from personal inventory |

The kept apps use native packages from this Dell's configured repositories.
Mac cask installation and Debian package sources remain pending host migration,
represented by null mappings. Chrome is already the Dell's default browser;
this selection does not change it. Existing Omarchy applications are not
uninstalled, and the legacy Joplin configuration remains until host migration.

## Communication and music

| App | Decision |
| --- | --- |
| Discord | Keep |
| Spotify | Keep |
| Zoom | Drop |

Discord and Spotify use native packages from the Dell's configured repositories.
Mac cask installation and Debian sources remain pending host migration, marked
with null mappings. Zoom is excluded from the new inventory; existing
installations and legacy host declarations remain until migration.

## Design and database apps

| App | Decision |
| --- | --- |
| GIMP | Keep |
| DBeaver | Drop |
| draw.io | Drop |
| Figma | Drop |
| Miro | Drop |

GIMP uses the native Arch package on the Dell. Its Mac cask installation remains
pending host migration; the apt mapping is provisional, like the other Debian
mappings. The dropped apps are excluded from the new inventory; existing
installations and legacy host declarations remain until migration.

## Connectivity and cloud apps

| App | Decision |
| --- | --- |
| Google Drive | Drop |
| Cloudflare WARP | Drop |
| OpenVPN Connect | Drop |
| AWS Session Manager plugin | Drop |

All four are excluded from the new personal inventory. Existing installations,
network settings, and legacy host declarations remain unchanged until migration.

## Desktop AI, editors, and terminals

| App | Decision |
| --- | --- |
| ChatGPT desktop | Keep for the personal Mac |
| Visual Studio Code | Drop |
| iTerm2 | Drop |

Retain the existing ChatGPT Homebrew cask selection for Mac migration. This
choice adds no Linux package or replacement client. Mac-only app installation
support remains pending; the active Omarchy inventory is unchanged. Existing
installations and legacy host declarations remain until migration.

## USB imaging and HTML conversion

| App | Decision |
| --- | --- |
| balenaEtcher | Keep |
| wkhtmltopdf | Drop |

Etcher uses the reviewed AUR `etcher-bin` package on the Dell. Retain the existing `balenaetcher`
Homebrew cask selection for Mac migration. wkhtmltopdf is excluded from the new
inventory; existing installations and legacy declarations remain until migration.

## Mac hardware utilities

| App | Decision |
| --- | --- |
| CalDigit Docking Utility | Keep for Mac |
| CalDigit Thunderbolt Charging | Keep for Mac |
| Logi Options+ | Keep for Mac |
| Logi Tune | Keep for Mac |

Retain the existing Homebrew cask selections (`caldigit-docking-utility`,
`caldigit-thunderbolt-charging`, `logi-options+`, and `logitune`) for personal Mac
migration. Mac app installation support remains pending; this decision adds no
Linux packages or replacement utilities.

## Reviewed AUR sources on the Dell

The shared inventory marks these packages with `source: aur`; the installer
routes them through `omarchy pkg aur add`, separately from repository packages.
Normal Omarchy/AUR updates own upgrades; chezmoi installs missing packages only.

| Tool | AUR package | Vendor source |
| --- | --- | --- |
| Keybase | `keybase-bin` | Keybase's Debian binary, vendor-maintained recipe |
| rtk | `rtk-bin` | `rtk-ai/rtk` GitHub release binary |
| balenaEtcher | `etcher-bin` | `balena-io/etcher` GitHub release Debian binary |

Recipes, wrapper scripts, and Keybase's post-install hook were inspected before
installation, and source checksums were verified during packaging. These are
community/AUR packages rather than configured repository packages; review recipe
changes during upgrades. The binary recipes avoid global Rust/Node build tools.

Package installation does not log into Keybase, import PGP keys, flash drives,
or initialize rtk's agent hooks. Keybase's vendor post-install hook sets up the
`/keybase` redirector and its permissions; account login remains interactive.

## Mac package triage

Dependency management on the personal Mac moves from Home Manager to Homebrew
plus `mas`, with Nix retained for project dependencies. This section records that pass;
`chezmoi/.chezmoidata/packages.yaml` and the new `mas-apps.yaml` hold the
resulting mappings. Nothing is uninstalled by this decision; the legacy
`brew/.Brewfile` and Home Manager modules remain in place until the Mac's
configuration ownership is separately transferred.

### Legacy `brew/.Brewfile` formulas and taps

None of the following are referenced by any current Nix module, script, or
documented alias, and none were selected in the category reviews above. Drop
them from the new inventory:

`act`, `amazon-ecs-cli`, `asdf`, `aws-sso-util`, `bash-completion`,
`berkeley-db`, `bison`, `crane`, `gnupg` (no macOS package-manager dependency,
unlike pacman on the Dell), `grep` (superseded by `ripgrep`), `mark`,
`marp-cli`, `nvm`, `pipx`, `pnpm`, `prometheus`, `redis`, `pyenv`,
`pyenv-virtualenv`, `pyenv-virtualenvwrapper`, `rbenv`, `ruby-build`,
`ruby-install`, `rustup`, `solargraph` (superseded by the project devShell's
`rubyPackages.solargraph`), `swagger-codegen`, `telnet`, `terraformer`,
`tmux-mem-cpu-load` (tmux already retired in favor of Herdr), `vim`
(superseded by `neovim`), `yarn`, `zsh-completions`, `zsh-syntax-highlighting`
(superseded by the Nix module), `node` and `python@3.8`/`python@3.9` (runtimes
stay project-scoped or generic per the Language runtimes decision above), and
the explicit library/dependency formulas (`openssl@3`, `openssl@1.1`,
`readline`, `xz`, `glib`, `gdk-pixbuf`, `harfbuzz`, `pango`, `librsvg`,
`adwaita-icon-theme`, `webp`, `jpeg-xl`, `automake`, `libyaml`, `gd`, `gdbm`,
`gobject-introspection`, `netpbm`, `gtk4`, `libheif`, `libpq`, `libxml2`,
`libxslt`, `nghttp2`, `libffi`) — Homebrew installs these automatically as
dependencies of whatever formula or cask actually needs them.

Taps dropped accordingly: `ariga/tap`, `aws/tap`, `fugue/regula`,
`heroku/brew`, `kovetskiy/mark`, `pulumi/tap`, `romkatv/gitstatus`,
`sambadevi/powerlevel9k`, `snyk/tap`, `strongdm/comply`, and the implicit
`homebrew/bundle`/`homebrew/services`.

Four taps remain, declared in `packages.yaml`'s `brew_taps`:

| Tap | Why |
| --- | --- |
| `hashicorp/tap` | `terraform` was delisted from homebrew-core for its BUSL relicense |
| `jesseduffield/lazydocker` | `lazydocker` has never been in homebrew-core |
| `terraform-linters/tap` | homebrew-core dropped `tflint`; upstream now ships it as a cask |
| `buo/cask-upgrade` | `brew cu`, used by the Mac's `brew-update` alias in `chezmoi/dot_config/dotfiles/zsh.sh.tmpl` |

A fifth tap, `anomalyco/tap`, supplies OpenCode. The pinned `temurin@21` LTS JRE
needs no tap: it lives in homebrew-cask itself, and the old
`homebrew/cask-versions` tap is retired. Packages from the non-official taps stay
tap-qualified in the inventory (for example `hashicorp/tap/terraform`), because
the bare names no longer resolve. `tflint` is a *cask* in its tap, not a formula.

This Homebrew installation also gates non-official taps behind `brew trust`, but
naming a tap-qualified entry on the command line is itself the grant, so the
installer needs no explicit trust step. `brew cu` is a tap command and is the one
exception; see the status document.

### Installed but previously uncatalogued

A fresh `brew bundle dump` found the legacy `brew/.Brewfile` had drifted badly:
41 casks installed against 26 declared. These were reviewed and decided:

| App | Decision |
| --- | --- |
| Ghostty | Keep — the Mac terminal, whose configuration this repo already manages |
| herdr | Keep — homebrew-core carries it; the Mac was still taking it from Nix |
| Claude Code, Codex, OpenCode CLIs | Keep — already decided above, but the Mac had no mapping at all |
| Claude desktop, Codex desktop | Keep for Mac, alongside the ChatGPT app |
| Telegram | Keep |
| superwhisper | Keep |
| Elgato Stream Deck | Keep |
| Raspberry Pi Imager | Keep for Mac — the cask is `raspberry-pi-imager`; `rpi-imager` does not exist |
| Slack | Drop |
| AeroSpace | Drop |
| Moonlight | Drop |
| SketchUp | Drop |
| MacDown | Drop |
| QLMarkdown | Drop |

`mas` itself joins the inventory: the installer runs `mas install`, so it cannot
keep coming from the Nix profile this migration retires. Thirteen further
uncatalogued casks were already covered by the Drop decisions above (Visual
Studio Code, iTerm2, Figma, Miro, draw.io, DBeaver, Joplin, Zoom, Cloudflare
WARP, OpenVPN Connect, Session Manager plugin, Google Drive, wkhtmltopdf).

Tailscale stays deliberately uncatalogued on the Mac, consistent with the Linux
hosts: its daemon and CLI must stay in version lockstep, so its own updater owns
it. It is currently installed twice, as an App Store app and a Homebrew formula.

### Mac App Store apps

Of the 21 installed App Store apps, 17 are catalogued in the new
`chezmoi/.chezmoidata/mas-apps.yaml`. Excluded: **Kindle Classic** (superseded by
the kept Kindle app), the duplicate **Pages** `361309726` alongside the kept
`409201541`, and **Tailscale** (see above). **Rakuten Cash Back** is kept.
Duplicate Pages and WhatsApp entries look like App Store artifacts.

### Mac Docker backend and identity tools

`colima`, `lima`, `docker-credential-helper`, and `pinentry-mac` join the
inventory as Mac-only formulas, mirroring the retired `darwin.nix` Home Manager
module. Colima remains the Mac Docker backend per the goal doc; `docker`,
`docker-compose`, `docker-buildx`, and `lazydocker` are already shared across
all three personal machines.

### Deferred

`tla-tools` (TLC, SANY, PlusCal translator, TLATeX) has no Homebrew package.
It stays an explicit `brew: null` entry, deferred rather than silently
dropped, same as every other unresolved mapping in this inventory.
