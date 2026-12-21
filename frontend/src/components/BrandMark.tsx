export function BrandMark({ size = 24 }: { size?: number }) {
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
        fill="rgba(45, 212, 191, 0.12)"
        stroke="rgba(45, 212, 191, 0.45)"
        strokeWidth="1.25"
      />
      <path
        d="M7.5 18.5L12 14L15.2 16.5L20.5 9.5"
        stroke="#2DD4BF"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="M16.5 9.5H20.5V13.5"
        stroke="#2DD4BF"
        strokeWidth="2"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="7.5" cy="18.5" r="1.5" fill="#2DD4BF" />
    </svg>
  );
}
