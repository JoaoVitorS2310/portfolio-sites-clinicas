"""Gera os assets vetoriais originais do template (camadas do hero, retratos,
objetos de tratamento e mapa). Rode com: python tools/generate_assets.py

Os SVGs são o "master". O script opsional de rasterização (tools/rasterize.mjs)
produz WebP com srcset a partir deles.
"""
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1] / "public" / "images"
BLUE = "#6BA3DC"
DEEP = "#2F6DB8"
NUM = "#2F7FD1"
LIME = "#E6F55A"
INK = "#14201F"
CREAM = "#F7F4EF"
SAND = "#EDE7DD"
WHITE = "#FFFFFF"
SKIN = "#E8B792"
SKIN_DARK = "#C98F6B"
TEAL = "#0E3B3A"


def save(path: str, body: str, w: int = 700, h: int = 700):
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    svg = dedent(body).strip()
    if "<svg" in svg and "viewBox=" not in svg:
        svg = svg.replace("<svg ", f'<svg viewBox="0 0 {w} {h}" ', 1)
    dest.write_text(svg + "\n", encoding="utf-8")


def defs_gradients(extra: str = "") -> str:
    return f"""<defs>
      <linearGradient id="enamel" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#FFFFFF"/>
        <stop offset="0.45" stop-color="#F4FAFD"/>
        <stop offset="1" stop-color="#C9DEEC"/>
      </linearGradient>
      <linearGradient id="enamelSide" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#DCEBF6"/>
        <stop offset="1" stop-color="#AFCBDC"/>
      </linearGradient>
      <linearGradient id="limeGrad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#F4FF9B"/>
        <stop offset="1" stop-color="#C9DB42"/>
      </linearGradient>
      <linearGradient id="blueGrad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#8FBBE7"/>
        <stop offset="1" stop-color="#2F6DB8"/>
      </linearGradient>
      <radialGradient id="floorShadow">
        <stop offset="0" stop-color="#14201F" stop-opacity="0.28"/>
        <stop offset="1" stop-color="#14201F" stop-opacity="0"/>
      </radialGradient>
      {extra}
    </defs>"""


# ---------------------------------------------------------------------
# Hero layers — mesmo viewBox para empilhamento perfeito
# ---------------------------------------------------------------------
TOOTH_PATH = "M350 150 C300 130 250 150 235 195 C222 235 245 270 258 300 C272 335 276 380 285 425 C292 460 312 485 326 478 C340 472 344 440 350 410 C356 440 360 472 374 478 C388 485 408 460 415 425 C424 380 428 335 442 300 C455 270 478 235 465 195 C450 150 400 130 350 150 Z"

save(
    "hero/shadow.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700">
    {defs_gradients()}
    <ellipse cx="352" cy="548" rx="230" ry="42" fill="url(#floorShadow)"/>
    </svg>""",
)

scaffold_parts = [
    # posts
    '<path d="M140 176V556 M560 176V556" stroke="#2F6DB8" stroke-width="5" stroke-linecap="round" opacity=".55"/>',
    # platforms
    '<path d="M112 246H188 M512 246H588 M112 372H188 M512 372H588 M112 494H188 M512 494H588" stroke="#2F6DB8" stroke-width="7" stroke-linecap="round" opacity=".6"/>',
    '<rect x="126" y="236" width="76" height="12" rx="4" fill="#DCEBFA" stroke="#2F6DB8" stroke-width="2"/>',
    '<rect x="498" y="236" width="76" height="12" rx="4" fill="#DCEBFA" stroke="#2F6DB8" stroke-width="2"/>',
    '<rect x="126" y="362" width="76" height="12" rx="4" fill="#DCEBFA" stroke="#2F6DB8" stroke-width="2"/>',
    '<rect x="498" y="362" width="76" height="12" rx="4" fill="#DCEBFA" stroke="#2F6DB8" stroke-width="2"/>',
    # braces
    '<path d="M140 262L164 362 M560 262L536 362 M140 384L164 494 M560 384L536 494 M164 362L140 372 M536 362L560 372" stroke="#2F6DB8" stroke-width="3" opacity=".45"/>',
    # ladder
    '<path d="M586 250V494 M612 250V494" stroke="#2F6DB8" stroke-width="3" opacity=".5"/>',
    '<path d="M586 280h26 M586 310h26 M586 340h26 M586 370h26 M586 400h26 M586 430h26 M586 460h26" stroke="#2F6DB8" stroke-width="2.5" opacity=".5"/>',
    # crane arm + hook
    '<path d="M560 176H470 V132" stroke="#2F6DB8" stroke-width="5" fill="none" opacity=".55" stroke-linecap="round"/>',
    '<path d="M470 132v40" stroke="#2F6DB8" stroke-width="2" opacity=".5"/>',
    '<path d="M470 172c0 12 14 12 14 0" stroke="#2F6DB8" stroke-width="2.5" fill="none" opacity=".6"/>',
    # little flag
    '<path d="M140 176v-40" stroke="#2F6DB8" stroke-width="3" opacity=".6"/>',
    f'<path d="M140 136l34 9-34 9z" fill="{LIME}"/>',
]
save(
    "hero/scaffold.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700">
    <g>{''.join(scaffold_parts)}</g>
    </svg>""",
)

save(
    "hero/tooth.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700">
    {defs_gradients(f'<clipPath id="toothClip"><path d="{TOOTH_PATH}"/></clipPath>')}
    <g clip-path="url(#toothClip)">
      <path d="{TOOTH_PATH}" fill="url(#enamel)"/>
      <path d="M350 150 C400 130 450 150 465 195 C478 235 455 270 442 300 C428 335 424 380 415 425 C408 460 388 485 374 478 C360 472 356 440 350 410 Z" fill="url(#enamelSide)" opacity=".62"/>
      <path d="M235 195 C250 150 300 130 350 150 C320 165 290 180 268 220 C252 248 252 282 262 318 C240 280 222 230 235 195 Z" fill="#FFFFFF" opacity=".72"/>
      <path d="M350 150 C330 180 330 220 342 252" stroke="#B7D2E4" stroke-width="3" fill="none" opacity=".55"/>
      <path d="M258 300 C285 316 310 316 330 300 M370 300 C390 316 415 316 442 300" stroke="#B7D2E4" stroke-width="3" fill="none" opacity=".5"/>
      <path d="M292 420 C300 440 310 458 322 466 M408 420 C400 440 390 458 378 466" stroke="#9FBFD4" stroke-width="2" fill="none" opacity=".5"/>
      <path d="M390 172 C418 164 446 178 454 204 C460 226 448 246 430 250 C408 254 392 238 388 218 Z" fill="url(#limeGrad)"/>
      <path d="M398 182 C416 176 436 186 442 202" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" fill="none" opacity=".85"/>
      <path d="M428 226l8-12 M438 216l6-8" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity=".7"/>
      <ellipse cx="300" cy="218" rx="18" ry="9" transform="rotate(-24 300 218)" fill="#FFFFFF" opacity=".7"/>
    </g>
    <path d="{TOOTH_PATH}" fill="none" stroke="#9BBCD2" stroke-width="2" opacity=".55"/>
    <path d="M300 168 C280 178 264 194 258 214" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" fill="none" opacity=".8"/>
    </svg>""",
)


def worker(x: int, y: int, s: float, helmet: str, shirt: str, tool: str) -> str:
    tool_shape = {
        "drill": f'<g transform="translate(56 58) rotate(-28)"><rect x="0" y="0" width="30" height="12" rx="5" fill="{DEEP}"/><rect x="28" y="3" width="14" height="6" rx="2" fill="#90A6B8"/><path d="M42 3l10 3-10 3z" fill="{LIME}"/><rect x="8" y="-8" width="10" height="8" rx="2" fill="{INK}"/></g>',
        "mirror": f'<g transform="translate(56 62) rotate(18)"><rect x="0" y="0" width="34" height="4" rx="2" fill="#90A6B8"/><circle cx="40" cy="2" r="11" fill="#DCEBFA" stroke="{DEEP}" stroke-width="2"/><circle cx="40" cy="2" r="6" fill="#FFFFFF" opacity=".7"/></g>',
        "brush": f'<g transform="translate(54 60) rotate(-16)"><rect x="0" y="0" width="34" height="7" rx="3.5" fill="{LIME}"/><path d="M32 0h10v7H32z" fill="{DEEP}"/><path d="M34-4v4 M39-4v4 M44-4v4" stroke="#90A6B8" stroke-width="2"/></g>',
    }[tool]
    return f"""<g transform="translate({x} {y}) scale({s})">
      <ellipse cx="40" cy="112" rx="28" ry="6" fill="{INK}" opacity=".14"/>
      <path d="M24 78h12v32H24z M44 78h12v32H44z" fill="#2C3E4C"/>
      <path d="M20 46 Q40 36 60 46 L58 84 Q40 90 22 84 Z" fill="{shirt}"/>
      <path d="M22 50L10 68 M58 50L70 66" stroke="{SKIN}" stroke-width="9" stroke-linecap="round" fill="none"/>
      <circle cx="40" cy="26" r="14" fill="{SKIN}"/>
      <path d="M24 24 A16 16 0 0 1 56 24 L60 31 L20 31 Z" fill="{helmet}"/>
      <rect x="18" y="29" width="44" height="6" rx="3" fill="{helmet}"/>
      <circle cx="35" cy="27" r="1.7" fill="{INK}"/><circle cx="46" cy="27" r="1.7" fill="{INK}"/>
      <path d="M36 34q4 4 8 0" stroke="{SKIN_DARK}" stroke-width="1.6" fill="none" stroke-linecap="round"/>
      {tool_shape}
    </g>"""


save(
    "hero/worker-1.svg",
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700"><g>{worker(112, 208, 1.15, LIME, "#F4F7FA", "drill")}</g></svg>',
)
save(
    "hero/worker-2.svg",
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700"><g>{worker(512, 244, 1.02, WHITE, BLUE, "mirror")}</g></svg>',
)
save(
    "hero/worker-3.svg",
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700"><g>{worker(268, 476, 0.95, LIME, "#F4F7FA", "brush")}</g></svg>',
)

save(
    "hero/tools.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700">
    <g transform="translate(474 196) rotate(24)">
      <rect x="0" y="0" width="44" height="15" rx="6" fill="{DEEP}"/>
      <rect x="42" y="4" width="18" height="7" rx="3" fill="#90A6B8"/>
      <path d="M60 4l12 3.5L60 11z" fill="{LIME}"/>
      <rect x="10" y="-10" width="12" height="10" rx="2" fill="{INK}"/>
    </g>
    <g transform="translate(196 428)">
      <rect x="0" y="0" width="40" height="5" rx="2" fill="#90A6B8" transform="rotate(24)"/>
      <circle cx="10" cy="38" r="13" fill="#DCEBFA" stroke="{DEEP}" stroke-width="2.5"/>
      <circle cx="10" cy="38" r="7" fill="#FFFFFF" opacity=".75"/>
    </g>
    <g transform="translate(536 466)">
      <path d="M0 0h44l-6 40H6z" fill="{BLUE}" opacity=".85"/>
      <path d="M2 8h40" stroke="{LIME}" stroke-width="5"/>
      <ellipse cx="22" cy="0" rx="22" ry="6" fill="#DCEBFA"/>
    </g>
    </svg>""",
)

sparkles = []
for i, (x, y, r) in enumerate(
    [(292, 150, 6), (430, 168, 4), (510, 300, 5), (250, 350, 4), (470, 420, 6), (330, 470, 5), (180, 320, 3), (560, 380, 4), (390, 120, 3), (220, 490, 5)]
):
    sparkles.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{LIME if i % 2 else BLUE}" opacity=".85"/>')
    sparkles.append(f'<path d="M{x} {y-r-8}v6 M{x} {y+r+2}v6" stroke="{DEEP}" stroke-width="2" stroke-linecap="round" opacity=".5"/>')
save(
    "hero/particles.svg",
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700"><g>{"".join(sparkles)}</g></svg>',
)

# Pessoa sorrindo — vetor editorial, fundo transparente ----------------
save(
    "hero/happy-person.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 360">
    {defs_gradients()}
    <ellipse cx="150" cy="346" rx="118" ry="12" fill="{INK}" opacity=".12"/>
    <path d="M46 360 C48 286 82 250 150 250 C218 250 252 286 254 360 Z" fill="{CREAM}"/>
    <path d="M118 250h64v34c0 20-64 20-64 0z" fill="{SKIN}"/>
    <path d="M150 252c-34 0-58-26-58-64V148h116v40c0 38-24 64-58 64z" fill="{SKIN}"/>
    <path d="M92 174 C78 120 104 74 150 74 C196 74 222 120 208 174 C202 148 186 136 150 136 C114 136 98 148 92 174 Z" fill="#2C3E4C"/>
    <path d="M92 130 C86 84 118 58 152 58 C188 58 216 86 210 132 C200 104 180 92 150 92 C120 92 102 104 92 130 Z" fill="#354A5A"/>
    <ellipse cx="126" cy="172" rx="4" ry="5" fill="{INK}"/>
    <ellipse cx="174" cy="172" rx="4" ry="5" fill="{INK}"/>
    <path d="M120 164q6-4 12 0 M168 164q6-4 12 0" stroke="#354A5A" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <path d="M128 196 Q150 220 172 196 Q170 224 150 226 Q130 224 128 196 Z" fill="#8E3B45"/>
    <path d="M134 199 Q150 210 166 199 L164 208 Q150 216 136 208 Z" fill="{WHITE}"/>
    <path d="M102 186q-8 6-4 16 M198 186q8 6 4 16" stroke="{SKIN_DARK}" stroke-width="3" fill="none" stroke-linecap="round"/>
    <g transform="translate(228 206) rotate(-18)">
      <rect x="0" y="0" width="26" height="58" rx="12" fill="{SKIN}"/>
      <path d="M2 4c14-10 24-4 24 4l-8 10-8-6z" fill="{SKIN}"/>
    </g>
    <path d="M56 300 Q44 250 70 226" stroke="{CREAM}" stroke-width="18" fill="none" stroke-linecap="round"/>
    </svg>""",
)

# Retratos -------------------------------------------------------------
def avatar(index: int, bg: str, hair: str, skin: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
    <circle cx="50" cy="50" r="50" fill="{bg}"/>
    <path d="M14 100c2-24 16-34 36-34s34 10 36 34z" fill="{CREAM}"/>
    <path d="M36 66h28v14c0 10-28 10-28 0z" fill="{skin}"/>
    <circle cx="50" cy="46" r="20" fill="{skin}"/>
    <path d="M29 44C27 24 37 16 50 16s23 8 21 28c-6-12-14-16-21-16s-15 4-21 16z" fill="{hair}"/>
    <circle cx="43" cy="47" r="1.8" fill="{INK}"/><circle cx="57" cy="47" r="1.8" fill="{INK}"/>
    <path d="M44 55q6 6 12 0" stroke="#8E3B45" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    </svg>"""


for i, (bg, hair, skin) in enumerate(
    [(BLUE, "#354A5A", SKIN), ("#D8C8EA", "#2C3E4C", SKIN_DARK), ("#D7EFE6", "#6B4B3E", SKIN)], 1
):
    save(f"avatars/avatar-{i}.svg", avatar(i, bg, hair, skin), 100, 100)


def team(index: int, hair: str, coat: str, bg: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500">
    <rect width="400" height="500" fill="{bg}"/>
    <circle cx="316" cy="92" r="120" fill="{WHITE}" opacity=".35"/>
    <path d="M42 500c6-120 66-176 158-176s152 56 158 176z" fill="{coat}"/>
    <path d="M168 316h64v50c0 26-64 26-64 0z" fill="{SKIN}"/>
    <path d="M200 322c-52 0-86-40-86-98V142h172v82c0 58-34 98-86 98z" fill="{SKIN}"/>
    <path d="M114 168C100 92 142 48 200 48s100 44 86 120c-16-46-48-70-86-70s-70 24-86 70z" fill="{hair}"/>
    <ellipse cx="172" cy="228" rx="6" ry="7" fill="{INK}"/>
    <ellipse cx="228" cy="228" rx="6" ry="7" fill="{INK}"/>
    <path d="M166 214q6-5 12 0 M222 214q6-5 12 0" stroke="{hair}" stroke-width="3" fill="none" stroke-linecap="round"/>
    <path d="M182 266q18 16 36 0" stroke="#8E3B45" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    <path d="M200 352l-24 34 24 40 24-40z" fill="{CREAM}"/>
    <path d="M108 388l32-30 M292 388l-32-30" stroke="{CREAM}" stroke-width="6" opacity=".7"/>
    </svg>"""


for i, (hair, coat, bg) in enumerate(
    [("#354A5A", WHITE, "#E6F0F8"), ("#2C3E4C", WHITE, "#EDE7DD"), ("#6B4B3E", WHITE, "#DCEFE9")], 1
):
    save(f"team/team-{i}.svg", team(i, hair, coat, bg), 400, 500)

# Consultório (tema A) -------------------------------------------------
save(
    "hero/clinic-interior.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800">
    {defs_gradients()}
    <rect width="1200" height="800" fill="{CREAM}"/>
    <rect y="600" width="1200" height="200" fill="#E6DED2"/>
    <path d="M120 600V230a160 160 0 0 1 320 0v370z" fill="#D7E9F4"/>
    <path d="M140 600V240a140 140 0 0 1 280 0v360z" fill="#EAF5FC"/>
    <path d="M280 100v500 M140 320h280" stroke="{WHITE}" stroke-width="8" opacity=".8"/>
    <circle cx="340" cy="210" r="54" fill="{WHITE}" opacity=".55"/>
    <rect x="560" y="130" width="560" height="470" rx="24" fill="{SAND}"/>
    <rect x="600" y="170" width="480" height="390" rx="16" fill="{CREAM}"/>
    <path d="M630 520q90-180 200-180t180 180z" fill="{TEAL}" opacity=".12"/>
    <g transform="translate(690 340)">
      <rect x="0" y="80" width="220" height="60" rx="24" fill="{TEAL}"/>
      <rect x="20" y="20" width="180" height="80" rx="28" fill="#1C5C58"/>
      <rect x="180" y="-30" width="20" height="120" rx="10" fill="#9FBFD4"/>
      <circle cx="190" cy="-40" r="34" fill="#DCEBFA"/>
      <rect x="30" y="140" width="16" height="70" rx="8" fill="#9FBFD4"/>
      <rect x="170" y="140" width="16" height="70" rx="8" fill="#9FBFD4"/>
    </g>
    <g transform="translate(1080 500)">
      <path d="M0 100V20 M0 60c-40-10-50-50-40-70 34 0 50 30 40 70 M0 70c40-16 48-54 36-74-32 2-48 34-36 74" stroke="{TEAL}" stroke-width="6" fill="#8FB9A6"/>
      <path d="M-40 100H40L24 160H-24z" fill="{BLUE}" opacity=".6"/>
    </g>
    <ellipse cx="560" cy="640" rx="300" ry="26" fill="{INK}" opacity=".07"/>
    </svg>""",
    1200,
    800,
)

# Antes / depois -------------------------------------------------------
def smile(bright: bool) -> str:
    teeth = "#FFFFFF" if bright else "#EADFC0"
    shade = "#D8E8F2" if bright else "#C9BFA4"
    gum = "#D98B8B" if bright else "#C88C82"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675">
    {defs_gradients()}
    <rect width="1200" height="675" fill="{SAND if not bright else '#E9F3FA'}"/>
    <ellipse cx="600" cy="360" rx="470" ry="250" fill="{SKIN if not bright else '#F0C8AC'}"/>
    <path d="M250 340 Q600 200 950 340 Q900 540 600 556 Q300 540 250 340 Z" fill="{gum}"/>
    <path d="M282 336 Q600 226 918 336 Q870 500 600 514 Q330 500 282 336 Z" fill="{teeth}"/>
    <path d="M420 250v264 M520 224v290 M620 222v292 M720 228v284 M820 252v258" stroke="{shade}" stroke-width="4" opacity=".8"/>
    <path d="M282 336 Q600 258 918 336" stroke="{WHITE}" stroke-width="10" fill="none" opacity=".55"/>
    <path d="M250 340 Q600 200 950 340" stroke="#8E3B45" stroke-width="18" fill="none" stroke-linecap="round"/>
    <path d="M282 336 Q600 226 918 336" stroke="#B96A70" stroke-width="8" fill="none" opacity=".6"/>
    {'<g><circle cx="960" cy="170" r="18" fill="#FFFFFF" opacity=".85"/><path d="M960 134v-24 M960 230v-24 M924 170h-24 M1020 170h-24" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity=".8"/></g>' if bright else ''}
    </svg>"""


save("before-after/before.svg", smile(False), 1200, 675)
save("before-after/after.svg", smile(True), 1200, 675)

# Objetos de tratamento ------------------------------------------------
def wrap(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300">{defs_gradients()}{body}</svg>'


save(
    "treatments/implante.svg",
    wrap(f"""
    <ellipse cx="150" cy="266" rx="74" ry="12" fill="{INK}" opacity=".1"/>
    <path d="M116 168h68l-8 72c-2 18-52 18-54 0z" fill="url(#blueGrad)"/>
    <path d="M118 190h64 M120 212h60 M124 232h52" stroke="{WHITE}" stroke-width="3" opacity=".55"/>
    <rect x="132" y="140" width="36" height="30" rx="8" fill="#DCEBFA" stroke="{DEEP}" stroke-width="3"/>
    <path d="M104 72c0-16 20-28 46-28s46 12 46 28v56c0 18-20 30-46 30s-46-12-46-30z" fill="url(#enamel)"/>
    <path d="M104 100c14 8 26 10 46 10s32-2 46-10" stroke="#B7D2E4" stroke-width="3" fill="none"/>
    <circle cx="218" cy="74" r="9" fill="{LIME}"/>
    """),
    300, 300,
)
save(
    "treatments/lentes.svg",
    wrap(f"""
    <ellipse cx="150" cy="266" rx="86" ry="12" fill="{INK}" opacity=".1"/>
    <g transform="translate(66 74) rotate(-14)">
      <path d="M0 20c0-18 16-30 38-30s38 12 38 30l-8 84c-2 18-14 28-30 28s-28-10-30-28z" fill="url(#enamel)" stroke="#B7D2E4" stroke-width="2"/>
      <path d="M8 26c8 8 18 10 30 10s22-2 30-10" stroke="{WHITE}" stroke-width="5" fill="none" opacity=".9"/>
    </g>
    <g transform="translate(150 82) rotate(12)">
      <path d="M0 20c0-18 16-30 38-30s38 12 38 30l-8 84c-2 18-14 28-30 28s-28-10-30-28z" fill="url(#enamel)" stroke="#B7D2E4" stroke-width="2"/>
      <path d="M8 26c8 8 18 10 30 10s22-2 30-10" stroke="{WHITE}" stroke-width="5" fill="none" opacity=".9"/>
    </g>
    <circle cx="234" cy="72" r="10" fill="{LIME}"/>
    """),
    300, 300,
)
save(
    "treatments/clareamento.svg",
    wrap(f"""
    <ellipse cx="150" cy="262" rx="70" ry="12" fill="{INK}" opacity=".1"/>
    <path d="M92 96c0-30 24-48 58-48s58 18 58 48l-10 96c-4 26-20 40-48 40s-44-14-48-40z" fill="url(#enamel)"/>
    <path d="M104 106c12 10 28 14 46 14s34-4 46-14" stroke="#B7D2E4" stroke-width="4" fill="none"/>
    <path d="M150 20v-16 M84 46l-14-10 M216 46l14-10" stroke="{LIME}" stroke-width="7" stroke-linecap="round"/>
    <circle cx="228" cy="132" r="8" fill="{LIME}"/><circle cx="76" cy="118" r="6" fill="{BLUE}"/>
    """),
    300, 300,
)
brackets = "".join(
    f'<rect x="{x}" y="{y}" width="18" height="12" rx="3" fill="{DEEP}" transform="rotate({rot} {x+9} {y+6})"/>'
    for x, y, rot in [(84, 100, -18), (110, 84, -12), (140, 76, -4), (170, 82, 6), (198, 104, 14), (216, 134, 22)]
)
save(
    "treatments/ortodontia.svg",
    wrap(f"""
    <ellipse cx="150" cy="252" rx="92" ry="12" fill="{INK}" opacity=".1"/>
    <path d="M78 112 C96 196 204 196 222 112" stroke="#B7D2E4" stroke-width="34" fill="none" stroke-linecap="round"/>
    <path d="M78 112 C96 196 204 196 222 112" stroke="{WHITE}" stroke-width="22" fill="none" stroke-linecap="round"/>
    <path d="M66 104 C92 218 208 218 234 104" stroke="#90A6B8" stroke-width="4" fill="none"/>
    {brackets}
    <circle cx="150" cy="196" r="10" fill="{LIME}"/>
    """),
    300, 300,
)
save(
    "treatments/limpeza.svg",
    wrap(f"""
    <ellipse cx="150" cy="262" rx="80" ry="12" fill="{INK}" opacity=".1"/>
    <g transform="rotate(-28 150 150)">
      <rect x="92" y="128" width="116" height="22" rx="11" fill="{LIME}"/>
      <rect x="196" y="124" width="58" height="30" rx="14" fill="{DEEP}"/>
      <path d="M204 124v-12 M216 124v-12 M228 124v-12 M240 124v-12" stroke="#90A6B8" stroke-width="5" stroke-linecap="round"/>
    </g>
    <circle cx="212" cy="84" r="9" fill="{BLUE}" opacity=".8"/>
    <circle cx="236" cy="104" r="6" fill="{BLUE}" opacity=".7"/>
    <circle cx="196" cy="60" r="5" fill="{LIME}"/>
    """),
    300, 300,
)
save(
    "treatments/urgencia.svg",
    wrap(f"""
    <ellipse cx="150" cy="262" rx="72" ry="12" fill="{INK}" opacity=".1"/>
    <path d="M98 92c0-28 22-44 52-44s52 16 52 44l-10 92c-4 24-18 36-42 36s-38-12-42-36z" fill="url(#enamel)"/>
    <path d="M110 104c12 8 26 12 40 12s28-4 40-12" stroke="#B7D2E4" stroke-width="4" fill="none"/>
    <path d="M118 132l30 26 24-34" stroke="{DEEP}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="228" cy="80" r="30" fill="{LIME}"/>
    <path d="M228 64v32 M212 80h32" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
    """),
    300, 300,
)

# OG -------------------------------------------------------------------
save(
    "hero/og.svg",
    f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630">
    <defs><linearGradient id="og" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BFE9DF"/><stop offset="1" stop-color="#D8CAF2"/></linearGradient></defs>
    <rect width="1200" height="630" fill="url(#og)"/>
    <rect x="34" y="34" width="1132" height="562" rx="48" fill="{WHITE}"/>
    <text x="96" y="250" font-family="Inter, sans-serif" font-size="104" font-weight="300" letter-spacing="-6" fill="{INK}">Clínica Aurora</text>
    <text x="96" y="330" font-family="Inter, sans-serif" font-size="38" fill="{DEEP}">Odontologia em Goiânia · agende pelo WhatsApp</text>
    <circle cx="1040" cy="470" r="78" fill="{LIME}"/>
    </svg>""",
    1200, 630,
)

print("Assets gerados em", ROOT)
