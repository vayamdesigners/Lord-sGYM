"""Builds css/cursors.css: one gym/health icon per section, idle (ivory or ink) and hover (cyan)."""
from urllib.parse import quote

IVORY, INK, CYAN, BLACK, MAGENTA, GOLD = '#f6efe1', '#0b1233', '#12d0f2', '#0a0a0c', '#c2007a', '#d8b67a'

def dumbbell(F, S, rot=-35):
    return (f"<g transform='rotate({rot} 20 20)' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'>"
            "<rect x='11' y='18' width='18' height='4' rx='1.2'/><rect x='6.5' y='11' width='5' height='18' rx='1.8'/>"
            "<rect x='3' y='14' width='4' height='12' rx='1.5'/><rect x='28.5' y='11' width='5' height='18' rx='1.8'/>"
            "<rect x='33' y='14' width='4' height='12' rx='1.5'/></g>")

def kettlebell(F, S):
    return (f"<path d='M13.5 18V12.5a6.5 6.5 0 0 1 13 0V18' fill='none' stroke='{S}' stroke-width='6' stroke-linecap='round'/>"
            f"<path d='M13.5 18V12.5a6.5 6.5 0 0 1 13 0V18' fill='none' stroke='{F}' stroke-width='2.6' stroke-linecap='round'/>"
            f"<path d='M20 14.5c6.4 0 11.5 5.1 11.5 11.3 0 3.6-1.6 6.7-4.2 8.8a2 2 0 0 1-1.3.4H14a2 2 0 0 1-1.3-.4 11.3 11.3 0 0 1-4.2-8.8c0-6.2 5.1-11.3 11.5-11.3z' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'/>"
            f"<path d='M15.5 24.5a5 5 0 0 1 4.5-3' fill='none' stroke='{S}' stroke-width='1.6' stroke-linecap='round'/>")

def plate(F, S):
    return (f"<circle cx='20' cy='20' r='16.5' fill='{F}' stroke='{S}' stroke-width='1.8'/>"
            f"<circle cx='20' cy='20' r='10.5' fill='none' stroke='{S}' stroke-width='1.6'/>"
            f"<circle cx='20' cy='20' r='3.6' fill='{S}'/>"
            f"<path d='M20 5.5v3M20 31.5v3M5.5 20h3M31.5 20h3' stroke='{S}' stroke-width='1.6' stroke-linecap='round'/>")

def stopwatch(F, S):
    return (f"<g fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'>"
            "<rect x='16' y='2.5' width='8' height='4.5' rx='1.4'/><rect x='18.3' y='6.5' width='3.4' height='4'/>"
            "<rect x='29.2' y='7.6' width='4.2' height='5.4' rx='1.2' transform='rotate(42 31.3 10.3)'/>"
            "<circle cx='20' cy='23.5' r='13.2'/></g>"
            f"<path d='M20 23.5V15.2' stroke='{S}' stroke-width='2.4' stroke-linecap='round'/>"
            f"<path d='M20 23.5l5 3' stroke='{S}' stroke-width='1.8' stroke-linecap='round'/>"
            f"<circle cx='20' cy='23.5' r='1.9' fill='{S}'/>")

def heart(F, S):
    return (f"<path d='M20 34.5C8.5 27 3.5 20.4 5.7 13.4 7.7 7 15.6 5.8 20 11.6 24.4 5.8 32.3 7 34.3 13.4c2.2 7-2.8 13.6-14.3 21.1z' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'/>"
            f"<path d='M7.5 20.5h6.5l2.4-4.8 3.6 9.6 2.9-6.6 1.9 1.8h7.6' fill='none' stroke='{S}' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/>")

def apple(F, S):
    return (f"<path d='M20 13.2c-4.6-3.6-12.6-1.8-12.6 7.2 0 7.6 4.8 14.6 8.6 14.6 1.8 0 2.6-.9 4-.9s2.2.9 4 .9c3.8 0 8.6-7 8.6-14.6 0-9-8-10.8-12.6-7.2z' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'/>"
            f"<path d='M20 13c-.2-3.6.8-6.4 3.2-8.6' fill='none' stroke='{S}' stroke-width='2' stroke-linecap='round'/>"
            f"<path d='M21.2 9.2c1.6-4.2 6.6-4.8 8.8-3.4-1.4 3.4-5.4 4.6-8.8 3.4z' fill='{F}' stroke='{S}' stroke-width='1.6' stroke-linejoin='round'/>"
            f"<path d='M12.2 19.5c.4-2.4 1.8-3.8 3.6-4.2' fill='none' stroke='{S}' stroke-width='1.6' stroke-linecap='round'/>")

def shaker(F, S):
    return (f"<g fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'>"
            "<rect x='17.6' y='1.4' width='4.8' height='3.6' rx='1'/><rect x='12.4' y='4.6' width='15.2' height='6' rx='1.6'/>"
            "<path d='M11.8 10.6h16.4l-2.1 24.6a2.2 2.2 0 0 1-2.2 2h-7.8a2.2 2.2 0 0 1-2.2-2z'/></g>"
            f"<path d='M13.4 18.5h13.2M14 25h12' stroke='{S}' stroke-width='1.6' stroke-linecap='round'/>")

def spoon(F, S):
    return (f"<g transform='rotate(38 20 20)'><path d='M18.4 19.5h3.2l1 16.2a2.6 2.6 0 0 1-5.2 0z' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'/>"
            f"<ellipse cx='20' cy='11.4' rx='6.6' ry='9' fill='{F}' stroke='{S}' stroke-width='1.8'/>"
            f"<path d='M16.8 9.2c.4-2 1.4-3.2 2.8-3.8' fill='none' stroke='{S}' stroke-width='1.6' stroke-linecap='round'/></g>")

def pin(F, S):
    return (f"<path d='M20 37C12 27.6 7.6 21.4 7.6 15.2a12.4 12.4 0 0 1 24.8 0C32.4 21.4 28 27.6 20 37z' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'/>"
            f"<path d='M14.4 15.2h11.2' stroke='{S}' stroke-width='2.4' stroke-linecap='round'/><path d='M14.6 11v8.4M25.4 11v8.4' stroke='{S}' stroke-width='3' stroke-linecap='round'/>")

def arm(F, S):
    return (f"<path d='M8.6 6.2c3-1.6 6.4-1.4 7.6.6 1 1.8.2 3.6-1.6 4.6l-1.8.8c.2 3.4.6 6.4 1.4 8.8 2.2-3.2 6-5 10-4.6 6.4.6 11 5.6 11 11.6 0 4.2-2.6 6.4-7.4 7-6.4.8-13.6.2-18.6-1.8-1.8-.8-2.8-2-3-4C5.4 22 5 15.400 5.600 10.400c.2-1.900 1.300-3.300 3-4.200z' fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'/>"
            f"<path d='M14.2 21c.8 2.200 2.200 3.800 4.400 4.800M26.500 21.500c2 .6 3.500 1.900 4.300 3.700' fill='none' stroke='{S}' stroke-width='1.600' stroke-linecap='round'/>")

def slide(F, S):
    return (f"<g fill='{F}' stroke='{S}' stroke-width='1.8' stroke-linejoin='round'><rect x='10' y='18' width='20' height='4' rx='1'/><path d='M11 11v18l-9-9z'/><path d='M29 11v18l9-9z'/></g>")

ICONS = dict(dumbbell=dumbbell, kettlebell=kettlebell, plate=plate, stopwatch=stopwatch, heart=heart, apple=apple, shaker=shaker, spoon=spoon, pin=pin, arm=arm, slide=slide)

def uri(body, size=32):
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}' viewBox='0 0 40 40'>{body}</svg>"
    return 'url("data:image/svg+xml,' + quote(svg, safe="=:/ '") .replace(' ', '%20') + '")'

out = ["/* Generated by tools/cursors.py: gym and health cursors, drawn as tiny SVGs so the browser moves them natively (no JS, no lag).",
       "   Each section picks one icon with data-cursor; it lights up over anything clickable: cyan on dark chapters, magenta on light ones. */",
       ":root {"]
for name, fn in ICONS.items():
    out.append(f"  --c-{name}: {uri(fn(IVORY, BLACK))} 16 16;")
    out.append(f"  --c-{name}-hot: {uri(fn(CYAN, BLACK))} 16 16;")
    out.append(f"  --c-{name}-ink: {uri(fn(INK, IVORY))} 16 16;")
    out.append(f"  --c-{name}-pink: {uri(fn(MAGENTA, IVORY))} 16 16;")
out.append(f"  --c-grab: {uri(dumbbell(CYAN, BLACK, 0))} 16 16;")
out.append(f"  --c-lift: {uri(dumbbell(MAGENTA, BLACK, -14))} 16 16;")
out.append("}")
open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'site', 'css', 'cursors.css'), 'w').write('\n'.join(out) + '\n')
