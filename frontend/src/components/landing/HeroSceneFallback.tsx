/**
 * Polished static isometric fallback rendered instantly before the lazy
 * Three.js scene loads, under prefers-reduced-motion, or when WebGL is unavailable.
 */
export function HeroSceneFallback({ className = "" }: { className?: string }) {
  return (
    <div
      className={`relative flex aspect-[4/3] w-full items-center justify-center ${className}`}
      role="img"
      aria-label="Stylized delivery parcel connected by a curved recovery route from a failed attempt to a verified destination"
    >
      <svg
        viewBox="0 0 640 480"
        fill="none"
        className="h-full w-full"
        aria-hidden="true"
      >
        <defs>
          <linearGradient id="platform-top" x1="120" y1="210" x2="520" y2="390" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#214745" stopOpacity="0.92" />
            <stop offset="100%" stopColor="#143232" stopOpacity="0.96" />
          </linearGradient>
          <linearGradient id="recovery-arc" x1="150" y1="300" x2="495" y2="230" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#E88C86" />
            <stop offset="48%" stopColor="#8EB9F3" />
            <stop offset="100%" stopColor="#A5D4C2" />
          </linearGradient>
          <linearGradient id="parcel-top" x1="250" y1="150" x2="390" y2="230" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#F6F4EE" />
            <stop offset="100%" stopColor="#DCD8CB" />
          </linearGradient>
          <linearGradient id="parcel-left" x1="240" y1="210" x2="320" y2="305" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#DCE9E3" />
            <stop offset="100%" stopColor="#A6C1B5" />
          </linearGradient>
          <linearGradient id="parcel-right" x1="320" y1="210" x2="400" y2="305" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#94B5A9" />
            <stop offset="100%" stopColor="#6D8F84" />
          </linearGradient>
        </defs>

        {/* Elevated architectural platform */}
        <path
          d="M320 422L60 292L60 310L320 440L580 310L580 292L320 422Z"
          fill="#0B1E1F"
        />
        <path
          d="M320 162L580 292L320 422L60 292L320 162Z"
          fill="url(#platform-top)"
          stroke="#A5D4C2"
          strokeOpacity="0.24"
          strokeWidth="1.2"
        />

        {/* Subtle isometric routing grid */}
        <g stroke="#A5D4C2" strokeOpacity="0.1" strokeWidth="1">
          <path d="M125 259.5L385 389.5" />
          <path d="M190 227L450 357" />
          <path d="M255 194.5L515 324.5" />
          <path d="M515 259.5L255 389.5" />
          <path d="M450 227L190 357" />
          <path d="M385 194.5L125 324.5" />
        </g>

        {/* Direct interrupted ground route (subtle dashed coral) */}
        <path
          d="M150 302L320 358L492 278"
          stroke="#E88C86"
          strokeOpacity="0.32"
          strokeWidth="2"
          strokeDasharray="6 8"
        />

        {/* Curved recovery arc lifting above the hub */}
        <path
          d="M150 294C215 110 425 96 492 270"
          stroke="url(#recovery-arc)"
          strokeWidth="4.5"
          strokeLinecap="round"
        />
        <path
          d="M150 294C215 110 425 96 492 270"
          stroke="#F6F4EE"
          strokeOpacity="0.4"
          strokeWidth="1.2"
          strokeDasharray="2 12"
          strokeLinecap="round"
        />

        {/* Soft parcel shadow */}
        <ellipse cx="320" cy="306" rx="84" ry="42" fill="#081617" fillOpacity="0.46" />

        {/* Stylized delivery parcel */}
        <path d="M320 156L404 198L320 240L236 198L320 156Z" fill="url(#parcel-top)" />
        <path d="M236 198L320 240V324L236 282V198Z" fill="url(#parcel-left)" />
        <path d="M404 198L320 240V324L404 282V198Z" fill="url(#parcel-right)" />
        {/* Architectural tape strap */}
        <path d="M276 178L360 220L346 227L262 185L276 178Z" fill="#214745" fillOpacity="0.88" />
        <path d="M346 227L360 220V256L346 263V227Z" fill="#173433" />
        {/* Crisp mint routing seal */}
        <path d="M254 228L286 244V260L254 244V228Z" fill="#A5D4C2" fillOpacity="0.92" />

        {/* Origin dock marker (Failed delivery — coral) */}
        <g transform="translate(150 294)">
          <ellipse cx="0" cy="8" rx="28" ry="14" fill="#E88C86" fillOpacity="0.16" stroke="#E88C86" strokeOpacity="0.55" strokeWidth="1.4" />
          <circle cx="0" cy="0" r="8" fill="#E88C86" />
          <circle cx="0" cy="0" r="14" stroke="#E88C86" strokeOpacity="0.45" strokeWidth="1.4" />
        </g>

        {/* Mid-route confirmation node (blue) */}
        <g transform="translate(320 118)">
          <circle cx="0" cy="0" r="7" fill="#8EB9F3" />
          <circle cx="0" cy="0" r="13" stroke="#8EB9F3" strokeOpacity="0.45" strokeWidth="1.4" />
        </g>

        {/* Verified destination pad (mint teal) */}
        <g transform="translate(492 270)">
          <ellipse cx="0" cy="8" rx="34" ry="17" fill="#A5D4C2" fillOpacity="0.16" stroke="#A5D4C2" strokeOpacity="0.7" strokeWidth="1.5" />
          <circle cx="0" cy="0" r="9" fill="#A5D4C2" />
          <circle cx="0" cy="0" r="16" stroke="#A5D4C2" strokeOpacity="0.45" strokeWidth="1.4" />
        </g>
      </svg>
    </div>
  );
}
