#!/bin/bash
# Build, validate and render the .pptx to a contact sheet for visual QA. Run from ENERGY025/.
set -e
P=/root/.claude/skills/synced/e7059c23-f8ad-489a-b3ab-c79dceb3772e_c3a7e28c-66ca-4476-bc67-a64a4b84c8f5/pptx
node 08_presentation/make_pptx.js > /dev/null
python3 "$P/scripts/office/validate.py" 08_presentation/ENERGY025_Presentation.pptx | tail -1
OUT=/tmp/pp_render_$$
mkdir -p "$OUT"
python3 "$P/scripts/office/soffice.py" --headless --convert-to pdf --outdir "$OUT" 08_presentation/ENERGY025_Presentation.pptx > /dev/null 2>&1
pdftoppm -jpeg -r 60 "$OUT/ENERGY025_Presentation.pdf" "$OUT/s"
python3 - "$OUT" <<'E'
import sys, glob
from PIL import Image
d = sys.argv[1]; fs = sorted(glob.glob(d + '/s-*.jpg')); ims = [Image.open(f) for f in fs]; w, h = ims[0].size
c = Image.new('RGB', (w * 3, h * 4), 'white')
for k, im in enumerate(ims): c.paste(im, ((k % 3) * w, (k // 3) * h))
c.save('/tmp/pp_sheet.jpg'); print('pages', len(fs), 'render dir', d)
E
