# CasioEmu · fx-82ES PLUS 2nd edition 网页模拟器

卡西欧 fx-82ES PLUS 2nd edition 网页版模拟器（自部署版），部署在 GitHub Pages 上直接打开即用。

## 功能
- 屏幕整块铺满：贴帧只取真机左侧有效列，横向等比拉伸铺满，无右半透明分块、无拉宽变形。
- 支持长按按键：按住计算器按钮不放，按键电平保持到松开；已禁用触摸框选、长按菜单、双击缩放与误触滚动。
- 键盘热区按本机面板标定。

## 在线使用
打开仓库 Pages 地址即可，在「模型库 / 导入」里从 models 目录载入机型，再点「运行」。

## 目录
- `CasioEmuCore.js`：模拟器内核（内嵌 wasm，无需外链）
- `index.html`：前端（屏幕裁剪等比拉伸 + 长按保持 + 禁用框选/缩放）
- `models/manifest.json`：模型清单
- `models/fx-82esplus2/`：模型（rom.bin / config.json / interface.png）

## 本地运行
```
python3 -m http.server 8123
```
浏览器访问 `http://127.0.0.1:8123/index.html`。
