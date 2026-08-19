# 墨序 Mono / Moxu Mono

简体中文 | [English](README_EN.md)

墨序 Mono 是一套面向代码编辑器与终端的中西文等宽字体：Google Sans Code 优先，Maple Mono NF CN 补充中文、假名、注音、符号与 Nerd Font 图标。

![Moxu Mono preview](documentation/MoxuMono-preview.png)

## 特性

- Google Sans Code 已覆盖的字符全部保留原始轮廓、度量和 OpenType 布局功能；
- Maple Mono NF CN 仅补充 GSC 缺失的 Unicode 码位；
- 拉丁与中文严格保持 1:2 字宽；
- 包含 Nerd Font PUA 图标；
- 提供真实的 Regular、Bold、Italic、Bold Italic 四种静态样式；
- 不使用伪粗体、程序化倾斜或可变字体表。

## 下载

请从 [Releases](https://github.com/foryoung365/MoxuMono/releases/latest) 下载最新压缩包。

## 安装

请同时安装以下四个文件：

```text
MoxuMono-Regular.ttf
MoxuMono-Bold.ttf
MoxuMono-Italic.ttf
MoxuMono-BoldItalic.ttf
```

字体选择器中的家族名称为：

```text
Moxu Mono
```

操作系统会根据应用请求自动选择真实的 Regular、Bold、Italic 或 Bold Italic 字体文件。

Notepad++、Visual Studio Code 等编辑器安装字体后需要重新启动。Visual Studio Code 示例：

```json
{
  "editor.fontFamily": "'Moxu Mono', monospace",
  "editor.fontLigatures": true,
  "editor.fontWeight": "400"
}
```

## 字形来源

| 样式 | GSC 主体 | Maple 补充 |
|---|---|---|
| Regular | Google Sans Code Regular v7.000 | Maple Mono NF CN Regular v7.200 |
| Bold | Google Sans Code Bold v7.000 | Maple Mono NF CN Bold v7.200 |
| Italic | Google Sans Code Italic v7.000 | Maple Mono NF CN Italic v7.200 |
| Bold Italic | Google Sans Code Bold Italic v7.000 | Maple Mono NF CN Bold Italic v7.200 |

## 构建

需要 Python 3.9+ 与 fontTools：

```powershell
py -m pip install -r scripts/requirements.txt
py scripts/build.py --gsc-dir D:\fonts\GoogleSansCode\static --maple-dir D:\fonts\MapleMono-NF-CN --output-dir build
```

`--gsc-dir`应包含 Google Sans Code 的四个静态 TTF；`--maple-dir`应包含 Maple Mono NF CN 的四个对应静态 TTF。

## 验证

1.000 版本已完成：

- fontTools 校验和、字形顺序、cmap、度量与样式位验证；
- FontForge 全字库解析；
- Windows GDI+ 私有四样式家族加载；
- Regular、Bold、Italic、Bold Italic 真实样式可用性检查；
- Windows 字体驱动内存与事件日志观察。

正式版相对于实际使用确认正常的测试家族，仅修改名称、版本和厂商元数据，功能表与字形数据保持逐表一致。

## 授权与商标

Google Sans Code 与 Maple Mono 均采用 SIL Open Font License 1.1。完整授权文本位于 [`licenses/`](licenses/)；再分发字体时必须一并保留。

Google Sans Code 是 Google LLC 的商标。本项目与 Google LLC、Google Sans Code 项目或 Maple Mono 项目不存在隶属或背书关系。`Moxu Mono` 是修改版本采用的新家族名称。

字体文件不得脱离软件单独销售。构建脚本采用 MIT License。
