# 发布到 PyPI

本文档说明如何将 qrdock 发布到 PyPI。

## 前置准备

### 1. 安装发布工具

```bash
python -m pip install --upgrade build twine
```

### 2. 注册 PyPI 账号

- 前往 https://pypi.org/account/register/ 注册账号
- 前往 https://test.pypi.org/account/register/ 注册测试账号（可选，用于测试发布）

### 3. 创建 API Token

- 登录 PyPI，进入 https://pypi.org/manage/account/token/
- 点击 "Add API token"，创建后复制 token 值
- 建议创建 `~/.pypirc` 文件保存凭据（可选）：

```ini
[pypi]
username = __token__
password = pypi-xxxxxxxxxxxxxxxxxxxx

[testpypi]
repository = https://test.pypi.org/legacy/
username = __token__
password = pypi-yyyyyyyyyyyyyyyyyyyy
```

## 自动发布（GitHub Actions）

推送 `X.Y.Z` 格式的版本标签时，`.github/workflows/release.yml` 会自动运行：

1. 在 Python 3.10–3.13 上运行单元测试
2. 校验标签与 `pyproject.toml` 中的版本号一致
3. 构建 sdist 和 wheel，并用 `twine check` 校验
4. 创建 GitHub Release 并上传发行包
5. 当仓库变量 `PUBLISH_TO_PYPI` 为 `true` 时，通过 PyPI Trusted Publishing 发布到 PyPI

启用 PyPI 自动发布：

1. 在 PyPI 项目的 Publishing 设置中添加 Trusted Publisher：仓库 `kenaut/qrdock`、工作流 `release.yml`、环境 `pypi`
2. 在 GitHub 仓库 Settings > Secrets and variables > Actions > Variables 中添加 `PUBLISH_TO_PYPI=true`

准备发布时，先更新各文件版本号，然后运行 `scripts/release.sh`，脚本会提交改动、创建标签并推送到远程仓库。

## 手动发布流程

### 1. 构建发行包

```bash
# 清理旧的构建产物
rm -rf dist build

# 构建 wheel 和 sdist
python -m build
```

### 2. 验证发行包

```bash
# 检查元数据格式和 README 渲染
python -m twine check dist/*
```

### 3. 上传到测试 PyPI（推荐先测试）

```bash
python -m twine upload --repository testpypi dist/*
```

验证测试安装：

```bash
pip install --index-url https://test.pypi.org/simple/ qrdock
```

### 4. 上传到正式 PyPI

```bash
python -m twine upload dist/*
```

### 5. 验证安装

```bash
pip install qrdock
qrdock
```

## 版本更新

每次发布新版本时：

1. 更新 `pyproject.toml` 中的 `version` 字段
2. 更新 `packaging/deb/debian/changelog`（deb 打包）
3. 更新 `packaging/rpm/qrdock.spec` 中的 `Version`（RPM 打包）
4. 更新 `PKGBUILD` 中的 `pkgver`（Arch 打包）
5. 运行 `scripts/release.sh` 提交、推送并触发 GitHub Actions 发布（或按上方手动流程在本地发布）

## 注意事项

- **版本号唯一**：PyPI 不允许重复上传相同版本号，发布前确认版本号已递增
- **README 渲染**：PyPI 使用 README.md 作为项目主页，确保 Markdown 语法正确（`twine check` 会验证）
- **依赖**：PyQt6 和 lupa 会自动作为依赖安装，无需手动处理
- **图标**：SVG 图标已作为包数据打包，安装后自动可用
