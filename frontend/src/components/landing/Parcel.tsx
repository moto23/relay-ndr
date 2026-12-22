import { BrandMark } from "../BrandMark";
import { Check } from "lucide-react";

// An illustrative waybill. Only the case workspace reads actual operator evidence.
export function Parcel() {
  return (
    <div className="parcel-art" aria-hidden="true">
      <svg viewBox="0 0 480 235" fill="none">
        <defs>
          <linearGradient id="paper" x2="1" y2="1">
            <stop stopColor="#e4e8db" /><stop offset="1" stopColor="#b4c2b6" />
          </linearGradient>
          <linearGradient id="box-face" x2="0" y2="1">
            <stop stopColor="#328e7f" /><stop offset="1" stopColor="#116054" />
          </linearGradient>
          <pattern id="bar-lines" width="16" height="26" patternUnits="userSpaceOnUse">
            <path d="M1 0v26m4-26v26m2-26v26m4-26v26m3-26v26" stroke="#143833" strokeWidth="1.5" />
          </pattern>
        </defs>
        <path d="M14 160 182 229 418 182 259 94Z" fill="#143833" opacity=".09" />
        <path d="M25 62 169 10 300 61 153 119Z" fill="#fdfdf6" stroke="#d4ddd4" />
        <path d="M25 62 153 115V218L25 162Z" fill="url(#box-face)" />
        <path d="M153 115 300 61V163L153 218Z" fill="url(#paper)" />
        <path d="M76 43 107 32 239 83V126L222 124 208 137V94Z" fill="#8bbaae" />
        <path d="M76 43 107 32 239 83 208 94Z" fill="#c8e6db" />
        <path d="M91 38 223 88V121" stroke="#61968a" strokeDasharray="4 3" />
        <g transform="translate(46 91) skewY(23)">
          <path d="M2 25 16 2h23l-6 11H22l-7 12Z" fill="white" />
          <path d="M45 16 31 39H8l6-11h11l7-12Z" fill="#b2dbcd" />
          <circle cx="24" cy="21" r="5" fill="#fff" />
          <rect y="47" width="88" height="22" rx="2" fill="#fffef9" />
          <rect x="4" y="50" width="80" height="16" fill="url(#bar-lines)" />
        </g>
      </svg>
      <div className="waybill">
        <div><BrandMark size={19} /> Delivery slip</div>
        <s>Missed attempt</s>
        <strong>Tomorrow morning</strong>
        <span><Check size={15} /> Confirmed</span>
      </div>
    </div>
  );
}
