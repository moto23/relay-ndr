export function BrandMark({ size = 28 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      aria-hidden="true"
      className="shrink-0"
      fill="none"
    >
      <path d="M2 19 11 4h15l-4 7h-7l-5 8Z" fill="#287d72" />
      <path d="m30 13-9 15H6l4-7h7l5-8Z" fill="#142f2d" />
      <circle cx="16" cy="16" r="3.2" fill="#43998a" />
    </svg>
  );
}
