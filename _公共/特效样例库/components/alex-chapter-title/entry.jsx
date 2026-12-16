// Alex 套件 · 章节大字（暗场压字）—— 对应样例库 F06
// 用法：整块铺满画布（1920x1080）放在最上层轨道；结束帧就是硬切清场，无需出场动画。
// 参考位置：0:20.4「01 节奏」/ 1:20.2「02 审美」/ 1:53.4「03 信息可视化」
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);

export default function ChapterTitle({ item }) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const time = frame / fps;
  const total = durationInFrames / fps;

  const props = item.props ?? {};
  const index = props.index ?? "01";
  const title = props.title ?? "节奏";
  const kicker = (props.kicker ?? "PACING").toUpperCase();
  const accentColor = props.accentColor ?? "#D26D15";
  const titleColor = props.titleColor ?? "#FCFCF6";
  const dimColor = props.dimColor ?? "#000000";
  const dim = props.dim ?? 0.45;
  const align = props.align ?? "center";
  const titleSize = props.titleSize ?? 168;
  const cjkFont = props.cjkFont ?? "ZCOOL QingKe HuangYou";
  const enFont = props.enFont ?? "Anton";

  // 入场时序（秒）：压暗先起 0.12s；英文小标 0.04s；中文主标 0.14s，上浮 6%
  const dimIn = interpolate(time, [0, 0.12], [0, dim], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });
  const kickIn = interpolate(time, [0.04, 0.34], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });
  const titleIn = interpolate(time, [0.14, 0.5], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });
  // 尾部不做出场：MG 一结束就是硬切清场（与参考片一致）
  void total;

  const alignItems = align === "left" ? "flex-start" : "center";
  const textAlign = align === "left" ? "left" : "center";
  const blockLeft = align === "left" ? 120 : 0;

  return (
    <AbsoluteFill>
      {/* 压暗层：保留背景可见，不是纯黑卡 */}
      <AbsoluteFill style={{ background: dimColor, opacity: dimIn }} />

      <div
        style={{
          position: "absolute",
          left: blockLeft,
          right: align === "left" ? undefined : 0,
          top: "30%",
          display: "flex",
          flexDirection: "column",
          alignItems,
          textAlign,
          transform: "skewX(-3deg)",
        }}
      >
        {/* 1. 英文小标（橙色，Anton，宽字距） */}
        <div
          style={{
            fontFamily: `"${enFont}", "Anton", sans-serif`,
            fontWeight: 400,
            fontSize: 36,
            letterSpacing: 10,
            color: accentColor,
            opacity: kickIn,
            transform: `translateY(${(1 - kickIn) * 26}px)`,
            marginBottom: 26,
          }}
        >
          {kicker}
        </div>

        {/* 2. 编号（橙）+ 中文主标（白，超粗）同行基线对齐 */}
        <div
          style={{
            display: "flex",
            alignItems: "baseline",
            gap: 30,
            opacity: titleIn,
            transform: `translateY(${(1 - titleIn) * 84}px)`,
          }}
        >
          <span
            style={{
              fontFamily: `"${enFont}", "Anton", sans-serif`,
              fontWeight: 400,
              fontSize: Math.round(titleSize * 0.44),
              color: accentColor,
              lineHeight: 1,
            }}
          >
            {index}
          </span>
          <span
            style={{
              fontFamily: `"${cjkFont}", "Noto Sans SC", sans-serif`,
              fontWeight: 400,
              fontSize: titleSize,
              color: titleColor,
              lineHeight: 1.3,
              letterSpacing: 6,
            }}
          >
            {title}
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
}
