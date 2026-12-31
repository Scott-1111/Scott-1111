import os
import base64

LOGO_DIR = "./assets/tech-stack"
OUTPUT_SVG = "./assets/tech-carousel.svg"

# Carousel styling
LOGO_SIZE = 44        # width & height of each logo in px
GAP = 36              # space between logos
VIEW_WIDTH = 900      # visible width of the carousel
VIEW_HEIGHT = 76      # total height
SPEED_SECONDS = 32    # lower = faster scroll

# Collect all SVG files
files = sorted([
    f for f in os.listdir(LOGO_DIR)
    if f.lower().endswith(".svg")
])

if not files:
    raise FileNotFoundError(f"No .svg files found in {LOGO_DIR}")

# Encode each SVG as base64
items = []
for f in files:
    path = os.path.join(LOGO_DIR, f)
    with open(path, "rb") as img:
        b64 = base64.b64encode(img.read()).decode("utf-8")
        items.append((os.path.splitext(f)[0], f"data:image/svg+xml;base64,{b64}"))

step = LOGO_SIZE + GAP
track_width = len(items) * step
y_pos = (VIEW_HEIGHT - LOGO_SIZE) // 2

# Build two identical strips for a seamless infinite loop
def render_strip(offset_x):
    lines = []
    for i, (name, data_uri) in enumerate(items):
        x = offset_x + i * step
        lines.append(
            f'    <image href="{data_uri}" x="{x}" y="{y_pos}" '
            f'width="{LOGO_SIZE}" height="{LOGO_SIZE}" preserveAspectRatio="xMidYMid meet">'
            f'<title>{name}</title></image>'
        )
    return "\n".join(lines)

strip_1 = render_strip(0)
strip_2 = render_strip(track_width)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW_WIDTH} {VIEW_HEIGHT}" width="100%">
  <defs>
    <!-- Soft fade-out edges on pure black background -->
    <linearGradient id="fade-left" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="1"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fade-right" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="1"/>
    </linearGradient>
    <clipPath id="clip">
      <rect x="0" y="0" width="{VIEW_WIDTH}" height="{VIEW_HEIGHT}" rx="0"/>
    </clipPath>
  </defs>

  <style>
    .track {{
      animation: scroll {SPEED_SECONDS}s linear infinite;
    }}
    @keyframes scroll {{
      from {{ transform: translateX(0px); }}
      to   {{ transform: translateX(-{track_width}px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .track {{ animation: none !important; }}
    }}
  </style>

  <!-- Pure black background (remove this line if you want it transparent) -->
  <rect width="{VIEW_WIDTH}" height="{VIEW_HEIGHT}" fill="#000000"/>

  <!-- Scrolling logo strip -->
  <g clip-path="url(#clip)">
    <g class="track">
{strip_1}
{strip_2}
    </g>
  </g>

  <!-- Edge fade masks -->
  <rect x="0" y="0" width="70" height="{VIEW_HEIGHT}" fill="url(#fade-left)"/>
  <rect x="{VIEW_WIDTH - 70}" y="0" width="70" height="{VIEW_HEIGHT}" fill="url(#fade-right)"/>
</svg>
'''

with open(OUTPUT_SVG, "w", encoding="utf-8") as out:
    out.write(svg)

print(f"Generated {OUTPUT_SVG} with {len(items)} logos!")
