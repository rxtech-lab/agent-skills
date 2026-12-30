import { AbsoluteFill, useCurrentFrame } from "remotion";

export const COMPOSITION_FPS = 24;
export const COMPOSITION_DURATION_IN_FRAMES = 72;
export const COMPOSITION_WIDTH = 1280;
export const COMPOSITION_HEIGHT = 720;

const amber = "#FFB454";
const ice = "#86E7DE";
const progress = (t: number) => Math.min(1, Math.max(0, t));
const ease = (t: number) => t * t * (3 - 2 * t);

export const MyComposition = () => {
  const frame = useCurrentFrame();
  const travel = ease(progress(frame / 28));
  const spread = ease(progress((frame - 28) / 32));
  const radius = 24 + 220 * spread;
  const pulse = 1 + 0.12 * Math.sin(frame * Math.PI / 12);

  return (
    <AbsoluteFill style={{ backgroundColor: "#101D30" }}>
      {/* A signal reaches the hub, then lights the network from the center out. */}
      <div style={{ position: "absolute", left: 120, top: 357, height: 6,
        width: 520 * travel, backgroundColor: amber, opacity: 1 - spread }} />
      {Array.from({ length: 8 }, (_, i) => {
        const angle = (i + 0.5) * Math.PI / 4;
        const x = Math.cos(angle) * radius;
        const y = Math.sin(angle) * radius;
        const size = 16 + 16 * ease(progress((frame - 48 - i) / 12));
        return (
          <AbsoluteFill key={i} style={{ opacity: progress((frame - 26) / 8) }}>
            <div style={{ position: "absolute", left: 640 + x / 2 - radius / 2,
              top: 358 + y / 2, width: radius, height: 4, backgroundColor: "#377384",
              transform: "rotate(" + angle * 180 / Math.PI + "deg)" }} />
            <div style={{ position: "absolute", left: 640 + x - size / 2,
              top: 360 + y - size / 2, width: size, height: size, borderRadius: size,
              backgroundColor: ice }} />
          </AbsoluteFill>
        );
      })}
      <div style={{ position: "absolute", top: 324, left: 84 + 520 * travel,
        width: 72, height: 72, borderRadius: 36, backgroundColor: amber,
        transform: "scale(" + pulse + ")" }} />
    </AbsoluteFill>
  );
};
