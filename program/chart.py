"""One chart, drawn as plain SVG, so that it needs no package and looks the same everywhere."""
from count import wilson

INK, SOFT, GRID, GRAY, BLUE = "#191919", "#666666", "#e7e7e7", "#8a8a8a", "#257de0"


def dots(title, lines, n, mark, mark_text, note):
    """lines: (name, visits right, True for a model, True if it is no estimate). A dot with its 95 percent range, a dashed line at what silence gets."""
    from IPython.display import SVG
    left, right, top, step = 270, 640, 74, 34
    base = top + step * len(lines)
    high = base + 52 + 18 * len(note)
    x = lambda share: left + share * (right - left)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {high}" width="760" role="img" aria-label="{title}" font-family="system-ui, sans-serif" font-size="13">',
           f'<rect width="760" height="{high}" fill="#ffffff"/><text x="16" y="26" font-size="16" font-weight="600" fill="{INK}">{title}</text>']
    for k in range(0, 101, 25):
        out.append(f'<line x1="{x(k / 100):.1f}" x2="{x(k / 100):.1f}" y1="{top - 8}" y2="{base}" stroke="{GRID}"/><text x="{x(k / 100):.1f}" y="{base + 18}" text-anchor="middle" fill="{SOFT}">{k}%</text>')
    out.append(f'<line x1="{x(mark / n):.1f}" x2="{x(mark / n):.1f}" y1="{top - 8}" y2="{base}" stroke="{SOFT}" stroke-dasharray="4 3"/><text x="{x(mark / n):.1f}" y="{top - 16}" text-anchor="middle" fill="{SOFT}">{mark_text}</text>')
    for k, (name, got, model, exact) in enumerate(lines):
        y, (lo, hi), color = top + step * k + step / 2, wilson(got, n), BLUE if model else GRAY
        span = "" if exact else f'<line x1="{x(lo):.1f}" x2="{x(hi):.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="2"/>'
        out.append(f'<g><title>{name}: {got} of {n}, range {100 * lo:.0f} to {100 * hi:.0f}</title><text x="{left - 14}" y="{y + 4.5:.1f}" text-anchor="end" fill="{INK}">{name}</text>{span}'
                   f'<circle cx="{x(got / n):.1f}" cy="{y:.1f}" r="5" fill="{color}" stroke="#ffffff" stroke-width="2"/><text x="{right + 16}" y="{y + 4.5:.1f}" fill="{INK}">{got}</text></g>')
    out += [f'<text x="16" y="{base + 44 + 18 * k}" fill="{SOFT}">{line}</text>' for k, line in enumerate(note)] + ["</svg>"]
    return SVG("".join(out))
