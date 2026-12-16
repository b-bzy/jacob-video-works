// Alex 套件 · 常驻章节 chip —— 对应样例库 F07
// 用法：小尺寸 MG（520x96），放在画面顶部居中（约距顶 6%），整章常驻；换章时换一个实例。
// 参考位置：0:22「01 节奏」/ 1:51.9「03 信息可视化」
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);

export default function ChapterChip({ item }) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const time = frame / fps;

  const props = item.props ?? {};
  const index = props.index ?? "01";
  const title = props.title ?? "节奏";
  const accentColor = props.accentColor ?? "#D26D15";
  const cjkFont = props.cjkFont ?? "Noto Sans SC";
  const enFont = props.enFont ?? "Anton";

  const enter = interpolate(time, [0, 0.2], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });

  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          inset: 0,
          borderRadius: 48,
          background: "rgba(18,16,14,0.62)",
          border: "1px solid rgba(255,255,255,0.22)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 20,
          opacity: enter,
          transform: `translateY(${(1 - enter) * 10}px)`,
        }}
      >
        <span
          style={{
            fontFamily: `"${enFont}", "Anton", sans-serif`,
            fontWeight: 400,
            fontSize: 24,
            color: accentColor,
            lineHeight: 1,
          }}
        >
          {index}
        </span>
        {index ? (
          <span
            style={{
              width: 1,
              height: 26,
              background: "rgba(255,255,255,0.28)",
            }}
          />
        ) : null}
        <span
          style={{
            fontFamily: `"${cjkFont}", "Noto Sans SC", sans-serif`,
            fontWeight: 700,
            fontSize: 28,
            color: "#FCFCF6",
            letterSpacing: 3,
            lineHeight: 1.3,
          }}
        >
          {title}
        </span>
      </div>
    </AbsoluteFill>
  );
}
