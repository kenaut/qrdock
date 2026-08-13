# qrdock

輕量級跨平台系統操作啟動器。透過全域快速鍵呼出，快速執行關機、重新啟動、登出、鎖定螢幕、睡眠等系統操作。

## 語言

- [English](../README.md)
- [简体中文](zh-CN.md)
- [繁體中文](zh-TW.md)
- [日本語](ja.md)
- [한국어](ko.md)
- [Español](es.md)
- [Українська](uk.md)

## 功能特性

- 透過啟動器視窗快速執行系統操作
- 支援全域快速鍵呼出啟動器
- 內建 7 種語言
- 使用 Lua 設定檔自訂
- 跨平台：支援 Linux 和 Windows

## 支援的系統操作

| 操作 | 說明 |
|------|------|
| 關機 | 關閉系統 |
| 重新啟動 | 重新啟動系統 |
| 登出 | 登出目前使用者 |
| 鎖定螢幕 | 鎖定螢幕 |
| 睡眠 | 進入睡眠狀態 |

## 安裝

### 從 PyPI 安裝

```bash
pip install qrdock
```

### 從原始碼安裝

```bash
git clone https://github.com/kenaut/qrdock.git
cd qrdock
pip install .
```

### 各發行版打包

專案提供多種打包方式，詳見 [packaging/](../packaging/) 目錄：

- **Arch Linux**：`PKGBUILD`（使用 `makepkg -si` 安裝）
- **Fedora/RHEL**：`packaging/rpm/qrdock.spec`（使用 `rpmbuild` 建置）
- **Debian/Ubuntu**：`packaging/deb/`（使用 `dpkg-buildpackage` 建置）
- **Windows**：`packaging/windows/install.bat`（互動式安裝指令碼）

## 使用

啟動 qrdock：

```bash
qrdock
```

首次啟動會彈出語言選擇視窗，選擇後自動建立設定檔。

### 命令列參數

| 參數 | 說明 |
|------|------|
| `-l`, `--language` | 彈出視窗選擇介面語言，並寫入設定檔 |

### 切換語言

有兩種方式切換介面語言：

1. 執行 `qrdock -l` 彈出語言選擇視窗，選擇語言後寫入設定檔。
2. 直接編輯設定檔，修改 `language` 欄位。

### 設定檔

設定檔位於使用者設定目錄：

- **Linux**：`~/.config/qrdock/config.lua`（或 `$XDG_CONFIG_HOME/qrdock/config.lua`）
- **Windows**：`%APPDATA%\qrdock\config.lua`

設定格式（Lua）：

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

`hotkeys` 對應將按鍵綁定到動作。當啟動器視窗取得焦點時，按下綁定的按鍵會立即執行對應動作。

## 部署全域快速鍵

要為 qrdock 綁定全域快速鍵呼出，需要在你的桌面環境或視窗管理器中，將某個按鍵組合綁定到 `qrdock` 命令。以下範例使用 `Super+Space` 作為快速鍵，你可以依需求調整。

### Windows

1. 在桌面按右鍵，選擇 **新增 > 捷徑**。
2. 目標位置填寫 `qrdock.exe` 的完整路徑（全域安裝通常在 `%APPDATA%\Python\Scripts\qrdock.exe`；虛擬環境安裝在 `.venv\Scripts\qrdock.exe`）。
3. 命名捷徑，然後按右鍵選擇 **內容**。
4. 在 **捷徑** 索引標籤中，點擊 **快速鍵** 輸入框，按下 `Ctrl+Alt+Q`（或任意組合鍵）。
5. 點擊 **確定**。之後即可在任何地方用該快速鍵呼出 qrdock。

### GNOME

使用 `gsettings` 綁定自訂快速鍵：

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding '<Super>space'
```

也可以使用 **設定 > 鍵盤 > 鍵盤快速鍵 > 檢視及自訂快速鍵 > 自訂快速鍵**，新增一個命令為 `qrdock` 的新快速鍵。

### KDE Plasma

1. 開啟 **系統設定 > 快速鍵**。
2. 點擊 **新增 > 全域快速鍵 > 命令/URL**。
3. 命名為 `qrdock`，命令設定為 `qrdock`。
4. 在 **觸發器** 索引標籤中，點擊 **自訂**，按下 `Meta+Space`（或你偏好的組合鍵）。
5. 點擊 **套用**。

### Cinnamon

1. 開啟 **系統設定 > 鍵盤 > 快速鍵**。
2. 選擇 **自訂快速鍵** 分類，點擊 **新增自訂快速鍵**。
3. 名稱設為 `qrdock`，命令設為 `qrdock`，鍵盤快速鍵設為 `Super+Space`。
4. 點擊 **新增**。

### XFCE

1. 開啟 **設定 > 鍵盤 > 應用程式快速鍵**。
2. 點擊 **新增**，命令輸入 `qrdock`，點擊 **確定**。
3. 提示時按下想要的組合鍵（如 `Super+Space`）。

### LXQt

1. 開啟 **偏好設定 > LXQt 設定 > 快速鍵**。
2. 點擊 **新增**，命令輸入 `qrdock`。
3. 按下想要的組合鍵（如 `Super+Space`），點擊 **確定**。

### niri

在 niri 設定檔中新增（`~/.config/niri/config.kdl`）：

```kdl
binds {
    Mod+Space { spawn "qrdock"; }
}
```

### Hyprland

在 Hyprland 設定檔中新增（`~/.config/hypr/hyprland.conf`）：

```conf
bind = SUPER, SPACE, exec, qrdock
```

### Sway

在 Sway 設定檔中新增（`~/.config/sway/config`）：

```conf
bindsym $mod+space exec qrdock
```

### i3

在 i3 設定檔中新增（`~/.config/i3/config`）：

```conf
bindsym $mod+space exec qrdock
```

## 開發

### 環境準備

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 執行測試

```bash
python -m pytest
```

## 授權

本專案使用 MIT 授權，詳見 [LICENSE](../LICENSE)。
