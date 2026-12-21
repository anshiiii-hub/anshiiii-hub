"""Render an annual contribution garden from GitHub's public calendar. Python 3.10+."""
import calendar
import math
import random
from datetime import date, timedelta, timezone, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
USER = "anshiiii-hub"
COLORS = ['#80dbfa','#ff9cbb','#a6e4af','#d3a9ff','#ffc879','#ff9c8d',
          '#abafff','#76e5c8','#fac475','#f986ba','#acafff','#96efd8']


class Calendar(HTMLParser):
    """Use the same unauthenticated calendar a profile visitor can see."""
    def __init__(self):
        super().__init__()
        self.days, self.counts, self.target = {}, {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and a.get('data-date') and a.get('id'):
            self.days[a['id']] = date.fromisoformat(a['data-date'])
        elif tag == 'tool-tip':
            self.target = a.get('for')

    def handle_data(self, text):
        if self.target and text.strip() and 'contribution' in text.lower():
            value = text.strip().split()[0].replace(',', '')
            if value.isdigit() or value == 'No':
                self.counts[self.target] = 0 if value == 'No' else int(value)

    def handle_endtag(self, tag):
        if tag == 'tool-tip':
            self.target = None

    def result(self, today):
        data = {d: self.counts[key] for key, d in self.days.items() if key in self.counts}
        first = min(date(today.year, 1, 1), today - timedelta(days=6))
        if any(first + timedelta(days=i) not in data for i in range((today-first).days+1)):
            raise ValueError('Incomplete public calendar. Keeping the previous garden.')
        return data


def fetch(today):
    request = Request(f'https://github.com/users/{USER}/contributions',
                      headers={'Accept-Language': 'en-US', 'User-Agent': 'GlitchGarden/1.0'})
    parser = Calendar()
    with urlopen(request, timeout=30) as response:
        parser.feed(response.read().decode())
    return parser.result(today)


def label(x, y, text, size=22, color='#ecdfce', font='monospace', anchor='middle'):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{text}</text>'


def plant(index, total, days):
    x = 72 + 96*index
    c = COLORS[index]
    if not total:
        return f'<ellipse cx="{x}" cy="510" rx="10" ry="5" fill="#8a7c9f"/>'
    height = round(42 + 270*total/(total+85))
    lean = (-1)**index * (7+index%4)
    petals = min(10, 3+days//4)
    radius = min(40, 14+days)
    parts = [f'<g transform="translate({x} 505)"><title>{calendar.month_name[index+1]} · {total} contributions · {days} active days</title>',
             f'<g><animateTransform attributeName="transform" type="rotate" values="-1.3;1.3;-1.3" dur="{4+index%4}s" begin="-{index%5}s" repeatCount="indefinite"/>',
             f'<path d="M0 0Q{-lean} {-height//2} {lean} {-height}" fill="none" stroke="#62bc9e" stroke-width="5"/>']
    for j in range(min(6,1+days//5)):
        t = .12 + .112*j
        off = round(lean*(3*t*t-2*t))
        side = (-1)**(index+j)
        parts.append(f'<g transform="translate({off} {-round(height*t)}) scale({side} 1)"><path d="M0 0Q1 -29 37 -31Q33 -4 0 0" fill="{["#3f9e94","#71d2a5"][j%2]}"/><path d="M0 0L27 -23Q20 -3 0 0" fill="#257278"/></g>')
    parts.append(f'<g transform="translate({lean} {-height})"><circle r="{radius*1.65}" fill="url(#halo)" opacity=".32"/>')
    if days < 3:
        parts.append(f'<path d="M0 6Q-24 -7 0 -33Q24 -7 0 6" fill="{c}"/><path d="M0 8Q-14 3 -16 -14L0 -2L16 -14Q14 3 0 8" fill="#75cf96"/>')
    else:
        for j in range(petals):
            parts.append(f'<ellipse cy="{-radius*.5}" rx="{round(radius*.32)}" ry="{radius*.54}" transform="rotate({360*j/petals:.1f})" fill="{c}" opacity="{.84 if j%2 else 1}"/>')
        parts.append(f'<circle r="{radius*.4}" fill="#753f63"/><circle r="{radius*.29}" fill="#ffe393"/><circle cx="-3" cy="-3" r="3" fill="#fff7ce"/>')
    return ''.join(parts)+'</g></g></g>'


def render(data, today):
    months = [[v for d,v in data.items() if d.year==today.year and d.month==m and d<=today] for m in range(1,13)]
    total = sum(map(sum, months))
    active = sum(v>0 for values in months for v in values)
    flies = sum(data[today-timedelta(days=i)]>0 for i in range(7))
    rng = random.Random(45)
    nova = (ROOT/'scripts/nova.svg').read_text()
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="640" viewBox="0 0 1200 640">
<title>Anshita Dawar · {today.isoformat()} · {total} contributions · {active} active days · {flies} {'firefly' if flies == 1 else 'fireflies'}</title>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#10122c"/><stop offset=".55" stop-color="#362955"/><stop offset=".8" stop-color="#775078"/><stop offset="1" stop-color="#11142d"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#fff9a4"/><stop offset="1" stop-color="#ffd576" stop-opacity="0"/></radialGradient>
</defs>
<rect width="1200" height="640" rx="25" fill="url(#sky)"/>''']
    for _ in range(132):
        x,y = rng.randrange(24,1175),rng.randrange(22,453)
        if x<795 and y<216: continue
        out.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([1,1.4,2])}" fill="#f5ddff" opacity=".55"/>')
    for x,y in [(760,93),(859,162),(1123,69),(669,215),(323,249),(131,217),(1105,259)]:
        out.append(f'<path transform="translate({x} {y})" d="M0 -10Q2 0 9 0Q1 1 0 10Q-1 1 -9 0Q-2 -1 0 -10" fill="#ffe8af"><animate attributeName="opacity" values=".25;1;.25" dur="{3+x%4}s" repeatCount="indefinite"/></path>')
    out += [label(53,56,'T H E   G L I T C H   G A R D E N',22,'#b0f3cf',anchor='start'),
            label(48,150,'Anshita Dawar',94,'#fff0cb','Georgia,serif','start'),
            label(54,199,'AI &amp; machine learning   /   Python   /   Data',28,'#e2cdf6','Arial','start'),
            f'<circle cx="1030" cy="136" r="154" fill="url(#halo)" opacity=".3"/><g transform="translate(1030 141) scale(.81)">{nova}</g>']
    for i in range(3):
        out.append(f'<path fill="{["#413864","#2a3057","#1a2645"][i]}" d="M0 515V{419+i*28}')
        for x in range(0,1200,120):
            out.append(f'Q{x+60} {rng.randint(325,417)+i*29} {x+120} {rng.randint(392,451)+i*22}')
        out.append('V526H0Z"/>')
    for i,values in enumerate(months):
        out.append(plant(i,sum(values),sum(v>0 for v in values)))
    for i in range(100):
        x=rng.randrange(15,1186)
        out.append(f'<path d="M{x} 523q-16 -12 -13 -{rng.randrange(16,51)}q17 10 13 42" fill="{rng.choice(["#224657","#29646a","#325573"])}"/>')
    out.append('<path fill="#12172f" d="M0 514H1200V615Q1200 640 1175 640H25Q0 640 0 615Z"/>')
    for i,values in enumerate(months):
        out.append(label(72+i*96,550,calendar.month_abbr[i+1],23,'#fef1db' if values else '#9b95ac'))
    for i,(x,y) in enumerate([(1002,256),(400,297),(156,310),(708,300),(1095,380),(520,344),(862,344)][:flies]):
        out.append(f'<g transform="translate({x} {y})"><g><animateMotion path="M0 0q58 -42 26 -66t-26 66" dur="{4+i*.5}s" repeatCount="indefinite"/><circle r="34" fill="url(#halo)"/><circle r="6" fill="#ffffbb"><animate attributeName="opacity" values=".4;1;.4" dur="2s" repeatCount="indefinite"/></circle></g></g>')
    out += [label(47,606,f'{today:%d %b %Y}',24,'#cbb7ff',anchor='start'),
            label(444,606,f'{total:,} contributions',25,'#9bf2cc'),
            label(783,606,f'{active} active days',25,'#ffc18a'),
            label(1152,606,'Moonlight' if not flies else '1 firefly' if flies==1 else f'{flies} fireflies',24,'#f8dca4',anchor='end'),'</svg>']
    svg=''.join(out)
    ElementTree.fromstring(svg)
    return svg


if __name__ == '__main__':
    now = datetime.now(timezone.utc).date()
    svg = render(fetch(now), now)
    (ROOT/'assets/living-garden.svg').write_text(svg)
