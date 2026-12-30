"""The opening on the home page: the gym's own black and white logo, drawn from the pieces in logo.json.
site/js/intro.js moves the pieces; site/css/site.css holds the black screen."""
import json, os
P = json.load(open(os.path.join(os.path.dirname(__file__), 'logo.json')))
# The gym's logo carries the words ANYTIME FITNESS, which is also the registered name of another gym company.
# False leaves those two words out of the opening and the header mark, and changes nothing else.
ANYTIME_FITNESS = True
def g(cls, paths): return f'<g class="{cls}">' + ''.join(f'<path d="{d}"/>' for d in paths) + '</g>'
HTML = ('<div class="intro-screen" aria-hidden="true" translate="no"><i class="intro-bg"></i><div class="intro-logo"><svg viewBox="-430 -410 860 910" fill="currentColor">'
  '<g class="i-out"><circle class="i-disc" r="400" fill="#000" stroke="currentColor" stroke-width="5"/>' + g('i-top', P['top']) + (g('i-bottom', P['bottom']) if ANYTIME_FITNESS else '') + g('i-marks', P['bar'] + P['star']) + '</g>'
  '<g class="i-rib"><path class="i-band" pathLength="1" d="M4 452A452 452 0 0 1-385 237"/><path class="i-band" pathLength="1" d="M-4 452A452 452 0 0 0 385 237"/>'
  '<path id="i-arc" d="M-404 252.500A476.400 476.400 0 0 0 404 252.500" fill="none"/><text class="i-line"><textPath href="#i-arc" startOffset="50%" text-anchor="middle" textLength="800" lengthAdjust="spacing">ONE LIFE. LIVE FIT.</textPath></text></g>'
  '<circle class="i-ring" r="318.200" fill="none" stroke="currentColor" stroke-width="10"/><g class="i-core">' + g('i-lords', P['lords']) + g('i-gym', P['gym']) + f'<path class="i-fist" d="{P["fist"]}"/></g></svg></div></div>').replace('.500', '.5').replace('.400', '.4').replace('.200', '.2')
# Runs before anything is painted, on every page; it only acts on the home page. The build puts its fingerprint into site/_headers.
SCRIPT = ("(function(d){d.classList.add('js');if(d.dataset.name!=='index'||location.hash)return;var l,s,t,p;"
  "try{l=localStorage.getItem('lg-lang');s=sessionStorage.getItem('lg-intro')}catch(e){}"
  "t=((performance.getEntriesByType&&performance.getEntriesByType('navigation')[0])||{}).type;"
  "p=t==='reload'||s==='go'||(s!=='in'&&t!=='back_forward'&&document.referrer.indexOf(location.origin+'/')!==0);"
  "if(/^en/.test(d.lang)&&/^(hi|te|ta|ur|mr|kn)$/.test(l)){try{sessionStorage.setItem('lg-intro',p?'go':'in')}catch(e){}d.classList.add('intro','held');"
  "location.replace(l+'/'+(d.hasAttribute('data-html')||location.protocol==='file:'?'index.html':''));return}"
  "if(p)d.classList.add('intro')})(document.documentElement)")
def badge():   # the mark in the header: the whole logo, with rings and marks heavy enough to hold at 48 pixels
    ring = lambda r: f'<circle r="{r}" fill="none" stroke="#000" stroke-width="12"/>'
    words = P['top'] + (P['bottom'] if ANYTIME_FITNESS else []) + P['bar'] + P['star']
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-412 -412 824 824">' + ring(400) + ring(318.2) + ''.join(f'<path d="{d}"/>' for d in words + P['lords'] + P['gym'] + [P['fist']]) + '</svg>'
