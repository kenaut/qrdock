# qrdock RPM spec 文件
# 用于 Fedora / RHEL / CentOS 等使用 dnf 的发行版
#
# 构建方法：
#   rpmbuild -ba qrdock.spec
# 或使用 mock：
#   mock -r fedora-XX-x86_64 --buildsrpm --spec qrdock.spec --sources <源码目录>
#
# 安装方法：
#   dnf install qrdock-<版本>.rpm

Name:           qrdock
Version:        0.2.0
Release:        1%{?dist}
Summary:        A lightweight cross-platform system action launcher

License:        MIT
URL:            https://github.com/kenaut/qrdock
Source0:        %{name}-%{version}.tar.gz

# 纯 Python 包，不依赖架构
BuildArch:      noarch

# 运行时依赖
Requires:       python3
Requires:       python3-pyqt6
Requires:       python3-lupa

# 构建依赖
BuildRequires:  python3-devel
BuildRequires:  python3-build
BuildRequires:  python3-installer
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel

%description
A lightweight cross-platform system action launcher.
Provides quick access to system actions such as shutdown, reboot,
logout, lock screen, and suspend.

%prep
%autosetup

%build
# 构建 wheel 包（--no-isolation 使用系统已装的构建依赖）
python3 -m build --wheel --no-isolation

%check
# 验证核心模块可导入
python3 -c "import config.manager, system.linux, ui.launcher, ui.language_dialog, i18n, main"

%install
# 安装 wheel 到构建根目录
python3 -m installer --destdir=%{buildroot} dist/*.whl

%files
%{python3_sitelib}/config/
%{python3_sitelib}/system/
%{python3_sitelib}/ui/
%{python3_sitelib}/assets/
%{python3_sitelib}/main.py
%{python3_sitelib}/i18n.py
%{python3_sitelib}/qrdock-*.dist-info/
%{_bindir}/qrdock

%changelog
* Sun Dec 20 2026 kenaut <kenaut@example.com> - 0.2.0-1
- Add automatic Linux desktop/window manager detection
- Add Noctalia Shell (Quickshell) IPC support
* Thu Jan 01 2025 kenaut <kenaut@example.com> - 0.1.0-1
- Initial package
