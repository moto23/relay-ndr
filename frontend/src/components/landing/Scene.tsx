import { useRef, useState, type ReactNode } from "react";
import { useInView } from "motion/react";
import { Pause, Play, RotateCcw } from "lucide-react";

// CSS owns the finite sequence. Re-key only the illustration to retain keyboard focus.
export function Scene({
  name, className, children,
}: {
  name: string;
  className: string;
  children: ReactNode;
}) {
  const frame = useRef<HTMLDivElement>(null);
  const visible = useInView(frame, { amount: 0.12 });
  const [paused, setPaused] = useState(false);
  const [finished, setFinished] = useState(false);
  const [run, setRun] = useState(0);
  return (
    <div ref={frame} className={`scene ${className}`} data-playing={visible && !paused}>
      <div className="sequence" key={run} onAnimationEnd={event => {
        if (event.animationName === "scene-end") setFinished(true);
      }}>
        {children}
      </div>
      <div className="scene-controls">
        <button type="button" aria-label={`${finished ? "Replay" : paused ? "Resume" : "Pause"} ${name}`}
          onClick={() => {
            if (finished) {
              setRun(n => n + 1);
              setFinished(false);
              setPaused(false);
            } else setPaused(!paused);
          }}>
          {finished ? <RotateCcw size={15} /> : paused ? <Play size={15} /> : <Pause size={15} />}
          {finished ? "Replay" : paused ? "Resume" : "Pause"}
        </button>
      </div>
    </div>
  );
}
