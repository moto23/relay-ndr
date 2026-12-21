import { lazy, Suspense, useEffect, useState } from "react";
import { useReducedMotion } from "motion/react";
import { HeroSceneFallback } from "./HeroSceneFallback";

const LazyHeroRecoveryScene = lazy(async () => {
  const mod = await import("./HeroRecoveryScene");
  return { default: mod.HeroRecoveryScene };
});

function detectWebGL(): boolean {
  try {
    const canvas = document.createElement("canvas");
    const gl =
      canvas.getContext("webgl2", { failIfMajorPerformanceCaveat: false }) ||
      canvas.getContext("webgl", { failIfMajorPerformanceCaveat: false });
    return Boolean(gl);
  } catch {
    return false;
  }
}

export function HeroSceneSlot({ className = "" }: { className?: string }) {
  const reducedMotion = useReducedMotion();
  const [canRender3D, setCanRender3D] = useState(false);
  const [sceneFailed, setSceneFailed] = useState(false);

  useEffect(() => {
    if (reducedMotion) {
      setCanRender3D(false);
      return;
    }
    setCanRender3D(detectWebGL());
  }, [reducedMotion]);

  if (!canRender3D || sceneFailed) {
    return <HeroSceneFallback className={className} />;
  }

  return (
    <Suspense fallback={<HeroSceneFallback className={className} />}>
      <LazyHeroRecoveryScene
        className={className}
        onError={() => setSceneFailed(true)}
      />
    </Suspense>
  );
}
