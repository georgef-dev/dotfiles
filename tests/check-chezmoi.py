#!/usr/bin/env python3
"""Render every profile and exercise the Omarchy apply without installing packages."""
import argparse
import hashlib
import io
import json
import os
import shlex
from pathlib import Path
import subprocess
import tempfile
import tomllib
import tarfile

REPO = Path(__file__).resolve().parents[1]


def run(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, capture_output=True, **kwargs)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--profile', action='append', choices=('omarchy', 'personal-mac', 'dev-vm', 'work-mac'))
profiles = parser.parse_args().profile or ('omarchy', 'personal-mac', 'dev-vm', 'work-mac')

for profile in profiles:
    with tempfile.TemporaryDirectory(prefix='dotfiles-chezmoi-') as directory:
        root = Path(directory)
        home = root / 'home'
        home.mkdir()
        config = root / 'chezmoi.toml'
        config.write_text(f'''sourceDir = "{REPO}"
[data]
profile = "{profile}"
gitName = "Test User"
gitEmail = "test@example.com"
gitSigningKey = ""
''')
        # Exercise archive deployment without network access or third-party code.
        archive = root / 'navigation.tar.gz'
        with tarfile.open(archive, 'w:gz') as tar:
            manifest = b'id = "vim-herdr-navigation"\n'
            member = tarfile.TarInfo('fixture/herdr-plugin.toml')
            member.size = len(manifest)
            tar.addfile(member, io.BytesIO(manifest))
        override = json.dumps({'herdr_navigation': {
            'url': archive.as_uri(), 'sha256': hashlib.sha256(archive.read_bytes()).hexdigest()}})
        args = ('chezmoi', '--cache', str(root / 'cache'), '--override-data', override, '--config', str(config), '--destination', str(home),
                '--persistent-state', str(root / 'state.boltdb'))
        script = run(*args, 'execute-template', input=(
            REPO / 'chezmoi/run_onchange_before_install-packages.sh.tmpl').read_text()).stdout
        script_path = root / 'install.sh'
        script_path.write_text(script)
        run('shellcheck', str(script_path))
        managed = run(*args, 'managed').stdout
        data = json.loads(run(*args, 'data').stdout)
        # Which targets each profile has taken over, mirroring .chezmoiignore.
        # Everything a profile does not own must stay unmanaged, including the
        # parent DIRECTORY: a managed parent is created empty on a host whose
        # configuration must stay untouched. Move an entry here only when that
        # host's ownership has actually been transferred.
        every_target = {'Work', '.bashrc', '.zshrc', '.p10k.zsh', '.config/dotfiles', '.config/git',
                        '.config/herdr', '.config/mise', '.config/nix', '.config/nvim',
                        '.config/ghostty', '.config/omarchy'}
        owned = {
            'omarchy': every_target - {'.zshrc', '.p10k.zsh', '.config/nvim', '.config/ghostty'},
            'personal-mac': {'Work', '.zshrc', '.p10k.zsh', '.config/dotfiles', '.config/git',
                              '.config/herdr', '.config/nix', '.config/nvim', '.config/ghostty'},
            'dev-vm': set(),
            'work-mac': set(),
        }[profile]
        entries = set(managed.split())
        for target in every_target:
            if target in owned:
                assert target in entries, f'{profile} should manage {target}'
            else:
                assert target not in entries, f'{profile} must not manage {target}'
                assert not [e for e in entries if e.startswith(target + '/')], target

        # Each host deploys only the fragment its own shell reads.
        wants_bash = profile == 'omarchy'
        wants_zsh = profile == 'personal-mac'
        assert ('.config/dotfiles/bash.sh' in entries) == wants_bash, profile
        assert ('.config/dotfiles/zsh.sh' in entries) == wants_zsh, profile

        if profile == 'personal-mac':
            mac_herdr = tomllib.loads(run(*args, 'cat', str(home / '.config/herdr/config.toml')).stdout)
            assert mac_herdr['theme']['name'] == 'dracula'
            rc = run(*args, 'cat', str(home / '.zshrc')).stdout
            # Assert against code only. Every one of these phrases also appears
            # in a comment, so matching the whole file proves nothing.
            body = [ln for ln in rc.splitlines()
                    if ln.strip() and not ln.lstrip().startswith('#')]
            code = '\n'.join(body)
            # Anything printing before p10k's instant prompt disables it.
            assert 'p10k-instant-prompt' in body[0], body[0]
            # Homebrew is not in /etc/paths on the Mac, so without this eval
            # nothing installed by brew is on PATH, chezmoi and brew included.
            assert [ln for ln in body
                    if 'brew shellenv' in ln and ln.lstrip().startswith('eval')], \
                'the rc must evaluate brew shellenv to put Homebrew on PATH'
            # Nix still wins collisions until the PATH handover is done.
            assert code.index('.nix-profile/bin') > code.index('brew shellenv')
            # Syntax highlighting wraps the widgets the other plugins install,
            # so it has to be sourced after them.
            assert code.index('zsh-syntax-highlighting') > code.index('zsh-autosuggestions')
            for fragment in ('.config/dotfiles/zsh.sh', '.config/dotfiles/zsh-cleanup.sh',
                              '.config/dotfiles/shared.sh'):
                text = run(*args, 'cat', str(home / fragment)).stdout
                target = root / Path(fragment).name
                target.write_text(text)
                # shellcheck has no zsh mode and misparses `&!`; zsh -n is the check.
                run('zsh', '-n', str(target))
            rc_file = root / 'zshrc'
            rc_file.write_text(rc)
            run('zsh', '-n', str(rc_file))
        if profile in ('dev-vm', 'work-mac'):
            result = subprocess.run(('sh', str(script_path)), capture_output=True, text=True)
            assert result.returncode == 1 and 'not migrated' in result.stderr
        elif profile == 'personal-mac':
            # Stub brew/mas/uname so the real install script runs, with its exact
            # commands captured, never touching this machine's actual packages.
            bin_dir = root / 'bin'
            bin_dir.mkdir()
            brew_log = root / 'brew-calls'
            mas_log = root / 'mas-calls'
            (bin_dir / 'brew').write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{brew_log}"\n')
            # Exit 1 to prove one unavailable app cannot abort the remaining ones.
            (bin_dir / 'mas').write_text(
                f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{mas_log}"\nexit 1\n')
            (bin_dir / 'uname').write_text('#!/bin/sh\necho Darwin\n')
            for name in ('brew', 'mas', 'uname'):
                (bin_dir / name).chmod(0o755)
            env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}')
            run('sh', str(script_path), env=env)
            brew_calls = brew_log.read_text().splitlines()
            # The inventory may only ever add. Removing an entry must not uninstall.
            assert not [c for c in brew_calls
                        if c.split()[0] in {'uninstall', 'remove', 'rm', 'untap', 'autoremove'}]
            assert 'cleanup' not in brew_log.read_text()
            taps = {c.split()[1] for c in brew_calls if c.startswith('tap ')}
            assert taps == {'hashicorp/tap', 'jesseduffield/lazydocker', 'terraform-linters/tap',
                            'anomalyco/tap', 'buo/cask-upgrade'}
            installs = [c for c in brew_calls if c.startswith('install')]
            manual_casks = {'logi-options+', 'logitune'}
            # The stub `brew` always exits 0, so the presence probe below always
            # reports "already installed" and the guarded install never runs.
            # That is fine here: this harness only proves the manual-installer
            # casks are kept out of the batched call and are each probed first.
            assert len(installs) == 2, 'formulas and ordinary casks each install in one batched call'
            formulas = next(c for c in installs if not c.startswith('install --cask')).split()[1:]
            casks = next(c for c in installs if c.startswith('install --cask')).split()[2:]
            # A manual-installer cask must never join the batched cask call.
            assert not manual_casks & set(casks)
            probed = {c.split()[2] for c in brew_calls if c.startswith('list --cask')}
            assert manual_casks <= probed, \
                'each manual-installer cask needs a `brew list --cask` presence probe'
            # Every tap-qualified entry needs its tap declared, or brew cannot find it.
            for name in formulas + casks:
                if '/' in name:
                    assert name.rsplit('/', 1)[0] in taps, name
            # Entries outside homebrew-core must stay tap-qualified.
            assert 'hashicorp/tap/terraform' in formulas and 'terraform' not in formulas
            assert 'jesseduffield/lazydocker/lazydocker' in formulas
            assert 'terraform-linters/tap/tflint' in casks and 'tflint' not in casks
            # mas and herdr must come from the inventory, not the retiring Nix profile.
            assert {'mas', 'herdr'} <= set(formulas)
            # Cask-only entries must never land in the formula batch.
            assert not {'temurin@21', 'ghostty', 'claude-code'} & set(formulas)
            mas_calls = mas_log.read_text().splitlines()
            assert len(mas_calls) == len(data['mas_apps']), 'one mas install per inventory app'
        else:
            # Install scripts require the actual target OS. Other platforms only render.
            os_release = Path('/etc/os-release')
            if os_release.exists() and 'ID=omarchy' in os_release.read_text():
                bin_dir = root / 'bin'
                bin_dir.mkdir()
                log = root / 'package-calls'
                plugin_log = root / 'plugin-calls'
                theme_log = root / 'theme-calls'
                stub = bin_dir / 'omarchy'
                stub.write_text('#!/bin/sh\ncase "$1" in\n'
                                'pkg) printf "%s\\n" "$*" >> "$PACKAGE_LOG" ;;\n'
                                'theme) printf "%s\\n" "$*" >> "$THEME_LOG" ;;\n'
                                '*) exit 1 ;;\nesac\n')
                stub.chmod(0o755)
                herdr_stub = bin_dir / 'herdr'
                herdr_stub.write_text('#!/bin/sh\nset -eu\ntest -f "$3/herdr-plugin.toml"\nprintf "%s\\n" "$*" >> "$PLUGIN_LOG"\n')
                herdr_stub.chmod(0o755)
                env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}',
                           PACKAGE_LOG=str(log), PLUGIN_LOG=str(plugin_log), THEME_LOG=str(theme_log))
                run(*args, 'apply', env=env)
                git_config = home / '.config/git/config'
                assert run('git', 'config', '--file', str(git_config), 'user.email').stdout.strip() == 'test@example.com'
                assert run('git', 'config', '--file', str(git_config), 'init.defaultBranch').stdout.strip() == 'main'
                run('bash', '-n', str(home / '.bashrc'))
                run(*args, 'apply', env=env)
                calls = log.read_text().splitlines()
                assert len(calls) == 2, 'expected one repository and one AUR call across apply/reapply'
                assert calls[0].startswith('pkg add ')
                assert not theme_log.exists(), 'default apply must preserve the selected Omarchy theme'
                assert '.config/omarchy/themes/dracula/colors.toml' not in entries
                palette = run(*args, 'execute-template', input=(
                    REPO / 'chezmoi/dot_config/omarchy/themes/dracula/colors.toml.tmpl').read_text()).stdout
                colors = tomllib.loads(palette)
                # Opt-in must still manage the palette and invoke the supported theme command.
                pinned_config = root / 'pinned.toml'
                pinned_config.write_text(config.read_text() + '\n[data.preferences]\nmanage_omarchy_theme = true\n')
                pinned_args = (*args, '--config', str(pinned_config))
                assert '.config/omarchy/themes/dracula/colors.toml' in run(*pinned_args, 'managed').stdout
                pinned_herdr = tomllib.loads(run(*pinned_args, 'cat', str(home / '.config/herdr/config.toml')).stdout)
                assert pinned_herdr['theme']['name'] == 'dracula'
                pinned_script = root / 'pinned-theme.sh'
                pinned_script.write_text(run(*pinned_args, 'execute-template', input=(
                    REPO / 'chezmoi/run_onchange_after_zz-theme.sh.tmpl').read_text()).stdout)
                run('shellcheck', str(pinned_script))
                run('sh', str(pinned_script), env=env)
                assert theme_log.read_text().splitlines() == ['theme set dracula']
                theme_log.unlink()
                assert colors['background'] == '#222430'
                assert colors['accent'] == '#bd93f9'
                ghostty = (home / '.config/dotfiles/ghostty-theme').read_text()
                assert f"background = {colors['background']}" in ghostty
                assert 'palette = 4=' + colors['blue'] in ghostty
                assert '.config/ghostty/config' not in managed
                # Exercise Omarchy's real renderer in isolated state, never live config.
                staged = home / '.local/state/omarchy/current/next-theme'
                staged.mkdir(parents=True)
                (staged / 'colors.toml').write_text(palette)
                run('/usr/share/omarchy/bin/omarchy-theme-set-templates',
                    env=dict(os.environ, HOME=str(home), OMARCHY_PATH='/usr/share/omarchy'))
                generated = (staged / 'ghostty.conf').read_text()
                assert colors['background'] in generated and '{{' not in generated
                shared = home / '.config/dotfiles/shared.sh'
                run('shellcheck', str(shared))
                run('sh', '-n', str(shared))
                aliases = run('bash', '--noprofile', '--norc', '-c',
                              'source "$1"; alias tf; alias rebasemain; printf "%s\\n" "$EDITOR"',
                              'bash', str(shared)).stdout
                assert 'terraform' in aliases and 'git rebase origin/main' in aliases and 'nvim' in aliases
                # Exercise actual alias expansion and paths with spaces, not only definitions.
                listing = root / 'listing with spaces'
                listing.mkdir()
                (listing / '.hidden').write_text('')
                (listing / 'visible').write_text('')
                result = run('bash', '--noprofile', '--norc', '-c',
                             """shopt -s expand_aliases; source "$1"; eval 'la "$2"'""",
                             'bash', str(shared), str(listing)).stdout
                assert '.hidden' in result and 'visible' in result
                assert not {'matrix', 'inv', 'gst', 'la'} - set(data['preferences']['aliases'])
                # The Mac must not redefine these shared aliases later in its Zsh fragment.
                zsh_source = (REPO / 'chezmoi/dot_config/dotfiles/zsh.sh.tmpl').read_text()
                assert not [line for line in zsh_source.splitlines() if line.startswith('alias ')]
                for needs_sudo in (0, 1):
                    result = run('bash', '--noprofile', '--norc', '-c',
                                 'source "$1"; docker() { printf "docker:%s\\n" "$*"; }; '
                                 'sudo() { printf "sudo:"; "$@"; }; '
                                 'need=$2; omarchy-sudo-docker() { return "$need"; }; '
                                 'dps', 'bash', str(shared), str(needs_sudo)).stdout
                    assert result.startswith('sudo:docker:' if needs_sudo == 0 else 'docker:')
                    assert '--format table {{.ID}}' in result
                assert calls[1] == 'pkg aur add keybase-bin rtk-bin etcher-bin tla-tools'
                assert not {'keybase-bin', 'rtk-bin', 'etcher-bin', 'tla-tools'} & set(calls[0].split())
                assert 'jre21-openjdk' in calls[0].split(), 'TLC needs its pinned LTS JRE'
                # The always-run directory safety check is intentionally shown as a script.
                drift = run(*args, 'diff', '--exclude', 'scripts', '--no-pager', env=env).stdout
                assert drift == '', drift
                assert len(plugin_log.read_text().splitlines()) == 3, 'plugin setup reran on unchanged apply'
                herdr_dir = home / '.config/herdr'
                settings = tomllib.loads((herdr_dir / 'config.toml').read_text())
                disabled = tomllib.loads((home / '.config/mise/config.toml').read_text())['settings']['disable_tools']
                assert 'gh' in disabled
                assert not {'claude', 'codex', 'opencode'} & set(disabled), 'keep the selected Omarchy AI tools enabled'
                assert settings['theme']['name'] == 'terminal', 'Herdr should follow the Omarchy terminal palette'
                assert settings['theme']['custom']['surface_dim'] == 'black'
                assert settings['keys']['prefix'] == 'ctrl+s'
                assert settings['keys']['goto'] == 'prefix+alt+g', 'pane search must not shadow lazygit'
                lazygit_command = next(entry for entry in settings['keys']['command'] if entry['key'] == 'prefix+g')
                assert lazygit_command['type'] == 'popup'
                assert shlex.split(lazygit_command['command']) == [str(REPO / 'herdr/lazygit/open.sh')]
                workspace_command = next(entry['command'] for entry in settings['keys']['command'] if entry['key'] == 'prefix+v')
                assert shlex.split(workspace_command) == ['python3', str(REPO / 'herdr/workspace/open.py')]
                assert settings['experimental']['pane_history'] is False
                assert '/Users/' not in (herdr_dir / 'config.toml').read_text()
                assert not herdr_dir.is_symlink()
                assert (home / '.local/share/dotfiles/herdr/vim-herdr-navigation/herdr-plugin.toml').is_file()
                assert '.config/nvim' not in managed, 'Neovim must remain unmanaged'
                run('herdr', 'config', 'check', env=dict(os.environ, HERDR_CONFIG_PATH=str(herdr_dir / 'config.toml')))
                state = herdr_dir / 'session.json'
                state.write_text('unmanaged-runtime-state')
                run(*args, 'apply', env=env)
                assert state.read_text() == 'unmanaged-runtime-state'
                prompt = run('bash', '--noprofile', '--norc', '-c',
                             'PROMPT_COMMAND=(existing_hook); source "$1"; source "$1"; declare -p PROMPT_COMMAND',
                             'bash', str(home / '.config/dotfiles/bash.sh')).stdout
                assert 'existing_hook' in prompt and prompt.count('_dotfiles_herdr_sidebar_prompt') == 1
                python_stub = bin_dir / 'python3'
                python_stub.write_text('#!/bin/sh\nsleep 0.2\n')
                python_stub.chmod(0o755)
                jobs = run('bash', '--noprofile', '--norc', '-c',
                           'set -m; source "$1"; HERDR_PANE_ID=test; _dotfiles_herdr_sidebar_prompt; jobs -p',
                           'bash', str(home / '.config/dotfiles/bash.sh'), env=env).stdout
                assert jobs == '', 'sidebar refresh must not remain in the interactive job table'
                # A folded directory must fail before modifying its target.
                runtime = root / 'runtime'
                herdr_dir.rename(runtime)
                herdr_dir.symlink_to(runtime, target_is_directory=True)
                result = subprocess.run((*args, 'apply'), env=env, capture_output=True, text=True)
                assert result.returncode != 0 and 'symlink' in result.stderr
                assert state.read_text() == 'unmanaged-runtime-state'
        print(f'{profile}: passed')
