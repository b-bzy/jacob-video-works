// Alex 套件 · 大字层 / 砸词（逐词出现 + 错位）—— 对应样例库 F10 / F11
// 用法：整块铺满画布（1920x1080），避开放人物的一侧；词逐个上浮入场，重音词换橙色。
// 参考位置：0:04「these VISUALS」/ 1:11「MANY WAYS」/ 3:03「FULL DELIVERY.」
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";

const EASE_OUT = Easing.bezier(0.16, 1, 0.3, 1);
const EASE_IN = Easing.in(Easing.cubic);
const CJK = /[\u3400-\u9fff\uf900-\ufaff]/;

export default function BigWords({ item }) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const time = frame / fps;
  const total = durationInFrames / fps;

  const props = item.props ?? {};
  const words = (props.words ?? "FULL DELIVERY.")
    .split(/\s+/)
    .filter(Boolean);
  const accents = new Set(
    (props.accentWords ?? "DELIVERY.")
      .split(/\s+/)
      .filter(Boolean)
  );
  const kicker = props.kicker ?? "";
  const side = props.side ?? "right";
  const accentColor = props.accentColor ?? "#D26D15";
  const textColor = props.textColor ?? "#FCFCF6";
  const wordSize = props.wordSize ?? 168;
  const stagger = props.stagger ?? 0.12;
  const exitFade = props.exitFade ?? 0.25;
  const cjkFont = props.cjkFont ?? "ZCOOL QingKe HuangYou";
  const enFont = props.enFont ?? "Anton";

  // 出场：最后一个词落定后统一淡出（EASE_IN，干脆）；exitFade<=0 = 硬切，跳过插值
  const exitStart = Math.max(0, total - exitFade);
  const exit = exitFade > 0
    ? interpolate(time, [exitStart, total], [1, 0], {
        extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_IN,
      })
    : 1;

  const kickerIn = interpolate(time, [0.02, 0.26], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
  });

  const isRight = side === "right";
  const isTop = side === "top";

  const blockStyle = {
    position: "absolute",
    display: "flex",
    flexDirection: "column",
    ...(isTop
      ? { top: "16%", left: 0, right: 0, alignItems: "center", textAlign: "center" }
      : isRight
        ? { top: "32%", right: 110, alignItems: "flex-end", textAlign: "right" }
        : { top: "32%", left: 110, alignItems: "flex-start", textAlign: "left" }),
  };

  return (
    <AbsoluteFill style={{ opacity: exit }}>
      <div style={blockStyle}>
        {kicker ? (
          <div
            style={{
              fontFamily: `"Noto Sans SC", sans-serif`,
              fontWeight: 500,
              fontSize: 32,
              color: "rgba(252,252,246,0.78)",
              letterSpacing: 2,
              lineHeight: 1.35,
              opacity: kickerIn,
              transform: `translateY(${(1 - kickerIn) * 16}px)`,
              marginBottom: 18,
            }}
          >
            {kicker}
          </div>
        ) : null}

        {words.map((w, i) => {
          const start = 0.1 + i * stagger;
          const enter = interpolate(time, [start, start + 0.24], [0, 1], {
            extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE_OUT,
          });
          const isAccent = accents.has(w);
          const hasCJK = CJK.test(w);
          // 错位：奇数行水平缩进（参考片的三行错位排版）
          const indent = i % 2 === 1 ? 64 : 0;
          const margin = isRight ? { marginRight: indent } : { marginLeft: indent };
          return (
            <div
              key={`${w}-${i}`}
              style={{
                fontFamily: hasCJK
                  ? `"${cjkFont}", "Noto Sans SC", sans-serif`
                  : `"${enFont}", "Anton", sans-serif`,
                fontWeight: 400,
                fontSize: wordSize,
                color: isAccent ? accentColor : textColor,
                lineHeight: 1.16,
                letterSpacing: hasCJK ? 4 : 1,
                opacity: enter,
                transform: `translateY(${(1 - enter) * 60}px)`,
                ...margin,
              }}
            >
              {w}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
}
