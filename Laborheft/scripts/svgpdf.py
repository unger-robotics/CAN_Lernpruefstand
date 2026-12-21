#!/usr/bin/env python3
"""SVG-Vektorexport. Bevorzugt rsvg-convert, alternativ librsvg mit Cairo."""
import ctypes as c
from ctypes.util import find_library
from pathlib import Path
import sys, os, shutil, subprocess
from xml.etree import ElementTree as ET

def export(svg, pdf):
    os.environ['FONTCONFIG_FILE'] = str(Path('latex/fonts.conf').resolve())
    os.environ['PANGOCAIRO_BACKEND'] = 'fc'
    if shutil.which('rsvg-convert'):
        subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(pdf), str(svg)],check=True)
        return
    if not (find_library('rsvg-2') and find_library('cairo')):
        raise SystemExit('Bitte rsvg-convert installieren (librsvg).')
    lib=c.CDLL(find_library('rsvg-2'))
    ca=c.CDLL(find_library('cairo'))
    p,d,i,b=c.c_void_p,c.c_double,c.c_int,c.c_char_p
    def fn(l,n,ret,*args):
        f=getattr(l,n)
        f.restype=ret
        f.argtypes=args
        return f
    _,_,w,h=map(float, ET.parse(svg).getroot().get('viewBox').split())
    view=(d*4)(0,0,w*0.75,h*0.75)
    handle=fn(lib,'rsvg_handle_new_from_file',p,b,p)(os.fsencode(svg),None)
    if not handle:
        raise ValueError(f'Nicht lesbar: {svg}')
    surface=fn(ca,'cairo_pdf_surface_create',p,b,d,d)(os.fsencode(pdf),view[2],view[3])
    ctx=fn(ca,'cairo_create',p,p)(surface)
    ok=fn(lib,'rsvg_handle_render_document',i,p,p,p,p)(handle,ctx,c.byref(view),None)
    fn(ca,'cairo_destroy',None,p)(ctx)
    fn(ca,'cairo_surface_finish',None,p)(surface)
    err=fn(ca,'cairo_surface_status',i,p)(surface)
    fn(ca,'cairo_surface_destroy',None,p)(surface)
    if not ok or err:
        raise RuntimeError(f'PDF-Export fehlgeschlagen: {svg}')

if __name__ == '__main__':
    export(Path(sys.argv[1]),Path(sys.argv[2]))

