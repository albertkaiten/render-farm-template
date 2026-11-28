import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

/**
 * Tes 3 detik: kartu berputar 3D (CSS transform) + teks.
 * Untuk 3D beneran (WebGL), tambahkan @remotion/three +
 * @react-three/fiber — pola matrix/artifact di workflow tetap sama.
 */
export const Test3s: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rotateY = interpolate(frame, [0, 90], [0, 360]);
  const pop = spring({ frame, fps, config: { damping: 14 } });
  const scale = interpolate(pop, [0, 1], [0.6, 1]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#f5f0e6",
        justifyContent: "center",
        alignItems: "center",
        perspective: 1200,
        fontFamily: "sans-serif",
      }}
    >
      <div
        style={{
          width: 560,
          height: 560,
          borderRadius: 48,
          backgroundColor: "#e86a17",
          transform: `rotateY(${rotateY}deg) scale(${scale})`,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          color: "#ffffff",
          fontSize: 96,
          fontWeight: 800,
        }}
      >
        3D
      </div>
      <div
        style={{
          marginTop: 64,
          fontSize: 64,
          fontWeight: 700,
          color: "#1a1a1a",
        }}
      >
        Tes Render 3 Detik
      </div>
      <div style={{ marginTop: 16, fontSize: 36, color: "#555555" }}>
        frame {frame + 1} / 90
      </div>
    </AbsoluteFill>
  );
};
