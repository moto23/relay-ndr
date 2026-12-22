// A continuous streetscape, composed in layers so only the moving parts repaint.
function Wheel({ x }: { x: number }) {
  return (
    <g transform={`translate(${x} 599)`}>
      <circle r="41" fill="#112c2b" />
      <circle r="31" fill="#23403d" stroke="#48625c" strokeWidth="2" />
      <circle r="22" fill="#dbded0" />
      <g className="spokes" stroke="#71877e" strokeWidth="5">
        <path d="M-17 0H17M0-17V17M-12-12 12 12M-12 12 12-12" />
      </g>
      <circle r="10" fill="#f8f6eb" stroke="#3f635a" strokeWidth="3" />
    </g>
  );
}

function Van() {
  return (
    <g className="route-van">
      <ellipse cx="906" cy="638" rx="248" ry="12" fill="#092d2b" opacity=".44" />
      <path fill="#123733" d="M690 515H1128V600H690Z" />
      <path d="M680 572V411Q680 397 703 397H968Q1012 397 1034 425L1092 493 1134 507Q1151 513 1151 537V580L1111 591Q1099 538 1054 542Q1013 544 1005 596H839Q833 541 786 541Q742 541 733 594L686 590Z" fill="url(#enamel)" stroke="#144e47" strokeWidth="3" />
      <path d="M682 411Q682 395 703 395H978Q1009 395 1036 426L1094 493 1137 507 1150 537 1149 574H1108Q1092 541 1054 542Q1020 542 1008 574H964V410Z" fill="#f6f2df" />
      <path d="M687 410H955M698 424V544H943V424Z" stroke="#79b8a3" strokeWidth="2" fill="none" opacity=".66" />
      <path d="M968 515V423H1004Q1016 423 1028 438L1073 494V512Z" fill="#123e3c" />
      <path d="M975 431H1007L1058 496H975Z" fill="#93bfaf" />
      <path d="M981 431H1007L1058 496H1032Z" fill="#d6e4d6" />
      <path d="M966 520V570H1001Q1015 534 1069 533V517Z" fill="none" stroke="#a9b6a9" strokeWidth="2" />
      <path d="M966 581H841M732 581H684" stroke="#acd5b9" strokeWidth="6" />
      <path d="M1076 484h-21v20h21M977 529h23M673 576h48v16h-48M1116 569h42v22h-42" fill="#1a4540" stroke="#1a4540" strokeWidth="5" strokeLinejoin="round" />
      <path d="M683 503v39" stroke="#f08b58" strokeWidth="10" />
      <path d="M1123 522h24v20h-17Z" fill="#ffd292" />
      <g transform="translate(717 453) scale(1.6)">
        <path d="M2 19 11 4h15l-4 7h-7l-5 8Z" fill="#fffef5" />
        <path d="m30 13-9 15H6l4-7h7l5-8Z" fill="#b4e0cf" />
        <circle cx="16" cy="16" r="3.2" fill="#ffdfab" />
      </g>
      <text x="775" y="490" fill="#fffef5" fontSize="32" letterSpacing="-1.4" fontWeight="600">RelayNDR</text>
      <Wheel x={786} /><Wheel x={1058} />
    </g>
  );
}

export function RouteMap() {
  return (
    <svg viewBox="0 0 1440 700" className="route-map" aria-hidden="true" fill="none">
      <defs>
        <linearGradient id="enamel" x2="0" y2="1">
          <stop stopColor="#299283" /><stop offset="1" stopColor="#0c554c" />
        </linearGradient>
        <linearGradient id="dawn" x1="0" y1="1" x2=".86" y2=".1">
          <stop offset=".2" stopColor="#f8f7f1" /><stop offset=".62" stopColor="#fff1d4" /><stop offset="1" stopColor="#b7d9cd" />
        </linearGradient>
        <linearGradient id="haze">
          <stop stopColor="#f8f7f1" /><stop offset=".44" stopColor="#f8f7f1" stopOpacity=".98" /><stop offset=".68" stopColor="#f8f7f1" stopOpacity="0" />
        </linearGradient>
        <pattern id="windows" width="25" height="37" patternUnits="userSpaceOnUse">
          <rect width="11" height="19" x="6" y="8" fill="#54877e" opacity=".22" />
        </pattern>
        <pattern id="stripes" width="26" height="40" patternUnits="userSpaceOnUse">
          <path d="M6 0V40" stroke="#f9e4c4" strokeWidth="12" />
        </pattern>
        <g id="balcony">
          <path d="M0 95V29A32 32 0 0 1 64 29V95Z" fill="#265950" stroke="#fff0d3" strokeWidth="8" />
          <path d="M32 1V90M0 32H64" stroke="#abd1b3" strokeWidth="3" />
          <path d="M-12 59H76V96H-12Z" fill="#416f61" stroke="#12423b" strokeWidth="3" />
          <path d="M-10 77H76" stroke="#123f37" strokeWidth="33" strokeDasharray="3 6" />
        </g>
        <path id="gull" d="M0 0Q12-3 20 8Q27-5 42-5" stroke="#386c61" strokeWidth="3" strokeLinecap="round" />
        <g id="tree-crown" fill="#226a59">
          <path d="M0 0Q-65-81-112 8Q-57-27 0 0M0 0Q-28-107-92-65Q-51-62 0 0M0 0Q47-100 91-56Q50-68 0 0M0 0Q53-46 112 18Q45-16 0 0M0 0Q79 1 70 70Q55 22 0 0M0 0Q-64-30-64 70Q-46 17 0 0" />
        </g>
      </defs>
      <rect width="1440" height="700" fill="url(#dawn)" />
      <circle cx="1060" cy="287" r="168" fill="#ffdfaa" />
      <circle cx="1060" cy="287" r="137" fill="#fff3cf" />
      <g className="skyline">
        <g className="birds">
          <use href="#gull" x="769" y="154" /><use href="#gull" x="837" y="131" />
          <use href="#gull" transform="translate(783 110) scale(.6)" />
        </g>
        <path d="M0 420H490V355H608V307H650V275H683V319H737V245H764V236H795V245H820V392H875V326H945V360H1024V291H1098V363H1220V560H0Z" fill="#a6c6b5" />
        <path d="M609 322H720V518H609ZM740 256H820V490H740ZM882 334H940V495H882ZM1026 295H1092V490H1026Z" fill="url(#windows)" />
        <path d="M450 466Q560 339 733 438Q887 349 974 419Q1061 351 1184 408V564H450Z" fill="#6ba18e" />
        <path d="M350 465H1265M350 494H1265" stroke="#386f63" strokeWidth="13" />
        <path d="M403 480H1200" stroke="#d0d6b4" strokeWidth="20" />
        <path d="M435 531H1184" stroke="#4c7867" strokeWidth="78" strokeDasharray="28 140" />
      </g>
      <g className="doorstep">
        <path d="M1184 193 1440 126V557H1184Z" fill="#f2c397" />
        <path d="M1184 193 1118 236V558H1184Z" fill="#c38361" />
        <path d="M1110 236 1184 189 1440 122M1110 360 1184 329 1440 294" stroke="#fcdfb1" strokeWidth="15" />
        <use href="#balcony" x="1221" y="208" /><use href="#balcony" x="1340" y="180" />
        <path d="M1219 547V378H1391V547" fill="#16443c" />
        <path d="M1227 546V384H1383V546" fill="#327866" />
        <path d="M1305 389V548M1235 404H1374M1235 493H1374" stroke="#194e45" strokeWidth="6" />
        <path d="M1192 342H1411L1430 385H1173Z" fill="#c16a48" />
        <path d="M1192 342H1411L1430 385H1173Z" fill="url(#stripes)" />
        <path d="M1190 551H1412" stroke="#efe3c6" strokeWidth="16" />
        <path d="M1142 559Q1090 363 1148 210" stroke="#335e48" strokeWidth="13" />
        <use href="#tree-crown" x="1148" y="213" />
        <use href="#tree-crown" transform="translate(1443 120) scale(1.42)" />
        <path d="M1411 546Q1321 451 1403 498Q1371 404 1412 450Q1448 359 1460 475V546Z" fill="#12534c" />
      </g>
      <rect width="1040" height="550" fill="url(#haze)" />
      <path d="M0 543H1440V700H0Z" fill="#a3bcaa" />
      <path d="M0 566H1440" stroke="#ecddbd" strokeWidth="18" />
      <path d="M0 610H1440" stroke="#7a9f91" strokeWidth="69" />
      <path d="M0 651H1440" stroke="#e2e3c6" strokeDasharray="106 65" strokeWidth="6" />
      <path className="route-flow" d="M0 641H1440" stroke="#fae3b1" strokeWidth="3" pathLength="1" strokeDasharray="1" />
      <Van />
      <g className="verge">
        <path d="M0 567Q92 529 167 605Q254 550 381 655Q475 602 576 700H0ZM1440 567Q1352 541 1325 627Q1250 581 1154 700H1440Z" fill="#347464" />
        <path d="M0 512Q138 568 134 689Q159 536 211 679Q250 571 341 686Q412 631 522 700H0ZM1440 616Q1390 551 1360 684Q1240 598 1194 700H1440Z" fill="#155248" />
        <path d="M0 641Q65 613 109 697Q183 630 264 700H0ZM1440 530Q1387 588 1390 681Q1322 600 1267 700H1440Z" fill="#133934" />
      </g>
    </svg>
  );
}
