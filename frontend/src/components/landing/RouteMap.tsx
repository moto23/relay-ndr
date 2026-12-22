// An original, fictional street plan. Reuse the city blocks as SVG symbols
// to keep both first paint and the reduced-motion version independent of WebGL.
const route = "M95 318 215 387Q230 396 245 387L485 249Q500 240 515 249L635 318";

function Block({
  height,
  width = 51,
  depth = 40,
  color = "#fffef9",
}: {
  height: number;
  width?: number;
  depth?: number;
  color?: string;
}) {
  const w = width,
    d = depth,
    h = height;
  const wall = (length: number, side: number) => (
    <g transform={`matrix(${side * 0.866} -.5 0 1 0 0)`}>
      <rect
        width={length}
        y={-h}
        height={h}
        fill={side === 1 ? "#c4ccc5" : "#e0e4dd"}
      />
      {Array.from({ length: Math.floor((h - 3) / 10) }, (_, i) => (
        <path
          key={i}
          d={`M4 ${-h + 7 + i * 10}h${length - 6}`}
          stroke={side === 1 ? "#99a9a2" : "#b7c6bc"}
          strokeWidth="4"
          strokeDasharray="5 3"
        />
      ))}
    </g>
  );
  return (
    <>
      <path
        d={`M${-w * 0.866} ${-w / 2}l${w * 0.866} ${w / 2}h${h * 0.63}l${d * 0.866} ${-d / 2} -${w * 0.866} ${-w / 2}Z`}
        fill="#385548"
        opacity=".14"
      />
      {wall(w, -1)}
      {wall(d, 1)}
      <g transform={`matrix(-.866 -.5 .866 -.5 0 ${-h})`}>
        <rect width={w} height={d} fill={color} />
        <rect
          x="3"
          y="3"
          width={w - 6}
          height={d - 6}
          fill="none"
          stroke="#d3dad1"
          strokeWidth="1.2"
        />
        <rect x="10" y="10" width="13" height="9" fill="#cbd2ca" />
        <rect x="9" y="12" width="11" height="7" fill="#f5f5ef" />
        <path d="M32 8v12m4-12v12" stroke="#d7dfd7" strokeWidth="2" />
      </g>
    </>
  );
}

function CityDefs() {
  return (
    <defs>
      <linearGradient id="leaves">
        <stop stopColor="#b5cfad" />
        <stop offset="1" stopColor="#679480" />
      </linearGradient>
      <linearGradient id="van-side" x2="0" y2="1">
        <stop stopColor="#2c9181" />
        <stop offset="1" stopColor="#156459" />
      </linearGradient>
      <linearGradient id="pin" x2="1" y2="1">
        <stop stopColor="#3da694" />
        <stop offset="1" stopColor="#095549" />
      </linearGradient>
      <radialGradient id="map-edge">
        <stop offset=".35" stopColor="white" />
        <stop offset=".68" stopColor="white" stopOpacity=".88" />
        <stop offset="1" stopColor="white" stopOpacity="0" />
      </radialGradient>
      <mask id="vignette">
        <ellipse cx="430" cy="327" rx="445" ry="312" fill="url(#map-edge)" />
      </mask>
      <g id="tree">
        <ellipse rx="12" ry="4" cx="7" cy="1" fill="#5e8164" opacity=".26" />
        <path d="M0 0v-9" stroke="#63765d" strokeWidth="2" />
        <ellipse cy="-13" ry="11" rx="7" fill="url(#leaves)" />
      </g>
      <g id="park">
        <path d="M0-65 112 0 0 65 -112 0Z" fill="#cbdcc3" />
        <path
          d="M-50-35Q-46 0 0 0T56 32 M0 0Q-12 25 -58 29"
          fill="none"
          stroke="#f5f3dc"
          strokeWidth="4"
        />
        {Array.from({ length: 20 }, (_, i) => (
          <use
            href="#tree"
            x={((i * 37) % 132) - 65}
            y={Math.floor(i / 5) * 14 - 24}
            key={i}
          />
        ))}
      </g>
      {[
        [28, 39, 24, 25],
        [50, 26, 34, 19],
        [16, 16, 16, 16],
        [86, 56, 32, 20],
        [42, 32, 60, 43],
      ].map((heights, i) => (
        <g id={`block${i}`} key={i}>
          <path d="M0-65 112 0 0 65 -112 0Z" fill="#e5e8df" />
          {heights.map((height, j) => (
            <g
              transform={`translate(${[1, -46, 48, 1][j]} ${[-4, 22, 22, 50][j]})`}
              key={j}
            >
              <Block height={height} color={i === 2 ? "#d1e0db" : "#fffefa"} />
            </g>
          ))}
          <use href="#tree" x="-83" y="9" />
          <use href="#tree" x="-63" y="21" />
          <use href="#tree" x="70" y="20" />
        </g>
      ))}
      <pattern
        id="roads"
        width="270"
        height="156"
        patternUnits="userSpaceOnUse"
        x="95"
        y="6"
      >
        <path d="M0 0 270 156M0 156 270 0" stroke="white" strokeWidth="20" />
        <path
          d="M0 0 270 156M0 156 270 0"
          stroke="#cdd4cb"
          strokeDasharray="6 5"
        />
      </pattern>
    </defs>
  );
}

function Van() {
  return (
    <g transform="translate(359 320) scale(1.14)">
      <ellipse
        rx="59"
        ry="20"
        transform="rotate(-22)"
        fill="#223b38"
        opacity=".24"
      />
      <path d="M-59-31 -2-64 27-48 27-9 -30 24 -59 8Z" fill="#105648" />
      <path d="M-59-31 -2-64 27-48 -30-15Z" fill="#5eb3a1" />
      <path d="M-30-15 27-48 27-9 -30 24Z" fill="url(#van-side)" />
      <path d="M-55-23 -34-11V15L-55 3Z" fill="#195f55" stroke="#083f37" />
      <path d="M-45-17V9M-58 5l26 15" stroke="#123d37" strokeWidth="2" />
      <path d="M-57-2l3 2m15 8 4 2" stroke="#ff9b69" strokeWidth="4" />
      <path
        d="M-15 -4h9l6-14h11m-18 10 6-13h10"
        fill="none"
        stroke="white"
        strokeWidth="3"
        transform="skewY(-12)"
      />
      <path d="M5-38 21-47 43-35 55-18 56-8 28 8 21 4 21-27Z" fill="#d4e2dd" />
      <path d="M5-38 21-47 43-35 27-26Z" fill="#fff" />
      <path d="M28-25 42-33 49-21 28-9Z" fill="#243e3c" />
      <path d="M51-20 55-14 56-8 28 8V-6Z" fill="#e6efeb" />
      <path d="M27 6 57-11" stroke="#30483e" strokeWidth="4" />
      <path d="M29-3l5-3m17-10 4-2" stroke="#fff" strokeWidth="3.5" />
      {[-18, 18, 43].map((x, i) => (
        <g key={x} transform={`translate(${x} ${[17, -3, -4][i]}) skewY(-30)`}>
          <circle r="7.5" fill="#172f2d" />
          <circle cx="1" r="4" fill="#a0b1aa" />
          <circle cx="1" r="2" fill="#354b47" />
        </g>
      ))}
    </g>
  );
}

export function RouteMap() {
  return (
    <svg
      viewBox="0 0 800 620"
      className="route-map"
      aria-label="Illustrated delivery route from a missed stop to a confirmed address"
      role="img"
    >
      <CityDefs />
      <g id="delivery-district" mask="url(#vignette)">
        <rect width="800" height="620" fill="#e8eae3" />
        <rect width="800" height="620" fill="url(#roads)" />
        {Array.from({ length: 10 }, (_, i) =>
          Array.from({ length: 4 }, (_, j) => {
            const x = 95 + 270 * j - (i % 2 === 0 ? 135 : 0),
              y = 6 + 78 * i;
            const park = (i + 2 * j) % 6 === 0 || (i === 5 && j === 2);
            return (
              <use
                key={j}
                href={park ? "#park" : "#block" + ((3 * i + j * 7) % 5)}
                x={x}
                y={y}
              />
            );
          }),
        )}
        <path
          d="M-20 390 Q140 650 378 512T850 415"
          fill="none"
          stroke="#f8fbf4"
          strokeWidth="85"
        />
        <path
          d="M-20 390 Q140 650 378 512T850 415"
          fill="none"
          stroke="#a8d3cb"
          strokeWidth="70"
        />
        <path
          d="M-20 390 Q140 650 378 512T850 415"
          fill="none"
          stroke="#e0f2ea"
          strokeWidth="1.6"
          strokeDasharray="34 14 65 52"
        />
        <path
          d="M365 474 514 560M635 318 793 409"
          stroke="#acbdb6"
          strokeWidth="26"
        />
        <path
          d="M365 474 514 560M635 318 793 409"
          stroke="white"
          strokeWidth="21"
        />
        <path
          d="M365 474 514 560M635 318 793 409"
          stroke="#ccd3c7"
          strokeDasharray="8 5"
        />
      </g>
      <path
        d={route}
        stroke="white"
        strokeWidth="13"
        strokeLinejoin="round"
        fill="none"
      />
      <path
        d={route}
        stroke="#168976"
        strokeWidth="7"
        strokeLinejoin="round"
        fill="none"
      />
      <path
        className="route-flow"
        d={route}
        stroke="#b7fce2"
        strokeWidth="3.5"
        strokeLinecap="round"
        strokeDasharray="9 125"
        fill="none"
      />
      <g className="route-van"><Van /></g>
      <ellipse cx="95" cy="318" rx="24" ry="14" fill="#e78e4f" opacity=".23" />
      <circle
        cx="95"
        cy="318"
        r="11"
        fill="#c65e33"
        stroke="white"
        strokeWidth="4"
      />
      <ellipse cx="635" cy="318" rx="38" ry="20" fill="#087967" opacity=".18" />
      <ellipse
        cx="635"
        cy="318"
        rx="21"
        ry="11"
        fill="none"
        stroke="#268772"
        strokeWidth="2"
      />
      <g className="route-pin">
        <path
          fill="url(#pin)"
          d="M635 318C630 314 592 274 592 246a43 43 0 0 1 86 0c0 28-38 68-43 72Z"
        />
        <circle cx="635" cy="246" r="24" fill="white" />
        <path
          d="m625 246 7 7 14-16"
          stroke="#207864"
          strokeWidth="5"
          strokeLinecap="round"
          fill="none"
        />
      </g>
    </svg>
  );
}

// A second camera on the same street plan, with no duplicate city geometry.
export function JourneyMap() {
  return (
    <svg className="journey-map" viewBox="20 124 700 372" aria-hidden="true">
      <use href="#delivery-district" />
      <path d={route} fill="none" stroke="white" strokeWidth="18" />
      <path d={route} fill="none" stroke="#9eb8ad" strokeWidth="5" strokeDasharray="8 8" />
      <path className="journey-trace" d={route} fill="none" stroke="currentColor"
        strokeWidth="9" strokeLinecap="round" pathLength="1" strokeDasharray="1" />
      <circle cx="95" cy="318" r="13" fill="#c65e33" stroke="white" strokeWidth="5" />
      <circle cx="635" cy="318" r="17" fill="white" stroke="currentColor" strokeWidth="6" />
      <circle className="journey-marker" r="12" fill="currentColor" stroke="white" strokeWidth="4"
        style={{ offsetPath: `path('${route}')` }} />
    </svg>
  );
}
