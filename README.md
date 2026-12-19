# qrdock

A lightweight cross-platform system action launcher. Launch it with a global hotkey to quickly perform system actions such as shutdown, reboot, logout, lock screen, and suspend.

## Languages

- [English](README.md)
- [简体中文](docs/zh-CN.md)

## Features

- Quick access to system actions via a launcher window
- Global hotkey support to summon the launcher
- 7 built-in UI languages
- Automatic detection of the desktop environment or window manager on Linux (GNOME, KDE Plasma, XFCE, MATE, Cinnamon, i3, Sway, Hyprland, niri, ...), with automatic fallback when a lock, suspend, power, or logout command is unavailable or fails
- Noctalia Shell (Quickshell) integration: uses its lock screen and lock-and-suspend IPC actions when it is running
- Configurable via a Lua configuration file
- Cross-platform: Linux and Windows

## Supported Actions

| Action   | Description        |
|----------|--------------------|
| Shutdown | Power off the system |
| Reboot   | Restart the system  |
| Log Out  | Log out the current user |
| Lock     | Lock the screen     |
| Suspend  | Suspend the system  |

On Linux, qrdock detects the desktop environment or window manager (GNOME, KDE Plasma, XFCE, MATE, Cinnamon, i3, Sway, Hyprland, niri, ...) and automatically picks an available method for locking, suspending, shutting down, rebooting, and logging out. If a Noctalia Shell (Quickshell) instance is running, its lock screen and lock-and-suspend IPC actions are preferred. If the preferred command is unavailable or fails, it falls back to alternatives such as `loginctl`, `systemctl`, `shutdown`, and standalone lockers (`swaylock`, `i3lock`, ...).

## Installation

### From PyPI

```bash
pip install qrdock
```

### From Source

```bash
git clone https://github.com/kenaut/qrdock.git
cd qrdock
pip install .
```

### Distribution Packages

The project provides packaging for several platforms, see the [packaging/](packaging/) directory:

- **Arch Linux**: `PKGBUILD` (install with `makepkg -si`)
- **Fedora/RHEL**: `packaging/rpm/qrdock.spec` (build with `rpmbuild`)
- **Debian/Ubuntu**: `packaging/deb/` (build with `dpkg-buildpackage`)
- **Windows**: `packaging/windows/install.bat` (interactive installer)

## Usage

Start qrdock:

```bash
qrdock
```

On first launch, a language selection dialog appears. After choosing a language, the configuration file is created automatically.

### Command Line Options

| Option              | Description                                        |
|---------------------|----------------------------------------------------|
| `-l`, `--language`  | Open the language selection dialog and write the choice to the config file |

### Switching Language

There are two ways to switch the interface language:

1. Run `qrdock -l` to open the language selection dialog, pick a language, and it is saved to the config file.
2. Edit the config file directly and change the `language` field.

### Configuration File

The config file is located in the user config directory:

- **Linux**: `~/.config/qrdock/config.lua` (or `$XDG_CONFIG_HOME/qrdock/config.lua`)
- **Windows**: `%APPDATA%\qrdock\config.lua`

Config format (Lua):

```lua
return {
    language = "zh_CN",
    hotkeys = {
        lock = "L",
        suspend = "S",
        logout = "O",
        reboot = "R",
        shutdown = "Q",
    },
}
```

The `hotkeys` map binds keys to actions. While the launcher window is focused, pressing a bound key executes the corresponding action immediately.

## Deploying a Global Hotkey

To summon qrdock with a global hotkey, bind a key combination to the `qrdock` command in your desktop environment or window manager. The examples below use `Super+Space` as the hotkey; adjust to your preference.

### Windows

1. Right-click on the desktop and select **New > Shortcut**.
2. Set the target to the full path of `qrdock.exe` (for a global install, typically `%APPDATA%\Python\Scripts\qrdock.exe`; for a venv install, `.venv\Scripts\qrdock.exe`).
3. Name the shortcut, then right-click it and select **Properties**.
4. In the **Shortcut** tab, click the **Shortcut key** field and press `Ctrl+Alt+Q` (or any combination you like).
5. Click **OK**. The hotkey now launches qrdock from anywhere.

### GNOME

Use `gsettings` to bind a custom shortcut:

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding '<Super>space'
```

Alternatively, use **Settings > Keyboard > Keyboard Shortcuts > View and Customize Shortcuts > Custom Shortcuts** and add a new shortcut with command `qrdock`.

### KDE Plasma

1. Open **System Settings > Shortcuts**.
2. Click **Add New > Global Shortcut > Command/URL**.
3. Name it `qrdock` and set the command to `qrdock`.
4. In the **Trigger** tab, click **Custom** and press `Meta+Space` (or your preferred combination).
5. Click **Apply**.

### Cinnamon

1. Open **System Settings > Keyboard > Shortcuts**.
2. Select the **Custom Shortcuts** category and click **Add Custom Shortcut**.
3. Set the name to `qrdock`, the command to `qrdock`, and the keyboard shortcut to `Super+Space`.
4. Click **Add**.

### XFCE

1. Open **Settings > Keyboard > Application Shortcuts**.
2. Click **Add**, enter `qrdock` as the command, and click **OK**.
3. When prompted, press the desired key combination (e.g. `Super+Space`).

### LXQt

1. Open **Preferences > LXQt Settings > Shortcut Keys**.
2. Click **Add**, enter `qrdock` as the command.
3. Press the desired key combination (e.g. `Super+Space`) and click **OK**.

### niri

Add the following to your niri config file (`~/.config/niri/config.kdl`):

```kdl
binds {
    Mod+Space { spawn "qrdock"; }
}
```

### Hyprland

Add the following to your Hyprland config file (`~/.config/hypr/hyprland.conf`):

```conf
bind = SUPER, SPACE, exec, qrdock
```

### Sway

Add the following to your Sway config file (`~/.config/sway/config`):

```conf
bindsym $mod+space exec qrdock
```

### i3

Add the following to your i3 config file (`~/.config/i3/config`):

```conf
bindsym $mod+space exec qrdock
```

## Development

### Environment Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Running Tests

```bash
python -m unittest discover -s tests
```

### Releasing

1. Update `version` in `pyproject.toml` and the package manifests (`PKGBUILD`, `packaging/deb/debian/changelog`, `packaging/rpm/qrdock.spec`).
2. Run `scripts/release.sh`.

The script runs the tests, commits pending changes, creates the version tag, pushes the branch and tag, and triggers the GitHub Actions release workflow to build the distributions and create the GitHub release. See [packaging/pypi/README.md](packaging/pypi/README.md) for optional PyPI publishing setup.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
