# Maintainer: kenaut <kenaut@example.com>
# Contributor: kenaut

pkgname=qrdock
pkgver=0.2.0
pkgrel=1
pkgdesc="A lightweight cross-platform system action launcher"
arch=('any')
url="https://github.com/kenaut/qrdock"
license=('custom')
depends=('python' 'python-pyqt6' 'python-lupa')
makedepends=('python-build' 'python-installer' 'python-wheel' 'git')
optdepends=()
provides=("${pkgname}")
conflicts=("${pkgname}")
source=("${pkgname}::git+${url}.git")
sha256sums=('SKIP')

pkgver() {
    cd "${srcdir}/${pkgname}"
    # 从 git 生成版本号：优先用最近 tag，否则用提交数+短哈希
    git describe --tags --long 2>/dev/null | sed 's/^v//;s/-/./g' \
        || printf '0.2.0.r%s.%s' "$(git rev-list --count HEAD)" "$(git rev-parse --short HEAD)"
}

build() {
    cd "${srcdir}/${pkgname}"
    # 构建 wheel 包（--no-isolation 使用系统已装的构建依赖，避免构建时联网）
    python -m build --wheel --no-isolation
}

check() {
    cd "${srcdir}/${pkgname}"
    # 验证核心模块可导入
    python -c "import config.manager, system.linux, ui.launcher, ui.language_dialog, i18n, main"
}

package() {
    cd "${srcdir}/${pkgname}"
    # 安装 wheel 到 pkgdir
    python -m installer --destdir="${pkgdir}" dist/*.whl
}
