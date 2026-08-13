# Debian/Ubuntu (apt) 打包说明

Debian 打包要求 `debian/` 目录位于源码根目录。本目录下的 `debian/` 是打包所需的全部文件。

## 使用方法

### 方法一：复制到源码根目录（推荐）

```bash
# 在项目根目录执行
cp -r packaging/deb/debian ./debian

# 构建 deb 包
dpkg-buildpackage -us -uc -b

# 安装
sudo apt install ../qrdock_*.deb
```

### 方法二：使用 debuild（需要 devscripts）

```bash
cp -r packaging/deb/debian ./debian
debuild -us -uc
```

## 依赖

构建时需要安装以下工具：

```bash
sudo apt install debhelper dh-python python3-all python3-setuptools \
    python3-build python3-installer python3-wheel
```

运行时依赖（会自动安装）：
- `python3-pyqt6`
- `python3-lupa`

## 清理

构建完成后删除临时 debian 目录：

```bash
rm -rf debian
```
