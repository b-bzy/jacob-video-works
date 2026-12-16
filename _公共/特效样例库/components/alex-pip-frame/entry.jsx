// Alex 套件 · 画中画框（PiP chrome）—— 对应样例库 F02 + F21
// 用法：整块铺满画布（1920x1080）放在最上层。它只画「框」：主卡描边+外发光、
// 右上圆形人像窗的圆环、卡内水印、卡下方的 A/B 分段控件。
// 画面本身用时间线轨道摆：V1=虚化背景（同素材放大+高斯模糊+压暗），V2=B-roll 缩到卡内
// （对齐 cardX/Y/W/H），V3=真人缩成圆窗（对齐 circleX/Y/R）。三层与本 MG 同帧起收。
// 参考位置：0:22–0:33（A/B 控件每 0.8 秒交替）
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);

export default function PipFrame({ item }) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const time = frame / fps;

  const props = item.props ?? {};
  const cardX = props.cardX ?? 96;
  const cardY = props.cardY ?? 170;
  const cardW = props.cardW ?? 1000;
  const cardH = props.cardH ?? 580;
  const cardRadius = props.cardRadius ?? 28;
  const circleX = props.circleX ?? 1560;
  const circleY = props.circleY ?? 250;
  const circleR = props.circleR ?? 150;
  const sourceLabel = props.sourceLabel ?? "画面来源：对标视频";
  const showAB = props.showAB ?? true;
  const abLabelA = props.abLabelA ?? "A · 口播镜头";
  const abLabelB = props.abLabelB ?? "B · 插入画面";
  const abActive = props.abActive ?? "A";
  const accentColor = props.accentColor ?? "#D26D15";
  const frameColor = props.frameColor ?? "#FFFFFF";
  const cjkFont = props.cjkFont ?? "Noto Sans SC";

  // 入场 0.3s：轻微整体缩放 + 淡入，与时间线上素材的关键帧同帧起
  const enter = interpolate(time, [0, 0.3], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });

  const barTop = cardY + cardH + 26;

  const segStyle = (isActive, isAccentFill) => ({
    flex: 1,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 28,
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
      style={{
        opacity: enter,
        transform: `scale(${0.985 + 0.015 * enter})`,
        transformOrigin: "50% 50%",
      }}
    >
      {/* 1. 主卡描边：圆角 + 白描边 + 外发光 + 内侧 1px 亮线（内部透明，露出 V2 的 B-roll） */}
      <div
        style={{
          position: "absolute",
          left: cardX,
          top: cardY,
          width: cardW,
          height: cardH,
          borderRadius: cardRadius,
          border: `3px solid rgba(255,255,255,0.92)`,
          boxShadow: `0 28px 90px rgba(0,0,0,0.45), inset 0 0 0 1px rgba(255,255,255,0.14)`,
        }}
      />

      {/* 2. 卡内水印（左下角小字） */}
      {sourceLabel ? (
        <div
          style={{
            position: "absolute",
            left: cardX + 24,
            top: cardY + cardH - 48,
            fontFamily: `"${cjkFont}", "Noto Sans SC", sans-serif`,
            fontWeight: 500,
            fontSize: 22,
            color: "rgba(255,255,255,0.62)",
            letterSpacing: 1,
            lineHeight: 1.3,
          }}
        >
          {sourceLabel}
        </div>
      ) : null}

      {/* 3. 圆形人像窗圆环（真人在 V3 上缩成圆形蒙版，与本环对齐） */}
      <div
        style={{
          position: "absolute",
          left: circleX - circleR,
          top: circleY - circleR,
          width: circleR * 2,
          height: circleR * 2,
          borderRadius: "50%",
          border: `3px solid ${frameColor}`,
          boxShadow: `0 18px 60px rgba(0,0,0,0.5)`,
        }}
      />

      {/* 4. A / B 分段控件（卡正下方，宽度与卡一致；硬切状态，交替时换实例） */}
      {showAB ? (
        <div
          style={{
            position: "absolute",
            left: cardX,
            top: barTop,
            width: cardW,
            height: 56,
            borderRadius: 28,
            background: "rgba(16,15,13,0.6)",
            border: "1px solid rgba(255,255,255,0.18)",
            display: "flex",
          }}
        >
          <div style={segStyle(abActive === "A", false)}>{abLabelA}</div>
          <div style={{ width: 1, background: "rgba(255,255,255,0.22)", margin: "10px 0" }} />
          <div style={segStyle(abActive === "B", true)}>{abLabelB}</div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
}
