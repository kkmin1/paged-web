from __future__ import annotations

import argparse
import re
from pathlib import Path


PAGINATION_STYLE = r"""
<style id="codex-pagination-style">
:root {
  --page-width: 210mm;
  --page-height: 297mm;
  --page-margin-top: __TOP_MM__mm;
  --page-margin-right: __SIDE_MM__mm;
  --page-margin-bottom: __BOTTOM_MM__mm;
  --page-margin-left: __SIDE_MM__mm;
  --page-content-height: calc(var(--page-height) - var(--page-margin-top) - var(--page-margin-bottom));
}

body.codex-pagination-enabled {
  background: #f0f2f5;
  padding: 30px 16px;
}

#codex-pagination-source {
  display: none;
}

#codex-pagination-container {
  width: min(var(--page-width), 100%);
  max-width: none;
  margin: 0 auto;
}

.codex-page {
  box-sizing: border-box;
  width: var(--page-width);
  height: var(--page-height);
  margin: 0 auto 22px;
  padding: var(--page-margin-top) var(--page-margin-right) var(--page-margin-bottom) var(--page-margin-left);
  background: #fff;
  border: 1px solid #dbe3ef;
  border-radius: 14px;
  box-shadow: 0 10px 32px rgba(15, 23, 42, 0.14);
  position: relative;
  overflow: hidden;
}

.codex-page-inner {
  height: var(--page-content-height);
  overflow: hidden;
}

.codex-page-number {
  position: absolute;
  left: 50%;
  bottom: calc(var(--page-margin-bottom) / 2 - 2mm);
  transform: translateX(-50%);
  font-size: 12px;
  color: #64748b;
}

.codex-flow-block {
  margin: 0 0 12px;
}

.codex-flow-block.codex-flow-start {
  margin-top: 20px;
  padding-top: 14px;
  border-top: 1px solid #e5e7eb;
}

.codex-flow-block.codex-flow-start:first-child {
  margin-top: 0;
  padding-top: 0;
  border-top: none;
}

.codex-speaker-tag {
  display: inline-block;
  margin: 0 0 8px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  line-height: 1.2;
}

.codex-speaker-tag.question {
  background: #dbeafe;
  color: #1d4ed8;
}

.codex-speaker-tag.answer {
  background: #111827;
  color: #fff;
}

.codex-flow-block > :last-child {
  margin-bottom: 0;
}

@page {
  size: A4;
  margin: 0;
}

@media print {
  body.codex-pagination-enabled {
    background: #fff;
    padding: 0;
  }

  #codex-pagination-container {
    width: var(--page-width);
    margin: 0;
  }

  .codex-page {
    box-sizing: border-box;
    width: var(--page-width);
    height: var(--page-height);
    margin: 0;
    padding: var(--page-margin-top) var(--page-margin-right) var(--page-margin-bottom) var(--page-margin-left);
    border: none;
    border-radius: 0;
    box-shadow: none;
    page-break-after: always;
    break-after: page;
    overflow: hidden;
  }

  .codex-page:last-child {
    page-break-after: auto;
    break-after: auto;
  }

  .codex-page-inner {
    height: var(--page-content-height);
    overflow: hidden;
  }
}

@media screen and (max-width: 900px) {
  body.codex-pagination-enabled {
    padding: 12px;
  }

  #codex-pagination-container {
    width: 100%;
  }

  .codex-page {
    width: 100%;
    height: auto;
    min-height: auto;
    padding: 20px 16px 40px;
    margin-bottom: 16px;
    overflow: visible;
  }

  .codex-page-inner {
    height: auto;
    overflow: visible;
  }
}
</style>
"""


PAGINATION_SCRIPT = r"""
<script id="codex-pagination-script">
(() => {
  const source = document.getElementById('codex-pagination-source');
  const container = document.getElementById('codex-pagination-container');
  if (!source || !container) return;

  document.body.classList.add('codex-pagination-enabled');

  const blockTags = new Set([
    'ADDRESS', 'ARTICLE', 'ASIDE', 'BLOCKQUOTE', 'DETAILS', 'DIV', 'DL', 'FIELDSET',
    'FIGURE', 'FOOTER', 'FORM', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'HEADER', 'HR',
    'MAIN', 'NAV', 'OL', 'P', 'PRE', 'SECTION', 'TABLE', 'UL'
  ]);

  function createPage(pageNumber) {
    const page = document.createElement('section');
    page.className = 'codex-page';

    const inner = document.createElement('div');
    inner.className = 'codex-page-inner';

    const number = document.createElement('div');
    number.className = 'codex-page-number';
    number.textContent = `-${pageNumber}-`;

    page.appendChild(inner);
    page.appendChild(number);
    container.appendChild(page);
    return inner;
  }

  function extractBlocks() {
    const blocks = [];

    function appendBlock(node, className = '') {
      const wrapper = document.createElement('div');
      wrapper.className = `codex-flow-block ${className}`.trim();
      wrapper.appendChild(node);
      blocks.push(wrapper);
    }

    function cloneTextAsParagraph(node) {
      const text = node.textContent.replace(/\s+/g, ' ').trim();
      if (!text) return null;
      const paragraph = document.createElement('p');
      paragraph.textContent = text;
      return paragraph;
    }

    function appendTurnBlocks(turn) {
      const bubble = turn.querySelector(':scope > .bubble');
      if (!bubble) {
        appendBlock(turn.cloneNode(true));
        return;
      }

      let isFirst = true;
      const kind = turn.classList.contains('user') ? 'question' : 'answer';

      Array.from(bubble.childNodes).forEach((child) => {
        const content = child.nodeType === Node.TEXT_NODE ? cloneTextAsParagraph(child) : child.cloneNode(true);
        if (!content || (content.nodeType === Node.ELEMENT_NODE && !content.textContent.trim() && !content.children.length)) {
          return;
        }

        const block = document.createElement('div');
        block.className = `codex-flow-block ${kind}${isFirst ? ' codex-flow-start' : ''}`;

        if (isFirst) {
          const tag = document.createElement('div');
          tag.className = `codex-speaker-tag ${kind}`;
          tag.textContent = kind === 'question' ? '질문' : '답변';
          block.appendChild(tag);
        }

        block.appendChild(content);
        blocks.push(block);
        isFirst = false;
      });
    }

    Array.from(source.childNodes).forEach((node) => {
      if (node.nodeType === Node.TEXT_NODE) {
        const paragraph = cloneTextAsParagraph(node);
        if (paragraph) appendBlock(paragraph);
        return;
      }

      if (node.nodeType !== Node.ELEMENT_NODE) return;

      if (node.id === 'codex-pagination-container' || node.id === 'codex-pagination-source') {
        return;
      }

      if (node.classList.contains('container') && node.querySelector(':scope > .turn')) {
        Array.from(node.children).forEach((child) => {
          if (child.classList.contains('turn')) appendTurnBlocks(child);
          else appendBlock(child.cloneNode(true));
        });
        return;
      }

      if (node.classList.contains('turn')) {
        appendTurnBlocks(node);
        return;
      }

      appendBlock(node.cloneNode(true));
    });

    return blocks;
  }

  function splitParagraphBlock(template, currentInner, maxHeight) {
    const paragraphs = Array.from(template.children).filter((node) => node.tagName === 'P');
    if (paragraphs.length !== 1) return null;

    const paragraph = paragraphs[0];
    const text = paragraph.textContent.replace(/\s+/g, ' ').trim();
    if (text.length < 40) return null;

    const words = text.split(' ').filter(Boolean);
    const useWordUnits = words.length >= 8;
    const units = useWordUnits ? words : Array.from(text);
    if (units.length < 2) return null;

    const joinUnits = (items) => useWordUnits ? items.join(' ') : items.join('');

    let low = 1;
    let high = units.length - 1;
    let best = 0;

    while (low <= high) {
      const mid = Math.floor((low + high) / 2);
      const testBlock = template.cloneNode(true);
      testBlock.querySelector('p').textContent = joinUnits(units.slice(0, mid));
      currentInner.appendChild(testBlock);
      const fits = currentInner.scrollHeight <= maxHeight;
      currentInner.removeChild(testBlock);

      if (fits) {
        best = mid;
        low = mid + 1;
      } else {
        high = mid - 1;
      }
    }

    if (!best || best >= units.length) return null;

    const first = template.cloneNode(true);
    first.querySelector('p').textContent = joinUnits(units.slice(0, best));

    const rest = template.cloneNode(true);
    const tag = rest.querySelector('.codex-speaker-tag');
    if (tag) tag.remove();
    rest.classList.remove('codex-flow-start');
    rest.querySelector('p').textContent = joinUnits(units.slice(best));

    return { first, rest };
  }

  function splitListBlock(template, currentInner, maxHeight) {
    const list = Array.from(template.children).find((node) => node.tagName === 'UL' || node.tagName === 'OL');
    if (!list || (list.tagName !== 'UL' && list.tagName !== 'OL')) return null;

    const items = Array.from(list.children).filter((node) => node.tagName === 'LI');
    if (items.length < 2) return null;

    let low = 1;
    let high = items.length - 1;
    let best = 0;

    while (low <= high) {
      const mid = Math.floor((low + high) / 2);
      const testBlock = template.cloneNode(true);
      const testList = Array.from(testBlock.children).find((node) => node.tagName === 'UL' || node.tagName === 'OL');
      Array.from(testList.children).slice(mid).forEach((node) => node.remove());
      currentInner.appendChild(testBlock);
      const fits = currentInner.scrollHeight <= maxHeight;
      currentInner.removeChild(testBlock);

      if (fits) {
        best = mid;
        low = mid + 1;
      } else {
        high = mid - 1;
      }
    }

    if (!best || best >= items.length) return null;

    const first = template.cloneNode(true);
    const firstList = Array.from(first.children).find((node) => node.tagName === 'UL' || node.tagName === 'OL');
    Array.from(firstList.children).slice(best).forEach((node) => node.remove());

    const rest = template.cloneNode(true);
    const tag = rest.querySelector('.codex-speaker-tag');
    if (tag) tag.remove();
    rest.classList.remove('codex-flow-start');
    const restList = Array.from(rest.children).find((node) => node.tagName === 'UL' || node.tagName === 'OL');
    Array.from(restList.children).slice(0, best).forEach((node) => node.remove());

    return { first, rest };
  }

  const sourceBlocks = extractBlocks();
  if (!sourceBlocks.length) return;

  function paginate() {
    const queue = sourceBlocks.map((block) => block.cloneNode(true));
    container.innerHTML = '';

    let pageNumber = 1;
    let currentInner = createPage(pageNumber);
    let maxHeight = window.innerWidth <= 900 ? Number.POSITIVE_INFINITY : currentInner.clientHeight;

    while (queue.length) {
      const template = queue.shift();
      const block = template.cloneNode(true);
      currentInner.appendChild(block);

      if (currentInner.scrollHeight <= maxHeight) continue;

      currentInner.removeChild(block);

      const split = splitParagraphBlock(template, currentInner, maxHeight) || splitListBlock(template, currentInner, maxHeight);
      if (split) {
        currentInner.appendChild(split.first);
        pageNumber += 1;
        currentInner = createPage(pageNumber);
        maxHeight = window.innerWidth <= 900 ? Number.POSITIVE_INFINITY : currentInner.clientHeight;
        queue.unshift(split.rest);
        continue;
      }

      if (currentInner.childElementCount === 0) {
        currentInner.appendChild(block);
        pageNumber += 1;
        currentInner = createPage(pageNumber);
        maxHeight = window.innerWidth <= 900 ? Number.POSITIVE_INFINITY : currentInner.clientHeight;
      } else {
        pageNumber += 1;
        currentInner = createPage(pageNumber);
        maxHeight = window.innerWidth <= 900 ? Number.POSITIVE_INFINITY : currentInner.clientHeight;
        queue.unshift(template);
      }
    }
  }

  function schedulePaginate() {
    window.requestAnimationFrame(() => window.requestAnimationFrame(paginate));
  }

  window.addEventListener('load', schedulePaginate);
  window.addEventListener('resize', schedulePaginate);
  schedulePaginate();
})();
</script>
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inject A4 pagination into an HTML file and write a paginated HTML copy."
    )
    parser.add_argument("input_html", help="Path to the source HTML file.")
    parser.add_argument(
        "-o",
        "--output",
        help="Path to the output HTML file. Defaults to <input>-paged.html.",
    )
    parser.add_argument("--top-mm", type=float, default=25.0, help="Top margin in mm.")
    parser.add_argument("--bottom-mm", type=float, default=25.0, help="Bottom margin in mm.")
    parser.add_argument("--side-mm", type=float, default=12.0, help="Left/right margin in mm.")
    return parser.parse_args()


def build_style(top_mm: float, bottom_mm: float, side_mm: float) -> str:
    return (
        PAGINATION_STYLE
        .replace("__TOP_MM__", f"{top_mm:g}")
        .replace("__BOTTOM_MM__", f"{bottom_mm:g}")
        .replace("__SIDE_MM__", f"{side_mm:g}")
    )


def inject_markup(html: str, style: str, script: str) -> str:
    body_match = re.search(r"<body\b([^>]*)>(?P<content>.*)</body>", html, flags=re.IGNORECASE | re.DOTALL)
    if not body_match:
        raise ValueError("The input file must contain a <body>...</body> section.")

    body_attrs = body_match.group(1)
    body_content = body_match.group("content")
    body_content = re.sub(
        r"<script\b[^>]*>.*?(?:createPage|paginate|buildFlowBlocks|extractBlocks).*?</script>",
        "",
        body_content,
        flags=re.IGNORECASE | re.DOTALL,
    )
    wrapped_body = (
        f"<body{body_attrs}>"
        f'<div id="codex-pagination-source">{body_content}</div>'
        f'<div id="codex-pagination-container"></div>'
        f"{script}</body>"
    )
    html = html[: body_match.start()] + wrapped_body + html[body_match.end() :]

    if re.search(r"</head>", html, flags=re.IGNORECASE):
        html = re.sub(r"</head>", style + "\n</head>", html, count=1, flags=re.IGNORECASE)
    else:
        html = style + "\n" + html

    return html


def main() -> None:
    args = parse_args()
    input_path = Path(args.input_html).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    output_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else input_path.with_name(f"{input_path.stem}-paged{input_path.suffix}")
    )

    html = input_path.read_text(encoding="utf-8")
    style = build_style(args.top_mm, args.bottom_mm, args.side_mm)
    output_html = inject_markup(html, style, PAGINATION_SCRIPT)
    output_path.write_text(output_html, encoding="utf-8")

    print(f"Created paginated HTML: {output_path}")


if __name__ == "__main__":
    main()
