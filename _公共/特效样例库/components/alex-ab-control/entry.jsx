// Alex 套件 · A/B 分段控件（独立版）—— 对应样例库 F21
// 用法：小尺寸 MG（640x84），放在主画面/主卡正下方。状态是「硬切填充」：
// A 段亮 = 白底深字；B 段亮 = 橙底白字。交替时背靠背摆两个实例（参考片每 0.8 秒切一次）。
// 参考位置：0:22–0:33
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);

export default function AbControl({ item }) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const time = frame / fps;

  const props = item.props ?? {};
  const labelA = props.labelA ?? "A · 口播镜头";
  const labelB = props.labelB ?? "B · 插入画面";
  const active = props.active ?? "A";
  const accentColor = props.accentColor ?? "#D26D15";
  const cjkFont = props.cjkFont ?? "Noto Sans SC";

  const enter = interpolate(time, [0, 0.2], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });

  const segStyle = (isActive, isAccentFill) => ({
    flex: 1,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 40,
    margin: 4,
    fontFamily: `"${cjkFont}", "Noto Sans SC", sans-serif`,
    fontWeight: 700,
    fontSize: 26,
    letterSpacing: 2,
    lineHeight: 1.3,
    ...(isActive
      ? isAccentFill
        ? { background: accentColor, color: "#FFFFFF" }
        : { background: "rgba(245,245,242,0.95)", color: "#1C1A17" }
      : { color: "rgba(255,255,255,0.72)" }),
  });

  return (
    <AbsoluteFill
      style={{ opacity: enter, transform: `translateY(${(1 - enter) * 10}px)` }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: 42,
          background: "rgba(16,15,13,0.6)",
          border: "1px solid rgba(255,255,255,0.18)",
          display: "flex",
        }}
      >
        <div style={segStyle(active === "A", false)}>{labelA}</div>
        <div style={{ width: 1, background: "rgba(255,255,255,0.22)", margin: "10px 0" }} />
        <div style={segStyle(active === "B", true)}>{labelB}</div>
      </div>
    </AbsoluteFill>
  );
}
