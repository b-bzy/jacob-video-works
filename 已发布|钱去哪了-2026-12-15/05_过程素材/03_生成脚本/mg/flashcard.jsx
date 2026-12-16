import React from "react";
import {
  AbsoluteFill,
  Img,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const BLANK = "208c474c-cc63-45a3-8247-7b2de333de78";

export default function Flashcard({ item }) {
  const p = item.props || {};
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const time = frame / fps;
  const dur = Math.max(0.8, Number(p.durationSeconds ?? 2.8));
  const font = p.fontFamily || "LiKe JianJian Ti";

  const enter = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 190, mass: 0.75 },
  });
  const exitStart = Math.max(0, dur - 0.28);
  const exit = interpolate(time, [exitStart, dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });

  const opacity = Math.min(1, enter * 1.5) * (1 - exit);
  const scale = 0.62 + 0.38 * enter - 0.05 * exit;
  const rotate = -1.2 + (1 - enter) * -6.5 - exit * 2.5;
  const translateY = (1 - enter) * 30 - exit * 16;

  const ids = [p.img1, p.img2, p.img3];
  const imgs = ids.filter((id) => id && id !== BLANK);
  const tileColors = [p.tile1Color, p.tile2Color, p.tile3Color];
  const tileWidth = Number(p.tileWidth ?? 280);
  const imageHeight = Number(p.imageHeight ?? 132);

  return (
    <AbsoluteFill style={{ pointerEvents: "none", fontFamily: `"${font}", "Noto Sans SC", sans-serif` }}>
      <div
        style={{
          position: "absolute",
          left: 68,
          top: 700,
          width: 900,
          boxSizing: "border-box",
          padding: "26px 34px 30px",
          background: "rgba(59, 42, 32, 0.97)",
          border: "3px solid #E3CAB2",
          borderRadius: 30,
          boxShadow:
            "9px 10px 0 rgba(105, 82, 62, 0.95), 9px 10px 0 3px rgba(148, 137, 35, 0.35)",
          transformOrigin: "30% 45%",
          opacity,
          transform: `translateY(${translateY.toFixed(2)}px) scale(${scale.toFixed(4)}) rotate(${rotate.toFixed(2)}deg)`,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            color: "#D6C86A",
            fontSize: 22,
            letterSpacing: 3,
            lineHeight: 1.2,
            marginBottom: 12,
          }}
        >
          <svg width="22" height="22" viewBox="0 0 40 40" style={{ flex: "0 0 22px" }}>
            <path
              d="M20 2 C22 13, 27 18, 38 20 C27 22, 22 27, 20 38 C18 27, 13 22, 2 20 C13 18, 18 13, 20 2 Z"
              fill="#948923"
            />
          </svg>
          <span>{p.kicker || "专有名词"}</span>
        </div>

        {imgs.length > 0 ? (
          <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 14 }}>
            {imgs.map((src, i) => (
              <div
                key={i}
                style={{
                  width: tileWidth,
                  height: imageHeight,
                  flex: `0 0 ${tileWidth}px`,
                  borderRadius: 18,
                  background: tileColors[i] || "#F9F7F0",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  padding: 12,
                  boxSizing: "border-box",
                  overflow: "hidden",
                }}
              >
                <Img
                  src={src}
                  style={{
                    maxWidth: "100%",
                    maxHeight: "100%",
                    width: "auto",
                    height: "auto",
                    objectFit: "contain",
                    display: "block",
                  }}
                />
              </div>
            ))}
          </div>
        ) : (
          <svg
            width="420"
            height="84"
            viewBox="0 0 420 84"
            style={{ display: "block", marginBottom: 10 }}
            aria-hidden="true"
          >
            <path
              d="M8 62 C 92 6, 176 92, 252 38 C 306 2, 352 24, 408 20"
              fill="none"
              stroke="#948923"
              strokeWidth="4"
              strokeLinecap="round"
              strokeDasharray="2 12"
            />
            <circle cx="10" cy="61" r="8" fill="#E3CAB2" />
            <circle cx="408" cy="20" r="8" fill="#E3CAB2" />
            <path
              d="M392 6 L396 15 L406 17 L398 23 L399 33 L391 27 L381 31 L384 21 L377 14 L387 14 Z"
              fill="#948923"
              opacity="0.9"
            />
          </svg>
        )}

        <div
          style={{
            color: "#F9F7F0",
            fontSize: 58,
            lineHeight: 1.16,
            letterSpacing: 1,
            fontWeight: 400,
          }}
        >
          {p.title || "名词"}
        </div>

        {p.subtitle ? (
          <div
            style={{
              color: "#E3CAB2",
              fontSize: 30,
              lineHeight: 1.28,
              marginTop: 5,
            }}
          >
            {p.subtitle}
          </div>
        ) : null}

        <svg
          width="100%"
          height="12"
          viewBox="0 0 840 12"
          preserveAspectRatio="none"
          style={{ display: "block", margin: "12px 0 10px" }}
          aria-hidden="true"
        >
          <path
            d="M4 7 C 80 2, 140 11, 216 6 C 292 1, 352 11, 428 6 C 504 1, 564 11, 640 6 C 712 2, 780 8, 836 5"
            fill="none"
            stroke="#948923"
            strokeWidth="3.6"
            strokeLinecap="round"
          />
        </svg>

        {p.info ? (
          <div
            style={{
              color: "#E3CAB2",
              fontSize: 28,
              lineHeight: 1.34,
              opacity: 0.94,
            }}
          >
            {p.info}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
}
