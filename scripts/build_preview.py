"""Build Substack-style HTML reader previews for articles/*.md into out/.

Zero third-party dependencies. Never touches data/.
Usage:
    python scripts/build_preview.py                 # builds all articles/*.md
    python scripts/build_preview.py articles/01_onchain_mev_liquidations.md
"""
from __future__ import annotations

import html
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARTICLES_DIR = ROOT / "articles"
OUT_DIR = ROOT / "out"


def format_inline(text: str) -> str:
    """Convert inline markdown (code, links, bold, italic) to safe HTML."""
    # Protect inline code spans first
    code_tokens: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _stash_code, text)
    s = html.escape(s, quote=False)

    # Markdown links [label](url)
    s = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        s,
    )
    # Bold + italic ***...***
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold **...**
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # Italic *...* (avoid matching inside words or math)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)

    # Restore code spans
    for idx, tok in enumerate(code_tokens):
        s = s.replace(f"\x00CODE{idx}\x00", tok)
    return s


def parse_table(lines: list[str], start: int) -> tuple[str, int]:
    """Parse a GFM pipe table starting at `start`."""
    header_cells = [c.strip() for c in lines[start].strip().strip("|").split("|")]
    align_cells = [c.strip() for c in lines[start + 1].strip().strip("|").split("|")]
    aligns: list[str] = []
    for a in align_cells:
        if a.startswith(":") and a.endswith(":"):
            aligns.append("center")
        elif a.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")

    rows: list[list[str]] = []
    i = start + 2
    while i < len(lines) and lines[i].strip().startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        rows.append(cells)
        i += 1

    parts = ['<div class="table-wrap"><table><thead><tr>']
    for idx, cell in enumerate(header_cells):
        al = aligns[idx] if idx < len(aligns) else "left"
        parts.append(f'<th style="text-align:{al}">{format_inline(cell)}</th>')
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for idx, cell in enumerate(row):
            al = aligns[idx] if idx < len(aligns) else "left"
            parts.append(f'<td style="text-align:{al}">{format_inline(cell)}</td>')
        parts.append("</tr>")
    parts.append("</tbody></table></div>")
    return "".join(parts), i


def markdown_to_html(md_text: str) -> tuple[str, str, str]:
    """Convert article markdown into (title, subtitle, body_html)."""
    # Strip HTML comments <!-- ... -->
    cleaned = re.sub(r"<!--.*?-->", "", md_text, flags=re.DOTALL).strip()
    lines = cleaned.splitlines()

    title = "Untitled Article"
    subtitle = ""
    out: list[str] = []
    i = 0
    saw_h1 = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^[-*_]{3,}$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            level = len(m_h.group(1))
            text = m_h.group(2).strip()
            if level == 1 and not saw_h1:
                saw_h1 = True
                title = text
                # Check if next non-empty line is a standalone italic subtitle
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and re.match(r"^\*(?!\*).*(?<!\*)\*$", lines[j].strip()):
                    subtitle = lines[j].strip()[1:-1].strip()
                    i = j + 1
                    continue
                i += 1
                continue
            slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
            out.append(f'<h{level} id="{slug}">{format_inline(text)}</h{level}>')
            i += 1
            continue

        # Standalone figure image ![alt](src)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            alt = m_img.group(1).strip()
            src = m_img.group(2).strip()
            out.append(
                f'<figure class="article-figure">'
                f'<img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" loading="lazy" onclick="openLightbox(this.src, this.alt)">'
                f'<figcaption>{html.escape(alt)} <span class="zoom-hint">(click to zoom)</span></figcaption>'
                f"</figure>"
            )
            i += 1
            continue

        # Blockquote (can contain nested bullets)
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            _, _, inner_html = markdown_to_html("\n".join(bq_lines))
            out.append(f'<blockquote class="callout">{inner_html}</blockquote>')
            continue

        # GFM Table
        if (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip())
        ):
            tbl_html, i = parse_table(lines, i)
            out.append(tbl_html)
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            cls = f' class="lang-{html.escape(lang)}"' if lang else ""
            out.append(f"<pre><code{cls}>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items: list[str] = []
            while i < len(lines):
                st = lines[i].strip()
                if re.match(r"^[-*+]\s+", st):
                    items.append(re.sub(r"^[-*+]\s+", "", st))
                    i += 1
                elif st == "":
                    break
                else:
                    # Continuation line
                    if items:
                        items[-1] += " " + st
                    i += 1
            li_html = "".join(f"<li>{format_inline(it)}</li>" for it in items)
            out.append(f"<ul>{li_html}</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines):
                st = lines[i].strip()
                if re.match(r"^\d+\.\s+", st):
                    items.append(re.sub(r"^\d+\.\s+", "", st))
                    i += 1
                elif st == "":
                    break
                else:
                    if items:
                        items[-1] += " " + st
                    i += 1
            li_html = "".join(f"<li>{format_inline(it)}</li>" for it in items)
            out.append(f"<ol>{li_html}</ol>")
            continue

        # Paragraph
        para_lines: list[str] = []
        while i < len(lines):
            st = lines[i].strip()
            if (
                not st
                or re.match(r"^(#{1,4})\s+", st)
                or re.match(r"^[-*_]{3,}$", st)
                or st.startswith(">")
                or st.startswith("```")
                or st.startswith("|")
                or re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", st)
                or re.match(r"^[-*+]\s+", st)
                or re.match(r"^\d+\.\s+", st)
            ):
                break
            para_lines.append(st)
            i += 1
        out.append(f"<p>{format_inline(' '.join(para_lines))}</p>")

    if out and out[0] == "<hr>":
        out.pop(0)
    return title, subtitle, "\n".join(out)


def render_page(
    title: str,
    subtitle: str,
    body_html: str,
    word_count: int,
    nav_items: list[tuple[str, str, bool]],
    source_rel: str,
) -> str:
    read_mins = max(1, round(word_count / 230))
    nav_html = "".join(
        f'<a class="nav-link{" active" if is_cur else ""}" href="{href}">{html.escape(label)}</a>'
        for label, href, is_cur in nav_items
    )
    subtitle_html = f'<p class="subtitle">{format_inline(subtitle)}</p>' if subtitle else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — onchain-research</title>
<style>
  :root {{
    --bg: #ffffff;
    --surface: #f8fafc;
    --text: #1a1a1a;
    --muted: #666666;
    --border: #e5e7eb;
    --accent: #ff6719;
    --link: #1b365d;
    --code-bg: #f1f5f9;
    --callout-bg: #fffaf5;
    --callout-border: #ff6719;
    --table-head: #f8fafc;
    --table-stripe: #fcfcfd;
  }}
  [data-theme="dark"] {{
    --bg: #121417;
    --surface: #1a1e24;
    --text: #e6e8eb;
    --muted: #9aa3af;
    --border: #2a303a;
    --accent: #ff7e3e;
    --link: #7db4f0;
    --code-bg: #232830;
    --callout-bg: #1e1915;
    --callout-border: #ff7e3e;
    --table-head: #1c2129;
    --table-stripe: #161a20;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: Georgia, Cambria, "Times New Roman", Times, serif;
    font-size: 19px;
    line-height: 1.72;
    -webkit-font-smoothing: antialiased;
    transition: background 0.15s ease, color 0.15s ease;
  }}
  /* Top Substack-style publication bar */
  .topbar {{
    position: sticky;
    top: 0;
    z-index: 50;
    background: var(--bg);
    border-bottom: 1px solid var(--border);
    padding: 12px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }}
  .brand {{
    font-weight: 800;
    font-size: 15px;
    letter-spacing: -0.02em;
    color: var(--text);
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .brand-dot {{
    width: 10px;
    height: 10px;
    border-radius: 3px;
    background: var(--accent);
    display: inline-block;
  }}
  .nav {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }}
  .nav-link {{
    text-decoration: none;
    color: var(--muted);
    font-size: 13px;
    font-weight: 600;
    padding: 5px 10px;
    border-radius: 6px;
  }}
  .nav-link:hover {{ background: var(--surface); color: var(--text); }}
  .nav-link.active {{ background: var(--surface); color: var(--accent); }}
  .theme-btn {{
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text);
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    padding: 5px 11px;
    border-radius: 999px;
    cursor: pointer;
  }}
  .theme-btn:hover {{ border-color: var(--accent); }}

  /* Article Header & Reading Column */
  .container {{
    max-width: 720px;
    margin: 0 auto;
    padding: 44px 20px 90px;
  }}
  .post-header {{
    margin-bottom: 32px;
    padding-bottom: 24px;
    border-bottom: 1px solid var(--border);
  }}
  h1 {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 36px;
    line-height: 1.18;
    letter-spacing: -0.025em;
    font-weight: 800;
    margin: 0 0 14px;
    color: var(--text);
  }}
  .subtitle {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 18px;
    line-height: 1.5;
    color: var(--muted);
    margin: 0 0 20px;
  }}
  .byline {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 13.5px;
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .badge {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    background: var(--surface);
    border: 1px solid var(--border);
    font-size: 12px;
    font-weight: 600;
  }}

  /* Headings & Prose */
  h2 {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 25px;
    line-height: 1.28;
    letter-spacing: -0.015em;
    font-weight: 750;
    margin: 46px 0 16px;
    color: var(--text);
  }}
  h3 {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 20px;
    line-height: 1.35;
    font-weight: 700;
    margin: 34px 0 12px;
  }}
  p {{ margin: 0 0 20px; }}
  ul, ol {{ margin: 0 0 22px; padding-left: 26px; }}
  li {{ margin-bottom: 10px; }}
  a {{ color: var(--link); text-decoration: underline; text-underline-offset: 2px; }}
  hr {{
    border: 0;
    border-top: 1px solid var(--border);
    margin: 40px auto;
    width: 100%;
  }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.83em;
    background: var(--code-bg);
    padding: 2px 5px;
    border-radius: 4px;
  }}
  pre {{
    background: var(--code-bg);
    padding: 16px;
    border-radius: 8px;
    overflow-x: auto;
    font-size: 14px;
    line-height: 1.5;
  }}
  pre code {{ background: transparent; padding: 0; }}

  /* Substack Callout / TL;DR Blockquote */
  blockquote.callout {{
    margin: 28px 0;
    padding: 20px 24px 10px;
    background: var(--callout-bg);
    border-left: 4px solid var(--callout-border);
    border-radius: 0 8px 8px 0;
    font-size: 17.2px;
    line-height: 1.62;
  }}
  blockquote.callout p:last-child,
  blockquote.callout ul:last-child {{ margin-bottom: 10px; }}

  /* Breakout Figures */
  figure.article-figure {{
    margin: 34px -100px;
    text-align: center;
  }}
  figure.article-figure img {{
    width: 100%;
    height: auto;
    border-radius: 8px;
    border: 1px solid var(--border);
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.06);
    cursor: zoom-in;
    background: #ffffff;
  }}
  figure.article-figure figcaption {{
    margin-top: 10px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 13.5px;
    color: var(--muted);
  }}
  .zoom-hint {{ opacity: 0.7; font-size: 12px; }}

  /* Breakout Tables */
  .table-wrap {{
    margin: 28px -110px;
    overflow-x: auto;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--bg);
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 13.5px;
    line-height: 1.48;
  }}
  th {{
    background: var(--table-head);
    font-weight: 700;
    padding: 11px 12px;
    border-bottom: 2px solid var(--border);
    white-space: nowrap;
  }}
  td {{
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
    vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: var(--table-stripe); }}
  tbody tr:last-child td {{ border-bottom: none; }}

  @media (max-width: 980px) {{
    figure.article-figure, .table-wrap {{ margin-left: 0; margin-right: 0; }}
  }}
  @media (max-width: 600px) {{
    body {{ font-size: 17.5px; }}
    h1 {{ font-size: 28px; }}
    h2 {{ font-size: 22px; }}
  }}

  /* Lightbox */
  .lightbox {{
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(10, 12, 16, 0.88);
    z-index: 200;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    padding: 24px;
    cursor: zoom-out;
  }}
  .lightbox.open {{ display: flex; }}
  .lightbox img {{
    max-width: 96vw;
    max-height: 86vh;
    border-radius: 6px;
    background: #ffffff;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
  }}
  .lightbox-cap {{
    color: #e2e8f0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 14px;
    margin-top: 12px;
    text-align: center;
  }}
</style>
</head>
<body>
  <header class="topbar">
    <div class="brand"><span class="brand-dot"></span> onchain-research · Substack Preview</div>
    <nav class="nav">{nav_html}</nav>
    <button class="theme-btn" id="themeBtn" onclick="toggleTheme()">Dark mode</button>
  </header>

  <main class="container">
    <div class="post-header">
      <h1>{format_inline(title)}</h1>
      {subtitle_html}
      <div class="byline">
        <span><strong>onchain-research</strong></span>
        <span>·</span>
        <span>{read_mins} min read ({word_count:,} words)</span>
        <span>·</span>
        <span class="badge">Source: {html.escape(source_rel)}</span>
      </div>
    </div>

    <article>
      {body_html}
    </article>
  </main>

  <div class="lightbox" id="lightbox" onclick="closeLightbox()">
    <img id="lightboxImg" src="" alt="">
    <div class="lightbox-cap" id="lightboxCap"></div>
  </div>

<script>
  function openLightbox(src, alt) {{
    document.getElementById('lightboxImg').src = src;
    document.getElementById('lightboxCap').textContent = alt || '';
    document.getElementById('lightbox').classList.add('open');
  }}
  function closeLightbox() {{
    document.getElementById('lightbox').classList.remove('open');
  }}
  document.addEventListener('keydown', function(e) {{
    if (e.key === 'Escape') closeLightbox();
  }});
  function toggleTheme() {{
    const cur = document.documentElement.getAttribute('data-theme');
    const next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    document.getElementById('themeBtn').textContent = next === 'dark' ? 'Light mode' : 'Dark mode';
  }}
</script>
</body>
</html>
"""


def main(argv: list[str]) -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_articles = sorted(ARTICLES_DIR.glob("*.md"))
    targets = [pathlib.Path(a) for a in argv[1:]] if len(argv) > 1 else all_articles

    short_labels = {
        "01_onchain_mev_liquidations.md": "Article 1: MEV & Liquidations",
        "02_us_prediction_markets.md": "Article 2: Prediction Markets",
        "03_methodology_forensic_traps.md": "Article 3: Methodology",
    }

    for md_path in targets:
        if not md_path.is_absolute():
            md_path = ROOT / md_path
        text = md_path.read_text(encoding="utf-8")
        title, subtitle, body_html = markdown_to_html(text)
        plain = re.sub(r"<[^>]+>", " ", body_html)
        words = len(re.findall(r"\S+", f"{title} {subtitle} {plain}"))

        nav_items = [
            (
                short_labels.get(p.name, p.stem),
                f"{p.stem}.html",
                p.name == md_path.name,
            )
            for p in all_articles
        ]
        out_path = OUT_DIR / f"{md_path.stem}.html"
        html_doc = render_page(
            title=title,
            subtitle=subtitle,
            body_html=body_html,
            word_count=words,
            nav_items=nav_items,
            source_rel=f"articles/{md_path.name}",
        )
        out_path.write_text(html_doc, encoding="utf-8")
        print(f"Built {out_path.relative_to(ROOT)} ({out_path.stat().st_size:,} bytes, ~{max(1, round(words/230))} min read)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
