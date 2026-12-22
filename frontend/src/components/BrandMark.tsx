import mark from "../brandmark.svg";

export function BrandMark({ size = 28 }: { size?: number }) {
  return <img src={mark} width={size} height={size} alt="" className="shrink-0" />;
}
