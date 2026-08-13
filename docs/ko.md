# qrdock

가벼운 크로스플랫폼 시스템 작업 런처입니다. 전역 단축키로 호출하여 종료, 다시 시작, 로그아웃, 화면 잠금, 절전 등의 시스템 작업을 빠르게 실행할 수 있습니다.

## 언어

- [English](../README.md)
- [简体中文](zh-CN.md)
- [繁體中文](zh-TW.md)
- [日本語](ja.md)
- [한국어](ko.md)
- [Español](es.md)
- [Українська](uk.md)

## 기능

- 런처 창에서 시스템 작업을 빠르게 실행
- 전역 단축키로 런처 호출 지원
- 7개 언어 내장
- Lua 설정 파일로 사용자 지정 가능
- 크로스플랫폼: Linux 및 Windows 지원

## 지원하는 시스템 작업

| 작업 | 설명 |
|------|------|
| 종료 | 시스템 전원 끄기 |
| 다시 시작 | 시스템 재시작 |
| 로그아웃 | 현재 사용자 로그아웃 |
| 화면 잠금 | 화면 잠그기 |
| 절전 | 절전 상태로 전환 |

## 설치

### PyPI에서 설치

```bash
pip install qrdock
```

### 소스에서 설치

```bash
git clone https://github.com/kenaut/qrdock.git
cd qrdock
pip install .
```

### 배포판 패키지

프로젝트는 여러 플랫폼용 패키징을 제공합니다. 자세한 내용은 [packaging/](../packaging/) 디렉터리를 참조하세요:

- **Arch Linux**: `PKGBUILD` (`makepkg -si`로 설치)
- **Fedora/RHEL**: `packaging/rpm/qrdock.spec` (`rpmbuild`로 빌드)
- **Debian/Ubuntu**: `packaging/deb/` (`dpkg-buildpackage`로 빌드)
- **Windows**: `packaging/windows/install.bat` (대화형 설치 프로그램)

## 사용법

qrdock 시작:

```bash
qrdock
```

첫 실행 시 언어 선택 대화상자가 표시됩니다. 언어를 선택하면 설정 파일이 자동으로 생성됩니다.

### 명령줄 옵션

| 옵션 | 설명 |
|------|------|
| `-l`, `--language` | 언어 선택 대화상자를 열고 선택 내용을 설정 파일에 기록 |

### 언어 전환

인터페이스 언어를 전환하는 방법은 두 가지입니다:

1. `qrdock -l`을 실행하여 언어 선택 대화상자를 열고 언어를 선택하면 설정 파일에 저장됩니다.
2. 설정 파일을 직접 편집하여 `language` 필드를 변경합니다.

### 설정 파일

설정 파일은 사용자 설정 디렉터리에 있습니다:

- **Linux**: `~/.config/qrdock/config.lua` (또는 `$XDG_CONFIG_HOME/qrdock/config.lua`)
- **Windows**: `%APPDATA%\qrdock\config.lua`

설정 형식 (Lua):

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

`hotkeys` 매핑은 키를 작업에 바인딩합니다. 런처 창에 포커스가 있을 때 바인딩된 키를 누르면 해당 작업이 즉시 실행됩니다.

## 전역 단축키 설정

qrdock을 전역 단축키로 호출하려면 데스크톱 환경 또는 창 관리자에서 키 조합을 `qrdock` 명령에 바인딩합니다. 아래 예시는 `Super+Space`를 단축키로 사용합니다. 필요에 따라 조정하세요.

### Windows

1. 바탕 화면에서 마우스 오른쪽 버튼을 클릭하고 **새로 만들기 > 바로 가기**를 선택합니다.
2. 대상에 `qrdock.exe`의 전체 경로를 입력합니다 (전역 설치의 경우 일반적으로 `%APPDATA%\Python\Scripts\qrdock.exe`, 가상 환경 설치의 경우 `.venv\Scripts\qrdock.exe`).
3. 바로 가기에 이름을 지정하고 마우스 오른쪽 버튼을 클릭하여 **속성**을 선택합니다.
4. **바로 가기** 탭에서 **바로 가기 키** 필드를 클릭하고 `Ctrl+Alt+Q`(또는 원하는 조합)를 누릅니다.
5. **확인**을 클릭합니다. 이제 어디서든 해당 단축키로 qrdock을 호출할 수 있습니다.

### GNOME

`gsettings`를 사용하여 사용자 지정 단축키를 바인딩합니다:

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding '<Super>space'
```

또는 **설정 > 키보드 > 키보드 단축키 > 단축키 보기 및 사용자 지정 > 사용자 지정 단축키**에서 명령이 `qrdock`인 새 단축키를 추가합니다.

### KDE Plasma

1. **시스템 설정 > 단축키**를 엽니다.
2. **새로 추가 > 전역 단축키 > 명령/URL**을 클릭합니다.
3. 이름을 `qrdock`으로, 명령을 `qrdock`으로 설정합니다.
4. **트리거** 탭에서 **사용자 지정**을 클릭하고 `Meta+Space`(또는 원하는 조합)를 누릅니다.
5. **적용**을 클릭합니다.

### Cinnamon

1. **시스템 설정 > 키보드 > 단축키**를 엽니다.
2. **사용자 지정 단축키** 범주를 선택하고 **사용자 지정 단축키 추가**를 클릭합니다.
3. 이름을 `qrdock`, 명령을 `qrdock`, 키보드 단축키를 `Super+Space`로 설정합니다.
4. **추가**를 클릭합니다.

### XFCE

1. **설정 > 키보드 > 응용 프로그램 단축키**를 엽니다.
2. **추가**를 클릭하고 명령에 `qrdock`을 입력한 후 **확인**을 클릭합니다.
3. 프롬프트가 표시되면 원하는 키 조합(예: `Super+Space`)을 누릅니다.

### LXQt

1. **기본 설정 > LXQt 설정 > 단축키**를 엽니다.
2. **추가**를 클릭하고 명령에 `qrdock`을 입력합니다.
3. 원하는 키 조합(예: `Super+Space`)을 누르고 **확인**을 클릭합니다.

### niri

niri 설정 파일(`~/.config/niri/config.kdl`)에 다음을 추가합니다:

```kdl
binds {
    Mod+Space { spawn "qrdock"; }
}
```

### Hyprland

Hyprland 설정 파일(`~/.config/hypr/hyprland.conf`)에 다음을 추가합니다:

```conf
bind = SUPER, SPACE, exec, qrdock
```

### Sway

Sway 설정 파일(`~/.config/sway/config`)에 다음을 추가합니다:

```conf
bindsym $mod+space exec qrdock
```

### i3

i3 설정 파일(`~/.config/i3/config`)에 다음을 추가합니다:

```conf
bindsym $mod+space exec qrdock
```

## 개발

### 환경 준비

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 테스트 실행

```bash
python -m pytest
```

## 라이선스

이 프로젝트는 MIT 라이선스로 제공됩니다. 자세한 내용은 [LICENSE](../LICENSE)를 참조하세요.
