import React from "react";
import { Composition } from "remotion";
import { Test3s } from "./Test3s";

export const Root: React.FC = () => {
  return (
    <Composition
      id="Test3s"
      component={Test3s}
      durationInFrames={90}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
