#!/usr/bin/env bash
# 提交当前改动、创建版本标签并推送，触发 GitHub Actions 构建与发布。
#
# 用法：
#   scripts/release.sh
#
# 发布前请先更新版本号：
#   - pyproject.toml
#   - PKGBUILD
#   - packaging/deb/debian/changelog
#   - packaging/rpm/qrdock.spec

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

BRANCH="main"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "错误：当前目录不是 git 仓库" >&2
    exit 1
fi

current_branch="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$current_branch" != "$BRANCH" ]]; then
    echo "错误：请在 $BRANCH 分支执行发布（当前：$current_branch）" >&2
    exit 1
fi

VERSION="$(python3 - <<'PY'
import pathlib
import re

text = pathlib.Path("pyproject.toml").read_text(encoding="utf-8")
match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
if match is None:
    raise SystemExit("pyproject.toml 中找不到 version")
print(match.group(1))
PY
)"

if [[ ! "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    echo "错误：版本号必须是 X.Y.Z 格式，当前为：$VERSION" >&2
    exit 1
fi

echo "==> 发布版本：$VERSION"

# 校验各打包文件中的版本号是否已同步
python3 - "$VERSION" <<'PY'
import pathlib
import re
import sys

version = sys.argv[1]
errors = []


def check(name, actual):
    if actual != version:
        errors.append(f"{name}: 期望 {version}，实际 {actual}")


pkgbuild = pathlib.Path("PKGBUILD").read_text(encoding="utf-8")
match = re.search(r"^pkgver=(.+)$", pkgbuild, re.MULTILINE)
check("PKGBUILD pkgver", match.group(1).strip() if match else "<缺失>")

spec = pathlib.Path("packaging/rpm/qrdock.spec").read_text(encoding="utf-8")
match = re.search(r"^Version:\s+(\S+)", spec, re.MULTILINE)
check("RPM spec Version", match.group(1) if match else "<缺失>")

changelog = pathlib.Path(
    "packaging/deb/debian/changelog"
).read_text(encoding="utf-8")
match = re.search(r"^qrdock \(([^)]+)\)", changelog, re.MULTILINE)
actual = match.group(1).split("-")[0] if match else "<缺失>"
check("Debian changelog", actual)

if errors:
    raise SystemExit(
        "打包文件版本号未同步：\n  " + "\n  ".join(errors)
    )
PY

echo "==> 运行测试"
python3 -m unittest discover -s tests

if git show-ref --verify --quiet "refs/tags/$VERSION"; then
    echo "错误：本地标签 $VERSION 已存在" >&2
    exit 1
fi

remote_tag="$(GIT_TERMINAL_PROMPT=0 git ls-remote --tags origin "refs/tags/$VERSION")"
if [[ -n "$remote_tag" ]]; then
    echo "错误：远端标签 $VERSION 已存在" >&2
    exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
    echo "==> 提交改动"
    git add -A
    git commit -m "Release $VERSION"
else
    echo "==> 工作区干净，直接发布当前提交"
fi

echo "==> 创建标签 $VERSION"
git tag -a "$VERSION" -m "Release $VERSION"

echo "==> 推送 $BRANCH 分支与标签 $VERSION"
GIT_TERMINAL_PROMPT=0 git push origin "$BRANCH"
GIT_TERMINAL_PROMPT=0 git push origin "$VERSION"

remote_url="$(git remote get-url origin)"
repo_slug=""
case "$remote_url" in
    git@github.com:*)
        repo_slug="${remote_url#git@github.com:}"
        ;;
    https://github.com/*)
        repo_slug="${remote_url#https://github.com/}"
        ;;
esac
repo_slug="${repo_slug%.git}"

echo "==> 已推送标签 $VERSION"
if [[ -n "$repo_slug" ]]; then
    echo "Actions: https://github.com/$repo_slug/actions"
    echo "Release: https://github.com/$repo_slug/releases/tag/$VERSION"
fi
