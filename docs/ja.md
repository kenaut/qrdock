# qrdock

軽量なクロスプラットフォームのシステム操作ランチャーです。グローバルホットキーで呼び出し、シャットダウン、再起動、ログアウト、画面ロック、スリープなどのシステム操作をすばやく実行できます。

## 言語

- [English](../README.md)
- [简体中文](zh-CN.md)
- [繁體中文](zh-TW.md)
- [日本語](ja.md)
- [한국어](ko.md)
- [Español](es.md)
- [Українська](uk.md)

## 機能

- ランチャーウィンドウからシステム操作をすばやく実行
- グローバルホットキーでランチャーを呼び出し
- 7 言語を内蔵
- Lua 設定ファイルでカスタマイズ可能
- クロスプラットフォーム: Linux と Windows に対応

## 対応するシステム操作

| 操作 | 説明 |
|------|------|
| シャットダウン | システムを終了 |
| 再起動 | システムを再起動 |
| ログアウト | 現在のユーザーをログアウト |
| 画面ロック | 画面をロック |
| スリープ | スリープ状態にする |

## インストール

### PyPI から

```bash
pip install qrdock
```

### ソースから

```bash
git clone https://github.com/kenaut/qrdock.git
cd qrdock
pip install .
```

### 各ディストリビューションのパッケージ

プロジェクトは複数のプラットフォーム向けのパッケージを提供しています。詳細は [packaging/](../packaging/) ディレクトリを参照してください:

- **Arch Linux**: `PKGBUILD`（`makepkg -si` でインストール）
- **Fedora/RHEL**: `packaging/rpm/qrdock.spec`（`rpmbuild` でビルド）
- **Debian/Ubuntu**: `packaging/deb/`（`dpkg-buildpackage` でビルド）
- **Windows**: `packaging/windows/install.bat`（対話式インストーラー）

## 使い方

qrdock を起動:

```bash
qrdock
```

初回起動時に言語選択ダイアログが表示されます。言語を選択すると、設定ファイルが自動的に作成されます。

### コマンドラインオプション

| オプション | 説明 |
|------------|------|
| `-l`, `--language` | 言語選択ダイアログを開き、選択内容を設定ファイルに書き込む |

### 言語の切り替え

インターフェース言語を切り替える方法は 2 つあります:

1. `qrdock -l` を実行して言語選択ダイアログを開き、言語を選択すると設定ファイルに書き込まれます。
2. 設定ファイルを直接編集し、`language` フィールドを変更します。

### 設定ファイル

設定ファイルはユーザー設定ディレクトリにあります:

- **Linux**: `~/.config/qrdock/config.lua`（または `$XDG_CONFIG_HOME/qrdock/config.lua`）
- **Windows**: `%APPDATA%\qrdock\config.lua`

設定形式（Lua）:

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

`hotkeys` マッピングはキーをアクションにバインドします。ランチャーウィンドウがフォーカスされているとき、バインドされたキーを押すと対応するアクションが即座に実行されます。

## グローバルホットキーの設定

qrdock をグローバルホットキーで呼び出すには、デスクトップ環境またはウィンドウマネージャーで、キーの組み合わせを `qrdock` コマンドにバインドします。以下の例では `Super+Space` をホットキーとして使用しています。必要に応じて調整してください。

### Windows

1. デスクトップで右クリックし、**新規作成 > ショートカット** を選択します。
2. ターゲットに `qrdock.exe` のフルパスを入力します（グローバルインストールでは通常 `%APPDATA%\Python\Scripts\qrdock.exe`、仮想環境インストールでは `.venv\Scripts\qrdock.exe`）。
3. ショートカットに名前を付け、右クリックして **プロパティ** を選択します。
4. **ショートカット** タブで **ショートカットキー** フィールドをクリックし、`Ctrl+Alt+Q`（または任意の組み合わせ）を押します。
5. **OK** をクリックします。これでどこからでもそのホットキーで qrdock を呼び出せます。

### GNOME

`gsettings` を使用してカスタムショートカットをバインドします:

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding '<Super>space'
```

または、**設定 > キーボード > キーボードショートカット > ショートカットの表示とカスタマイズ > カスタムショートカット** から、コマンドが `qrdock` の新しいショートカットを追加します。

### KDE Plasma

1. **システム設定 > ショートカット** を開きます。
2. **新規追加 > グローバルショートカット > コマンド/URL** をクリックします。
3. 名前を `qrdock` にし、コマンドを `qrdock` に設定します。
4. **トリガー** タブで **カスタム** をクリックし、`Meta+Space`（または好みの組み合わせ）を押します。
5. **適用** をクリックします。

### Cinnamon

1. **システム設定 > キーボード > ショートカット** を開きます。
2. **カスタムショートカット** カテゴリを選択し、**カスタムショートカットを追加** をクリックします。
3. 名前を `qrdock`、コマンドを `qrdock`、キーボードショートカットを `Super+Space` に設定します。
4. **追加** をクリックします。

### XFCE

1. **設定 > キーボード > アプリケーションショートカット** を開きます。
2. **追加** をクリックし、コマンドに `qrdock` を入力して **OK** をクリックします。
3. プロンプトが表示されたら、希望のキーの組み合わせ（例: `Super+Space`）を押します。

### LXQt

1. **設定 > LXQt 設定 > ショートカットキー** を開きます。
2. **追加** をクリックし、コマンドに `qrdock` を入力します。
3. 希望のキーの組み合わせ（例: `Super+Space`）を押し、**OK** をクリックします。

### niri

niri 設定ファイル（`~/.config/niri/config.kdl`）に以下を追加します:

```kdl
binds {
    Mod+Space { spawn "qrdock"; }
}
```

### Hyprland

Hyprland 設定ファイル（`~/.config/hypr/hyprland.conf`）に以下を追加します:

```conf
bind = SUPER, SPACE, exec, qrdock
```

### Sway

Sway 設定ファイル（`~/.config/sway/config`）に以下を追加します:

```conf
bindsym $mod+space exec qrdock
```

### i3

i3 設定ファイル（`~/.config/i3/config`）に以下を追加します:

```conf
bindsym $mod+space exec qrdock
```

## 開発

### 環境構築

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### テストの実行

```bash
python -m pytest
```

## ライセンス

このプロジェクトは MIT ライセンスの下で提供されています。詳細は [LICENSE](../LICENSE) を参照してください。
