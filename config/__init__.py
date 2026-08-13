"""配置系统模块

负责定位、读取和保存 QRDock 的用户配置文件。
配置文件与程序代码完全分离，存放在用户配置目录：
    Linux   $XDG_CONFIG_HOME/qrdock/config.lua（默认 ~/.config/qrdock/config.lua）
    Windows %APPDATA%/qrdock/config.lua
"""
