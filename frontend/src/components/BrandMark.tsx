export function BrandMark({ size = 26 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 28 28"
      fill="none"
      aria-hidden="true"
      className="shrink-0"
    >
      <rect
        x="1"
        y="1"
        width="26"
        height="26"
        rx="7"
        fill="#17212D"
        stroke="#324155"
        strokeWidth="1.25"
      />
      {/* Relay network path: interrupted delivery redirected onto verified route */}
      <path
        d="M6.5 18.5H11.5L15.5 9.5H21.5"
        stroke="#71CDBC"
        strokeWidth="1.9"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="6.5" cy="18.5" r="2.1" fill="#E88C86" />
      <circle cx="13.5" cy="14" r="1.6" fill="#8EB9F3" />
      <circle cx="21.5" cy="9.5" r="2.1" fill="#71CDBC" />
    </svg>
  );
}
