# Merge the per-page PDFs into the two documents, then clear /ColorTransform on JPEGs
# (Chrome writes it; some viewers then show photos with wrong colours).
import pypdf, pymupdf, io, os
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
order = ['board','room3d','plan-final','kitchen','electrical','walls','shopping','bath-board','bath3d','bath-plan','bath-shopping','options']
outs = [('', '../old versions/main-room-renovation-EN.pdf'), ('-bg', '../main-room-renovation.pdf')]
for suf, out in outs:
    w = pypdf.PdfWriter()
    for n in order:
        if n == 'options' and suf == '':   # the options page is in the Bulgarian PDF only
            continue
        r = pypdf.PdfReader(f'pdf/{n}{suf}.pdf'); assert len(r.pages) == 1, (n, suf, 'page overflows'); w.add_page(r.pages[0])
    b = io.BytesIO(); w.write(b)
    d = pymupdf.open(stream=b.getvalue())
    for x in range(1, d.xref_length()):
        try:
            if d.xref_get_key(x, 'Filter')[1] == '/DCTDecode' and d.xref_get_key(x, 'ColorTransform')[0] != 'null':
                d.xref_set_key(x, 'ColorTransform', 'null')
        except Exception: pass
    d.save(out, garbage=3, deflate=True); print(out, len(d), 'pages')
