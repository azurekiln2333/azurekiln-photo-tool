# AzureKiln Photo Tool

简体中文 | [繁體中文](docs/README.zh-TW.md) | [English](docs/README.en.md)

AzureKiln Photo Tool 是一个面向 Windows 的动态照片处理工具集。当前把九个功能页合并到同一个 PyQt6 / Fluent 风格 GUI 中，并使用左侧 Windows 风格边栏切换功能页：

- **LivePhoto 合并**：将同名照片与视频批量合成为 Google / Microsoft Photos 可识别的 Motion Photo。
- **华为 LivePhoto 分离**：将华为相机或系统合并得到的单个 LivePhoto JPG 批量拆分为 `JPG + MP4`。
- **Flyme LivePhoto 修复**：修复 Flyme 12.6 以下版本系统相机拍摄的历史 LivePhoto 元数据兼容性问题。
- **照片时间戳修复**：从拍摄时间恢复文件的创建、修改和访问时间。
- **照片/视频重命名**：按读取到的时间把照片与视频批量重命名为 `IMG_年月日_时分秒` / `VID_年月日_时分秒`。
- **图片视频去重**：按内容哈希查找并清理重复的图片与视频。
- **媒体统计**：按文件夹层级树查看图片、视频与媒体总项数，并编辑、自动保存所选目录的 `readme.txt`。
- **目录比对**：把「待清理目录 B」中与「保留目录 A」逐字节一致的文件挑出来，先复核再移入回收站，A 只读不动。
- **目录内去重**：在单个目录内跨子目录找出逐字节一致的重复副本，每组只留一个，其余移入回收站。

左上角菜单按钮可展开或收起边栏。旧的独立 GUI 入口仍保留，方便单独运行或回归测试。

## 核心特性

### LivePhoto 合并

- 自动扫描 `JPG/JPEG/HEIC/HEIF` 图片，并按同名规则匹配 `MP4/MOV` 视频。
- 批量合成为 Google Photos / Microsoft Photos 可识别的 Motion Photo。
- 尽量保留原始 EXIF、拍摄时间和文件时间。
- 可把无匹配视频的静态照片整理到 `Static_Photos`，并支持汇总输出到 `All_Processed_Summary`。
- 可选 HEIC/HEIF 读取与静态 HEIC 转 JPG。

### 华为 LivePhoto 分离

- 支持扫描当前目录或所有子目录。
- 自动识别华为内嵌 LivePhoto JPG、普通静态照片，以及同名 `JPG + MP4` 文件。
- 将内嵌 LivePhoto 拆分为同名 `.jpg` 与 `.mp4`。
- 输出时保留源目录层级，并可分别设置照片和视频冲突策略。

### Flyme LivePhoto 修复

- 自动区分待修复 Flyme 动态照片、已兼容动态照片、静态照片、其他照片和无关文件。
- 基于 ExifTool 修补元数据，让历史 Flyme LivePhoto 能被 Microsoft Photos、Google Photos 等识别。
- 支持拖拽导入、异步扫描、框选、排序、右键菜单、复制/移动/修复并输出。
- 支持按类别控制导出范围，并记忆输出目录、语言和处理选项。

### 照片时间戳修复

- 从 EXIF 拍摄时间或视频容器创建时间恢复文件时间戳。
- 读取范围覆盖 IFD0、Exif SubIFD 的 `DateTimeOriginal` / `DateTimeDigitized` 以及 XMP，并跳过相机「未设置时钟」写入的占位时间（如 `2001:01:01 00:00:00`）。
- 视频支持 MP4 / MOV / M4V / 3GP / AVI / WMV / MKV：优先 ffprobe 的 `creation_time` 与 AVI（RIFF）的 `date`，其次 ExifTool 的 `DateCreated` / `CreateDate` 等标签。
- 可拖拽导入、异步扫描，并可选批量写回媒体元数据。

### 照片/视频重命名

- 左侧读取原始文件时间，右侧按匹配到的文件时间批量重命名待处理文件。
- 时间来源优先级为「拍摄/容器元数据 → 文件名时间 → 文件现有最早时间」，避免被 `IMG_20010101_000000` 这类占位文件名覆盖真实拍摄时间。
- 原始文件匹配优先使用相对路径，其次使用文件名；可自定义照片/视频前缀（默认 `IMG` / `VID`）。
- 支持 JPG/JPEG/HEIC/HEIF/PNG/TIF/TIFF/WebP 与 MP4/MOV/M4V/3GP/AVI/WMV/MKV。
- **隐藏已符合规则的文件**：文件名已符合命名规则、且与读取到的时间一致时，可选择从列表中隐藏，只留下真正需要处理的文件。

### 图片视频去重

- 按内容哈希查找重复的图片与视频，并支持保留策略与回收站清理。

### 目录比对

- 选择目录 A（保留库，**只读，绝不修改或删除其中任何文件**）与目录 B（待清理），后台递归扫描两者的全部子目录。
- 列出 B 中所有与 A 中某个文件**逐字节一致**的副本；判定只认可三重校验：**大小相同 → 完整文件 SHA-256 相同 → 逐字节比对完全相同**。只在 B 内部重复、A 中不存在的文件本页不处理。
- SHA-256 相同但逐字节不同的文件（哈希碰撞或异常改名）标记为「校验不一致」，读取失败、权限不足、扫描中消失的文件标记为「读取问题」，两类都**绝不回收**。
- 扫描结束后仍可继续操作：**全选 / 全不选 / 反选**只作用于当前合法的待回收副本；保留项、校验异常、读取问题、已处理、已取消的行不会被批量选中。
- 两侧预览槽始终等宽，左侧拖动表格与预览之间的分隔条即可调整宽度；长路径按任意字符换行，不会把预览区撑开。
- 视频预览不依赖 Windows 缩略图缓存：系统缩略图取不到时由内置 Qt Multimedia FFmpeg 后端解码首帧（带超时），失败会显示原因并自动有限重试；可点击「重试预览」强制重新解码，已下载完成的文件会随之正常显示。
- 可把本次扫描导出为带版本的 JSON 记录（模式、扫描根、选项、文件指纹、分组、异常、统计与勾选/处理状态），之后重新导入继续核对。导入的记录视为不可信历史数据：越界路径、错误模式、重复目标或与保留项相交的记录会被拒绝。
- 从导入记录执行回收时，会对每一对文件重新读取当前文件并强行逐字节复核，已删除或已修改的文件会被跳过；已取消或失效的记录不能回收。
- 执行回收前对每一对（目标, 参照文件）重新校验：两者都存在、大小与修改时间与扫描时一致；默认还会再逐字节复核一次（可关闭以提速）。任一不满足就跳过并给出原因。
- A 与 B 相同、A 在 B 内、B 在 A 内（解析真实路径后判断）→ 拒绝扫描并提示。不跟随符号链接 / 目录联接，默认跳过 0 字节文件。
- 每行显示 B 与 A 的缩略图及相对路径、大小、修改时间、SHA-256 前缀与状态。
- **只移入回收站**（`send2trash`），不提供永久删除。

### 目录内去重

- 选择一个目录，递归扫描全部子目录，按内容（逐字节一致）分组，每组保留 1 个文件，其余列为回收对象。
- 保留策略可选：层级最浅 / 路径最短（默认）、修改时间最早、修改时间最新；平手时按路径排序，结果确定可复现。
- 与「目录比对」共用同一套扫描与校验核心（大小 → 完整 SHA-256 → 逐字节比对），同样带执行前复核与「校验不一致」保护。
- 同样支持**全选 / 全不选 / 反选**（仅作用于合法副本，保留行受保护）、等宽可拖预览、视频首帧解码回退与重试，以及带版本 JSON 记录导出 / 导入与导入后强制逐字节复核。
- 表格中同组行用交替底色区分，保留行不可勾选；右侧预览面板显示选中文件与本组保留文件。
- 同样只移入回收站。

### 媒体统计

- 拖入、粘贴或选择一个根目录，后台递归扫描后按真实目录层级（根目录 / 年份 / 月份 / 任意嵌套子目录）展示树，空目录保留。
- 列为「文件夹 / 图片 / 视频 / 总项数」；总项数等于图片数加视频数，`readme.txt` 等非媒体文件不计入。
- 每一行包含该目录的直属媒体及其所有子目录中的媒体；每个文件按路径计一次，不做内容去重。
- 识别扩展名沿用本工具既有格式集：图片 `JPG/JPEG/HEIC/HEIF/PNG/TIF/TIFF/WebP`，视频 `MP4/MOV/M4V/3GP/AVI/WMV/MKV`，不区分大小写。
- 统计只枚举目录项名称与类型，不打开媒体数据、不读 EXIF、不生成缩略图、不计算哈希。
- 支持 OneDrive「仅联机」占位项（云属性不会被当成链接跳过）；跳过符号链接与目录联接以避免循环。
- 支持展开全部、折叠全部、重新扫描与停止扫描；无法访问或中途停止时保留已扫描结果并标记为不完整。
- 选中任一目录节点后，在树下方加载并编辑该目录**直接包含**的 `readme.txt`（名称不区分大小写，不继承上级说明）。
- 说明区保持紧凑，窗口高度优先留给目录表；停止输入约 0.8 秒或离开编辑框时自动保存，无需点击按钮。
- 没有说明文件时可直接输入，自动创建当前目录的 `readme.txt`（UTF-8）；仅查看空白不会创建文件。读取与保存上限均为 2 MiB。
- 保留可识别的原编码（UTF-8 / UTF-8 BOM / UTF-16 BOM / GB18030）与原换行风格；保存使用临时文件加替换，写入失败时原文件不受损。
- 切换目录、重新扫描或退出前自动保存最新草稿；保存失败会保留文本并提供重试 / 放弃 / 取消。外部修改、删除或抢先创建说明文件时提示冲突，不静默覆盖。
- 仅联机说明文件的边界：选中目录时才会按需读取 `readme.txt`，OneDrive 可能因此下载该文本；离线或读取失败只影响说明区域并给出提示，不影响统计，也不触发其他媒体内容下载。目录枚举本身可能让云客户端取回目录元数据，因此不承诺统计过程完全不产生网络访问。

## 已测试设备

| 平台 | 设备 | 系统版本 | 覆盖功能 |
| --- | --- | --- | --- |
| HarmonyOS | HUAWEI Mate 20 | HarmonyOS 4.0.0.121 | 华为 LivePhoto 分离 |
| HarmonyOS | HUAWEI nova 5z | HarmonyOS 2.0.0.165 | 华为 LivePhoto 分离 |
| HarmonyOS NEXT | HUAWEI nova 14 Ultra | HarmonyOS 5 / 6 | 华为分离、LivePhoto 合并 |
| iOS | iPhone 6s Plus | iOS 15.8.7 | LivePhoto 合并 |
| iOS | iPhone 7 Plus | iOS 14.8.1 | LivePhoto 合并 |
| Flyme | Meizu 21 / 21 Note | Flyme 12.6 以下 | Flyme LivePhoto 修复 |

> HarmonyOS 5 / 6 拍摄后，通过华为云下载、系统接口调用、文件管理复制，或分享给 HarmonyOS 4 及以下设备等方式得到的单个 LivePhoto JPG，也支持分离为 JPG 和 MP4。

## 快速开始

### Windows 便携版

- 操作系统：Windows 10 / 11 x64
- 运行环境：无需安装 Python

在 [GitHub Releases](https://github.com/azurekiln2333/azurekiln-photo-tool/releases) 下载以下任一形式：

- 安装包 `azurekiln-photo-tool-<版本>-<日期>-windows-x64-setup.exe`：安装时可选「仅当前用户（免管理员）」或「所有用户（需管理员）」，生成开始菜单快捷方式（可选桌面快捷方式），可在「设置 → 应用」中卸载。
- 便携包 `azurekiln-photo-tool-<版本>-<日期>-windows-x64-portable.zip` 与同名 SHA256 文件，解压后运行：

```text
AzureKilnPhotoTool.exe
```

SHA256 文件记录的是 `AzureKilnPhotoTool.exe` 的哈希，校验示例：

```powershell
Get-FileHash .\AzureKilnPhotoTool.exe -Algorithm SHA256
Get-Content .\azurekiln-photo-tool-1.2.6-20261225-windows-x64-portable.sha256.txt
```

程序未做代码签名，首次运行时 Windows SmartScreen 可能提示「未知发布者」。

### 源码运行

运行依赖：

- Python 3.10+
- `PyQt6`
- `PyQt6-Fluent-Widgets`
- `PyQt6-Frameless-Window` 或 `qframelesswindow`
- `Pillow`
- 可选：`pillow-heif`，用于 HEIC/HEIF 支持
- 可选：`send2trash`，用于汇总后移入回收站
- `pywin32`：系统右键菜单
- Flyme 修复需要 `ExifTool`
- 视频首帧预览使用 PyQt6 自带的 Qt Multimedia FFmpeg 后端，无需另装 FFmpeg；发布包会自检该后端是否齐全

上述依赖的固定版本见 `requirements.txt`（发布构建所用版本，推荐 Python 3.14）：

```powershell
python -m venv .venv
.\.venv\Scripts\activate

pip install -r requirements.txt

python unified_gui.py
```

ExifTool 查找顺序：

```text
vendor/exiftool/exiftool.exe
vendor/exiftool/exiftool
exiftool/exiftool.exe
exiftool/exiftool
bin/exiftool.exe
bin/exiftool
EXIFTOOL_PATH
系统 PATH 中的 exiftool
```

## 使用说明

1. 启动统一 GUI：`python unified_gui.py` 或运行便携版 `AzureKilnPhotoTool.exe`。
2. 通过左侧边栏选择功能页：`LivePhoto 合并`、`华为 LivePhoto 分离`、`Flyme LivePhoto 修复`、`照片时间戳修复`、`照片/视频重命名`、`图片视频去重`、`媒体统计`、`目录比对`、`目录内去重`。
3. 点击左上角菜单按钮可收起或展开边栏。
4. 在对应功能页选择源目录、输出目录、扫描规则和冲突策略。
5. 点击当前页面的开始、分离或修复按钮执行批处理。

每个功能页也保留独立运行入口：

```powershell
python merge_live_photo_gui.py
python split_huawei_live_photo_gui.py
python main_gui.py
python timestamp_fix_gui.py
python rename_photo_gui.py
python dedupe_media_gui.py
python media_statistics_gui.py
python dir_compare_gui.py
python folder_dedupe_gui.py
```

## 命令行工具

LivePhoto 合并：

```powershell
python merge_live_photo.py .\input_dir .\output_dir
```

华为 LivePhoto 分离：

```powershell
python split_huawei_live_photo.py .\sample\HarmonyOS4\Source\IMG_20260515_230101.jpg .\sample\HarmonyOS4\SplitOutput
python split_huawei_live_photo.py .\sample\HarmonyOS4\Source .\sample\HarmonyOS4\SplitOutput
```

Flyme 修复的批量工作流主要通过 GUI 提供，核心逻辑位于 `flyme_livephoto_fix_core.py` 与 `main_gui_logic.py`。

## 打包构建

### 云端构建与发布（GitHub Actions）

`.github/workflows/build.yml` 在 Windows runner 上完成全部打包：

- **push 到任意分支**：安装 `requirements-build.txt`，先用离屏 Qt（`QT_QPA_PLATFORM=offscreen`）与隔离 `APPDATA` 跑 `tests/` 下的标准库 unittest，再用 `AzureKilnPhotoTool_onefile.spec` 打包单文件 exe（ExifTool 13.58 校验 SHA256 后注入），自检产物含 `pillow_heif`、ExifTool、Qt Multimedia FFmpeg 视频首帧后端及页面模块，生成便携 zip、SHA256 文件和 Inno Setup 安装包，作为 workflow artifact 上传（不发布 Release）。
- **推送 `vX.Y.Z` 标签**：执行同样的构建，并自动创建 GitHub Release，上传便携 zip、`.sha256.txt` 与安装包。

版本号唯一来源是 `unified_gui.py` 中的 `APP_VERSION`，标签必须与之一致，否则构建失败、不发布：

```powershell
# 1. 修改 unified_gui.py 中 APP_VERSION = "1.1.0" 并提交、推送
# 2. 打标签并推送
git tag v1.1.0
git push github v1.1.0
```

### 本地构建

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt

# ExifTool 目录（含 exiftool.exe 与 exiftool_files/），默认 D:\ProgramFiles\exiftool
$env:EXIFTOOL_DIR = "D:\ProgramFiles\exiftool"
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm AzureKilnPhotoTool_onefile.spec

# 可选：自检与生成便携 zip + SHA256（输出到 release/）
.\.venv\Scripts\python.exe scripts\ci\verify_bundle.py
.\.venv\Scripts\python.exe scripts\ci\package_portable.py --version (.\.venv\Scripts\python.exe scripts\ci\get_version.py)

# 可选：安装包（需安装 Inno Setup 6）
iscc /DAppVersion=1.1.0 installer\AzureKilnPhotoTool.iss
```

注意：不要加 `--clean`；必须使用装齐依赖的 `.venv`，否则会静默丢失 HEIC 与回收站功能。

## 项目结构

- `unified_gui.py`：九个功能页合一的侧栏 GUI 入口。
- `merge_live_photo_gui.py`：LivePhoto 合并页面和独立入口。
- `merge_live_photo.py`：命令行批量合并脚本。
- `split_huawei_live_photo_gui.py`：华为 LivePhoto 分离页面和独立入口。
- `split_huawei_live_photo.py`：命令行分离脚本。
- `main_gui.py`：Flyme LivePhoto 修复页面和独立入口。
- `main_gui_logic.py`：Flyme 文件扫描、分类、输出和修复流程。
- `flyme_livephoto_fix_core.py`：基于 ExifTool 的识别与修复引擎。
- `timestamp_fix_gui.py`：照片时间戳修复页面，并提供各页面共用的时间/元数据读取函数。
- `rename_photo_gui.py`：照片/视频重命名页面和独立入口。
- `dedupe_media_gui.py`：图片视频去重页面和独立入口。
- `media_statistics_gui.py`：媒体统计与目录 `readme.txt` 编辑页面和独立入口。
- `media_statistics_core.py`：纯标准库的目录递归扫描与图片/视频计数核心（不依赖 PyQt）。
- `media_readme_core.py`：纯标准库的 `readme.txt` 编码识别、读取、安全创建与原子保存核心（不依赖 PyQt）。
- `duplicate_scan_core.py`：纯标准库的目录比对 / 目录内去重扫描与校验核心（不依赖 PyQt）：枚举、哈希、逐字节比对、执行前复核、回收。
- `scan_record_core.py`：纯标准库的扫描记录 JSON 格式、保存/读取与不可信历史校验（不依赖 PyQt）。
- `media_thumbnail.py`：目录比对与目录内去重页共用的异步缩略图加载器与侧边预览面板。
- `dir_compare_gui.py`：目录比对页面和独立入口。
- `folder_dedupe_gui.py`：目录内去重页面和独立入口。
- `tests/`：标准库 `unittest` 回归（扫描核心、记录格式、缩略图/视频回退、页面批量勾选与记录入口），无第三方测试框架。
- `exiftool_resolver.py`：ExifTool 定位与调用解析（含 PyInstaller onefile 兼容处理）。
- `*_translations.py`：各功能 GUI 的多语言文本。
- `requirements.txt` / `requirements-build.txt`：固定版本的运行 / 打包依赖。
- `AzureKilnPhotoTool_onefile.spec`：单文件打包配置（含 ExifTool 与 Qt Multimedia 视频后端）。
- `installer/AzureKilnPhotoTool.iss`：Inno Setup 安装包脚本。
- `scripts/ci/`：版本读取、产物自检、便携包生成脚本（CI 与本地共用）。
- `.github/workflows/build.yml`：云端构建与发布流程。
- `sample/`：测试样例。

本地配置保存位置：

```text
%APPDATA%\MergeLivePhotoGUI\settings.json
%APPDATA%\SplitHuaweiLivePhotoGUI\settings.json
%APPDATA%\FlymeLivePhotoFix\settings.json
```

## 开源协议

本项目基于仓库中的 `LICENSE` 文件发布。
