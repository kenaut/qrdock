# qrdock

轻量级跨平台系统操作启动器。通过全局快捷键呼出，快速执行关机、重启、注销、锁屏、睡眠等系统操作。

## 语言

- [English](../README.md)
- [简体中文](zh-CN.md)

## 功能特性

- 通过启动器窗口快速执行系统操作
- 支持全局快捷键呼出启动器
- 内置 7 种界面语言
- 在 Linux 上自动探测桌面环境或窗口管理器（GNOME、KDE Plasma、XFCE、MATE、Cinnamon、i3、Sway、Hyprland、niri 等），并自动选择锁屏、睡眠、关机、重启和注销方式，命令不可用或失败时自动回退
- 集成 Noctalia Shell（Quickshell）：检测到运行中的实例时，优先使用其锁屏和“锁屏后休眠” IPC 动作
- 使用 Lua 配置文件自定义
- 跨平台：支持 Linux 和 Windows

## 支持的系统操作

| 操作 | 说明 |
|------|------|
| 关机 | 关闭系统 |
| 重启 | 重新启动系统 |
| 注销 | 注销当前用户 |
| 锁屏 | 锁定屏幕 |
| 睡眠 | 进入睡眠状态 |

在 Linux 上，qrdock 会自动识别桌面环境或窗口管理器（GNOME、KDE Plasma、XFCE、MATE、Cinnamon、i3、Sway、Hyprland、niri 等），并为其选择可用的锁屏、睡眠、关机、重启和注销方式；如果检测到正在运行的 Noctalia Shell（Quickshell），会优先使用它的锁屏和“锁屏后休眠” IPC 动作。首选命令不可用或执行失败时，会自动回退到 `loginctl`、`systemctl`、`shutdown` 或独立锁屏程序（`swaylock`、`i3lock` 等）。

## 安装

### 从 PyPI 安装

```bash
pip install qrdock
```

### 从源码安装

```bash
git clone https://github.com/kenaut/qrdock.git
cd qrdock
pip install .
```

### 各发行版打包

项目提供多种打包方式，详见 [packaging/](../packaging/) 目录：

- **Arch Linux**：`PKGBUILD`（使用 `makepkg -si` 安装）
- **Fedora/RHEL**：`packaging/rpm/qrdock.spec`（使用 `rpmbuild` 构建）
- **Debian/Ubuntu**：`packaging/deb/`（使用 `dpkg-buildpackage` 构建）
- **Windows**：`packaging/windows/install.bat`（交互式安装脚本）

## 使用

启动 qrdock：

```bash
qrdock
```

首次启动会弹出语言选择窗口，选择后自动创建配置文件。

### 命令行参数

| 参数 | 说明 |
|------|------|
| `-l`, `--language` | 弹出窗口选择界面语言，并写入配置文件 |

### 切换语言

有两种方式切换界面语言：

1. 运行 `qrdock -l` 弹出语言选择窗口，选择语言后写入配置文件。
2. 直接编辑配置文件，修改 `language` 字段。

### 配置文件

配置文件位于用户配置目录：

- **Linux**：`~/.config/qrdock/config.lua`（或 `$XDG_CONFIG_HOME/qrdock/config.lua`）
- **Windows**：`%APPDATA%\qrdock\config.lua`

配置格式（Lua）：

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

`hotkeys` 映射将按键绑定到动作。当启动器窗口获得焦点时，按下绑定的按键会立即执行对应动作。

## 部署全局快捷键

要为 qrdock 绑定全局快捷键呼出，需要在你的桌面环境或窗口管理器中，将某个按键组合绑定到 `qrdock` 命令。以下示例使用 `Super+Space` 作为快捷键，你可以按需调整。

### Windows

1. 在桌面右键，选择 **新建 > 快捷方式**。
2. 目标位置填写 `qrdock.exe` 的完整路径（全局安装通常在 `%APPDATA%\Python\Scripts\qrdock.exe`；虚拟环境安装在 `.venv\Scripts\qrdock.exe`）。
3. 命名快捷方式，然后右键选择 **属性**。
4. 在 **快捷方式** 选项卡中，点击 **快捷键** 输入框，按下 `Ctrl+Alt+Q`（或任意组合键）。
5. 点击 **确定**。此后即可在任何地方用该快捷键呼出 qrdock。

### GNOME

使用 `gsettings` 绑定自定义快捷键：

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding '<Super>space'
```

也可以使用 **设置 > 键盘 > 键盘快捷键 > 查看及自定义快捷键 > 自定义快捷键**，添加一个命令为 `qrdock` 的新快捷键。

### KDE Plasma

1. 打开 **系统设置 > 快捷键**。
2. 点击 **新建 > 全局快捷键 > 命令/URL**。
3. 命名为 `qrdock`，命令设置为 `qrdock`。
4. 在 **触发器** 选项卡中，点击 **自定义**，按下 `Meta+Space`（或你偏好的组合键）。
5. 点击 **应用**。

### Cinnamon

1. 打开 **系统设置 > 键盘 > 快捷键**。
2. 选择 **自定义快捷键** 分类，点击 **添加自定义快捷键**。
3. 名称设为 `qrdock`，命令设为 `qrdock`，键盘快捷键设为 `Super+Space`。
4. 点击 **添加**。

### XFCE

1. 打开 **设置 > 键盘 > 应用程序快捷键**。
2. 点击 **添加**，命令输入 `qrdock`，点击 **确定**。
3. 提示时按下想要的组合键（如 `Super+Space`）。

### LXQt

1. 打开 **偏好设置 > LXQt 设置 > 快捷键**。
2. 点击 **添加**，命令输入 `qrdock`。
3. 按下想要的组合键（如 `Super+Space`），点击 **确定**。

### niri

在 niri 配置文件中添加（`~/.config/niri/config.kdl`）：

```kdl
binds {
    Mod+Space { spawn "qrdock"; }
}
```

### Hyprland

在 Hyprland 配置文件中添加（`~/.config/hypr/hyprland.conf`）：

```conf
bind = SUPER, SPACE, exec, qrdock
```

### Sway

在 Sway 配置文件中添加（`~/.config/sway/config`）：

```conf
bindsym $mod+space exec qrdock
```

### i3

在 i3 配置文件中添加（`~/.config/i3/config`）：

```conf
bindsym $mod+space exec qrdock
```

## 开发

### 环境准备

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 运行测试

```bash
python -m unittest discover -s tests
```

### 发布

1. 更新 `pyproject.toml` 中的 `version`，并同步 `PKGBUILD`、`packaging/deb/debian/changelog`、`packaging/rpm/qrdock.spec` 中的版本号
2. 运行 `scripts/release.sh`

脚本会运行测试、提交待提交的改动、创建版本标签并推送分支与标签，然后触发 GitHub Actions 发布工作流构建发行包并创建 GitHub Release。可选的 PyPI 自动发布配置见 [packaging/pypi/README.md](../packaging/pypi/README.md)。

## 许可证

本项目使用 MIT 许可证，详见 [LICENSE](../LICENSE)。
