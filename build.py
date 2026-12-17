import re
import shutil
from pathlib import Path
import markdown
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

cont_dir = Path("source/content")
blog_dir = Path("source/content/blog")
libr_dir_items = Path("source/content/library")
temp_dir = Path("source/templates")
stat_dir = Path("source/static")
gall_dir = Path("source/gallery")
libr_dir = Path("source/library")
site_dir = Path("")

source_paths = [
    cont_dir, blog_dir, temp_dir, stat_dir, gall_dir, site_dir, libr_dir, libr_dir_items
]

base_temp = (temp_dir / "base.html").read_text(encoding="utf-8")
page_temp = (temp_dir / "page.html").read_text(encoding="utf-8")
post_temp = (temp_dir / "post.html").read_text(encoding="utf-8")
blog_temp = (temp_dir / "blog.html").read_text(encoding="utf-8")

# output root folders
final_dir_posts = (site_dir / "posts")
final_dir_links = (site_dir / "links")
final_dir_blog = (site_dir / "blog")
final_dir_static = (site_dir / "static")
final_dir_gallery = (site_dir / "gallery")
final_dir_library = (site_dir / "library")

final_directories = [
    final_dir_posts, final_dir_links, final_dir_blog, final_dir_static, final_dir_gallery, final_dir_library
]

# output root files
file_404 = (site_dir / "404.html")
file_index = (site_dir / "index.html")

final_files = [
    file_404, file_index
]

def render(body, title):
    result = base_temp.replace("{{ title }}", title).replace("{{ content }}", body)
    return result

def convert(path):
    md = markdown.Markdown(extensions=["meta", "fenced_code", "tables", "md_in_html"])
    html = md.convert(Path(path).read_text(encoding="utf-8"))
    html = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener noreferrer"', html)
    return (html, md.Meta)

def clear_directories():
    for directory in final_directories:
        if directory.exists():
            shutil.rmtree(directory)

    for file in final_files:
        if file.exists():
            file.unlink()

def make_about():
    html, meta = convert(cont_dir / "about.md")
    body = page_temp.replace("{{ title }}", meta["title"][0]).replace("{{ content }}", html)
    (site_dir / "index.html").write_text(render(body, meta["title"][0]), encoding="utf-8")

def make_404():
    html, meta = convert(cont_dir / "404.md")
    body = page_temp.replace("{{ title }}", meta["title"][0]).replace("{{ content }}", html)
    (site_dir / "404.html").write_text(render(body, meta["title"][0]), encoding="utf-8")

def make_links():
    html, meta = convert(cont_dir / "links.md")
    body = page_temp.replace("{{ title }}", meta["title"][0]).replace("{{ content }}", html)
    final_dir_links.mkdir(parents=True, exist_ok=True)
    (final_dir_links / "index.html").write_text(render(body, meta["title"][0]), encoding="utf-8")

def make_gallery():
    html, meta = convert(cont_dir / "gallery.md")
    body = page_temp.replace("{{ title }}", meta["title"][0]).replace("{{ content }}", html)
    final_dir_gallery.mkdir(parents=True, exist_ok=True)
    (final_dir_gallery / "index.html").write_text(render(body, meta["title"][0]), encoding="utf-8")

def make_library():
    html, meta = convert(cont_dir / "library.md")
    body = page_temp.replace("{{ title }}", meta["title"][0]).replace("{{ content }}", html)
    final_dir_library.mkdir(parents=True, exist_ok=True)
    (final_dir_library / "index.html").write_text(render(body, meta["title"][0]), encoding="utf-8")

def make_blog_posts():
    posts = []
    for file in blog_dir.glob("*.md"):
        html, meta = convert(file)
        slug = file.stem[11:]
        date = meta["date"][0]
        title = meta["title"][0]
        body = post_temp.replace("{{ title }}", title).replace("{{ date }}", date).replace("{{ content }}", html)
        post_dir = final_dir_blog / slug
        post_dir.mkdir(parents=True, exist_ok=True)
        (post_dir / "index.html").write_text(render(body, title), encoding="utf-8")
        match = re.search(r"<p>.*?</p>", html, re.DOTALL)
        excerpt = match.group(0) if match else html
        posts.append({"title": title, "date": date, "slug": slug, "html": html, "excerpt": excerpt})
    return posts

def make_library_posts():
    for file in libr_dir_items.glob("*.md"):
        html, meta = convert(file)
        slug = file.stem[0:]
        title = meta["title"][0]
        date = meta["date"][0]
        body = post_temp.replace("{{ title }}", title).replace("{{ date }}", date).replace("{{ content }}", html)
        post_dir = final_dir_library / slug
        post_dir.mkdir(parents=True, exist_ok=True)
        (post_dir / "index.html").write_text(render(body, title), encoding="utf-8")
        match = re.search(r"<p>.*?</p>", html, re.DOTALL)
        excerpt = match.group(0) if match else html

def make_blog_index(posts):
    all_html = ""
    tabs = "            "
    for post in posts:
        all_html += f'{tabs}<h2><a href="/blog/{post["slug"]}/">{post["title"]}</a></h2><p>{post["date"]}</p>{post["excerpt"]}<p class="read-more"><a href="/blog/{post["slug"]}/">read more</a></p>'
        if post != posts[-1]:
            all_html += f'\n{tabs}<hr>\n'
    blog_body = blog_temp.replace("{{ content }}", all_html)
    final_dir_blog.mkdir(parents=True, exist_ok=True)
    (final_dir_blog / "index.html").write_text(render(blog_body, "Blog"), encoding="utf-8")

def make_settings():
    shutil.copytree(stat_dir, site_dir / "static")

clear_directories()
make_about()
make_links()
make_404()
make_gallery()
make_library()

make_library_posts()

posts = make_blog_posts()
posts.sort(key=lambda p: p["date"], reverse=True)
make_blog_index(posts)

make_settings()

server = HTTPServer(("", 8000), SimpleHTTPRequestHandler)
server.serve_forever()