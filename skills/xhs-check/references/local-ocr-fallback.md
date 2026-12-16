# 内置 OCR 编不过时：本机 macOS 的替代路径

## 症状

`preflight_check.py --video ...` 直接失败：

```
预检失败：Command '[swiftc, -O, scripts/vision_ocr.swift, -o, ~/Library/Caches/xhs-check/vision_ocr-...]'
returned non-zero exit status 1.
```

手工 `swiftc -O scripts/vision_ocr.swift -o /tmp/x` 能看到真正的报错：

```
module.modulemap: error: redefinition of module 'SwiftBridging'
bridging.modulemap: note: previously defined here
error: failed to build module 'Foundation'
```

原因：这台机器只装了 Command Line Tools，它的 `usr/include/swift/module.modulemap` 和 `bridging.modulemap` 都定义 `SwiftBridging`，没有 Xcode.app 可以切。修系统头文件要 sudo，不建议动。

## 替代方案

用 tesseract（已装 chi_sim + eng）自己抽帧识别，再以外部 OCR 结果回灌：

```bash
# 1) 视频 → 抽帧 OCR（默认 3 秒一帧，与内置一致）
python3 scripts/ocr_tesseract.py input.mp4 /tmp/frames.json 3

# 2) 封面 → 单图 OCR
python3 scripts/ocr_tesseract.py cover.png /tmp/cover.json 999

# 3) 回灌预检
python3 scripts/preflight_check.py --platform xhs \
  --title "..." --desc "..." --tags "..." --srt final.srt \
  --ocr-json /tmp/frames.json --cover-json /tmp/cover.json \
  --format md
```

## 这个替代会丢什么

- **不含 desktop_edges 的边缘标注**，`CW-XHS-DESKTOP-EDGE`（Dock/任务栏图标）不会被检查；这一项本来就是 WARN，改人工看左侧/底部边栏。
- 识别质量低于 Apple Vision：域名、小字号、图标内文字容易漏，**不能替代人工看关键片段**；命中与否都要回原片核对。
- 帧时间从抽帧索引推算（0/3/6…），不是源 PTS；定位误差在 ±1 帧内，够用。

## 什么时候值得修好内置 OCR

要长期高频跑、或者需要 Dock 边缘检查时，装 Xcode（或把 CLT 换成不冲突的版本）后内置路径会自动恢复，脚本无需再改。
