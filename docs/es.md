# qrdock

Un lanzador de acciones del sistema multiplataforma y ligero. Invócalo con un atajo de teclado global para realizar rápidamente acciones del sistema como apagar, reiniciar, cerrar sesión, bloquear la pantalla y suspender.

## Idiomas

- [English](../README.md)
- [简体中文](zh-CN.md)
- [繁體中文](zh-TW.md)
- [日本語](ja.md)
- [한국어](ko.md)
- [Español](es.md)
- [Українська](uk.md)

## Características

- Acceso rápido a las acciones del sistema mediante una ventana de lanzador
- Soporte de atajo de teclado global para invocar el lanzador
- 7 idiomas integrados
- Configurable mediante un archivo de configuración Lua
- Multiplataforma: Linux y Windows

## Acciones Soportadas

| Acción   | Descripción        |
|----------|--------------------|
| Apagar   | Apagar el sistema  |
| Reiniciar| Reiniciar el sistema |
| Cerrar sesión | Cerrar la sesión del usuario actual |
| Bloquear | Bloquear la pantalla |
| Suspender| Suspender el sistema |

## Instalación

### Desde PyPI

```bash
pip install qrdock
```

### Desde el código fuente

```bash
git clone https://github.com/kenaut/qrdock.git
cd qrdock
pip install .
```

### Paquetes de distribución

El proyecto proporciona empaquetado para varias plataformas. Consulta el directorio [packaging/](../packaging/):

- **Arch Linux**: `PKGBUILD` (instalar con `makepkg -si`)
- **Fedora/RHEL**: `packaging/rpm/qrdock.spec` (compilar con `rpmbuild`)
- **Debian/Ubuntu**: `packaging/deb/` (compilar con `dpkg-buildpackage`)
- **Windows**: `packaging/windows/install.bat` (instalador interactivo)

## Uso

Inicia qrdock:

```bash
qrdock
```

En el primer inicio aparece un diálogo de selección de idioma. Después de elegir un idioma, el archivo de configuración se crea automáticamente.

### Opciones de línea de comandos

| Opción              | Descripción                                        |
|---------------------|----------------------------------------------------|
| `-l`, `--language`  | Abrir el diálogo de selección de idioma y guardar la elección en el archivo de configuración |

### Cambiar de idioma

Hay dos formas de cambiar el idioma de la interfaz:

1. Ejecuta `qrdock -l` para abrir el diálogo de selección de idioma, elige un idioma y se guarda en el archivo de configuración.
2. Edita directamente el archivo de configuración y cambia el campo `language`.

### Archivo de configuración

El archivo de configuración se encuentra en el directorio de configuración del usuario:

- **Linux**: `~/.config/qrdock/config.lua` (o `$XDG_CONFIG_HOME/qrdock/config.lua`)
- **Windows**: `%APPDATA%\qrdock\config.lua`

Formato de configuración (Lua):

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

El mapa `hotkeys` vincula teclas a acciones. Mientras la ventana del lanzador tiene el foco, presionar una tecla vinculada ejecuta la acción correspondiente de inmediato.

## Configurar un atajo de teclado global

Para invocar qrdock con un atajo de teclado global, vincula una combinación de teclas al comando `qrdock` en tu entorno de escritorio o gestor de ventanas. Los ejemplos siguientes usan `Super+Space` como atajo; ajústalo a tu preferencia.

### Windows

1. Haz clic derecho en el escritorio y selecciona **Nuevo > Acceso directo**.
2. Establece el destino a la ruta completa de `qrdock.exe` (para una instalación global, normalmente `%APPDATA%\Python\Scripts\qrdock.exe`; para una instalación en venv, `.venv\Scripts\qrdock.exe`).
3. Nombra el acceso directo, luego haz clic derecho y selecciona **Propiedades**.
4. En la pestaña **Acceso directo**, haz clic en el campo **Tecla de método abreviado** y presiona `Ctrl+Alt+Q` (o cualquier combinación que prefieras).
5. Haz clic en **Aceptar**. El atajo ahora invoca qrdock desde cualquier lugar.

### GNOME

Usa `gsettings` para vincular un atajo personalizado:

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ name 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ command 'qrdock'
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ binding '<Super>space'
```

Alternativamente, usa **Configuración > Teclado > Atajos de teclado > Ver y personalizar atajos > Atajos personalizados** y añade un nuevo atajo con el comando `qrdock`.

### KDE Plasma

1. Abre **Configuración del sistema > Atajos**.
2. Haz clic en **Añadir nuevo > Atajo global > Comando/URL**.
3. Nómbralo `qrdock` y establece el comando a `qrdock`.
4. En la pestaña **Disparador**, haz clic en **Personalizado** y presiona `Meta+Space` (o tu combinación preferida).
5. Haz clic en **Aplicar**.

### Cinnamon

1. Abre **Configuración del sistema > Teclado > Atajos**.
2. Selecciona la categoría **Atajos personalizados** y haz clic en **Añadir atajo personalizado**.
3. Establece el nombre a `qrdock`, el comando a `qrdock` y el atajo de teclado a `Super+Space`.
4. Haz clic en **Añadir**.

### XFCE

1. Abre **Configuración > Teclado > Atajos de aplicación**.
2. Haz clic en **Añadir**, introduce `qrdock` como comando y haz clic en **Aceptar**.
3. Cuando se te solicite, presiona la combinación de teclas deseada (por ejemplo, `Super+Space`).

### LXQt

1. Abre **Preferencias > Configuración de LXQt > Teclas de atajo**.
2. Haz clic en **Añadir**, introduce `qrdock` como comando.
3. Presiona la combinación de teclas deseada (por ejemplo, `Super+Space`) y haz clic en **Aceptar**.

### niri

Añade lo siguiente a tu archivo de configuración de niri (`~/.config/niri/config.kdl`):

```kdl
binds {
    Mod+Space { spawn "qrdock"; }
}
```

### Hyprland

Añade lo siguiente a tu archivo de configuración de Hyprland (`~/.config/hypr/hyprland.conf`):

```conf
bind = SUPER, SPACE, exec, qrdock
```

### Sway

Añade lo siguiente a tu archivo de configuración de Sway (`~/.config/sway/config`):

```conf
bindsym $mod+space exec qrdock
```

### i3

Añade lo siguiente a tu archivo de configuración de i3 (`~/.config/i3/config`):

```conf
bindsym $mod+space exec qrdock
```

## Desarrollo

### Preparación del entorno

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Ejecutar pruebas

```bash
python -m pytest
```

## Licencia

Este proyecto está licenciado bajo la Licencia MIT. Consulta [LICENSE](../LICENSE).
