### Overview

**Inkdown** is a minimalist script that converts basic Markdown 
syntax to HTML tags. 

Currently, it supports the following syntax:

| Name | Markdown Syntax | HTML Tag |
|---|---| ---|
| paragraphs | | `<p></p>` |
| headlines | `#` to `######` | `<h1></h1>` to `<h6></h6>` |
| bold | `** **` `__ __` | `<b></b>` |
| italic | `* *` `_ _` | `<i></i>` |
| bold italic | `*** ***` `___ ___` | `<b><i></i></b>` |
| highlight | `== ==` | `<mark></mark>` |
| URLs | `[]()` | `<a href=""></a>` |
| inline codes | `` ` `` | `<code></code>` |
| code blocks | ` ``` ` | `<pre><code></code></pre>` |
| unordered lists | | `<ul><li></li></ul>` |
| ordered lists | | `<ol><li></li></ol>` |
| horizontal rules | `***` `___` `---` | `<hr>` |
| tables | | `<table></table>` |

### Usage

```bash
python3 inkdown.py [file]
# if you are using uv
uv run inkdown.py [file]
```

It outputs the converted file to the same directory, 
using the original filename with a `.tags.html` extension. 

### License

BSD 2-Clause License
