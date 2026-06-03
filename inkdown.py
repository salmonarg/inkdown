import sys
import re
import os

def parse_markdown(text):
    code_blocks = {}
    inline_codes = {}

    def code_block_repl(match):
        lang = match.group(1).strip()
        code = match.group(2)
        key = f"{{{{CODE-BLOCK-{len(code_blocks)}}}}}"
        if lang:
            code_blocks[key] = (f'<pre><code class="language-{lang}">'
                                f'{code}</code></pre>')
        else:
            code_blocks[key] = f'<pre><code>{code}</code></pre>'
        return key

    text = re.sub(r'^```([^\n]*)\n(.*?)^```', code_block_repl,
                  text, flags=re.MULTILINE | re.DOTALL)

    def inline_code_repl(match):
        code = match.group(2).strip()
        key = f"{{{{INLINE-CODE-{len(inline_codes)}}}}}"
        inline_codes[key] = f'<code>{code}</code>'
        return key
        
    text = re.sub(r'(?<!`)(`+)(?!`)(.*?)(?<!`)\1(?!`)',
                  inline_code_repl, text)

    html_comments = {}

    def html_comment_repl(match):
        key = f"{{{{HTML-COMMENT-{len(html_comments)}}}}}"
        html_comments[key] = match.group(0)
        return key

    text = re.sub(r'<!--.*?-->', html_comment_repl, text, flags=re.DOTALL)

    blocks = re.split(r'\n{2,}', text)

    def process_inline(t):
        t = re.sub(r'\*\*\*(.*?)\*\*\*', r'<b><i>\1</i></b>', t)
        t = re.sub(r'___(.*?)___', r'<b><i>\1</i></b>', t)
        t = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', t)
        t = re.sub(r'__(.*?)__', r'<b>\1</b>', t)
        t = re.sub(r'(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)', r'<i>\1</i>', t)
        t = re.sub(r'(?<!_)_(?!_)(.*?)(?<!_)_(?!_)', r'<i>\1</i>', t)
        t = re.sub(r'==(.*?)==', r'<mark>\1</mark>', t)
        t = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', t)
        return t

    parsed_blocks = []

    for block in blocks:
        block = block.strip()
        if not block:
            continue

        if block.startswith('{{CODE-BLOCK-'):
            parsed_blocks.append(block)
            continue

        if re.match(r'^({{HTML-COMMENT-\d+}}\s*)+$', block):
            parsed_blocks.append(block)
            continue

        if re.match(r'^[-*_]{3,}$', block):
            parsed_blocks.append('<hr>')
            continue

        header_match = re.match(r'^(#{1,6})\s+(.*)', block)
        if header_match:
            level = len(header_match.group(1))
            content = process_inline(header_match.group(2))
            parsed_blocks.append(f'<h{level}>{content}</h{level}>')
            continue

        if re.match(r'^[-*+]\s+', block):
            items = []
            for line in block.split('\n'):
                line = re.sub(r'^[-*+]\s+', '', line)
                items.append(f'<li>{process_inline(line)}</li>')
            parsed_blocks.append('<ul>\n' + '\n'.join(items) + '\n</ul>')
            continue

        if re.match(r'^\d+\.\s+', block):
            items = []
            for line in block.split('\n'):
                line = re.sub(r'^\d+\.\s+', '', line)
                items.append(f'<li>{process_inline(line)}</li>')
            parsed_blocks.append('<ol>\n' + '\n'.join(items) + '\n</ol>')
            continue

        if '\n' in block and '|' in block:
            lines = block.split('\n')
            if len(lines) >= 2 and re.match(r'^[-:| ]+$', lines[1]):
                table_html = ['<table>']
                for i, line in enumerate(lines):
                    if i == 1:
                        continue
                    cells = [
                        c.strip()
                        for c in line.strip().strip('|').split('|')
                    ]
                    tag = 'th' if i == 0 else 'td'
                    row = ['<tr>']
                    for cell in cells:
                        row.append(f'<{tag}>{process_inline(cell)}</{tag}>')
                    row.append('</tr>')
                    table_html.append(''.join(row))
                table_html.append('</table>')
                parsed_blocks.append('\n'.join(table_html))
                continue

        parsed_blocks.append(f'<p>{process_inline(block)}</p>')

    html = '\n\n'.join(parsed_blocks)
    for k, v in inline_codes.items():
        html = html.replace(k, v)
    for k, v in code_blocks.items():
        html = html.replace(k, v)
    for k, v in html_comments.items():
        html = html.replace(k, v)

    return html

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 inkdown.py [file]")
        sys.exit(1)
    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        sys.exit(1)
    with open(filepath, 'r', encoding='utf-8') as f:
        md_text = f.read()
    html_text = parse_markdown(md_text)
    if filepath.endswith('.md'):
        outpath = filepath[:-3] + '.tags.html'
    else:
        outpath = filepath + '.tags.html'
    with open(outpath, 'w', encoding='utf-8') as f:
        f.write(html_text)
    print(f"Converted {filepath} to {outpath}")

if __name__ == '__main__':
    main()
