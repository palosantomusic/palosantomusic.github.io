#!/usr/bin/env python3
"""Build the Spanish (/es/) and German (/de/) pages from the English ones.

The English pages are the source of truth. Every element with a data-i18n key gets its
text from the `es:{...}` or `de:{...}` dictionary in that page's script, so Google can
index real HTML in each language instead of text swapped in by JavaScript.

Run after any change to an English page:

    python3 tools/build_es.py
"""
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://palosantomusic.de/"
LANGS = ("es", "de")
LOCALE = {"en": "en_GB", "es": "es_ES", "de": "de_DE"}

PAGES = {
    "index.html": {
        "es": {
            "title": "Palo Santo · Banda colombiana en Berlín | Música del Caribe colombiano",
            "description": "Palo Santo es una banda colombiana en Berlín que toca en vivo la música de la costa Caribe: bullerengue, cumbia, porro, puya y mapalé. Para conciertos, festivales, carnaval, danza y teatro.",
            "social": "Banda colombiana en Berlín · Bullerengue · Afrocolombiano · Folclor",
            "keywords": "Palo Santo, banda colombiana Berlín, banda colombiana en Berlín, contratar banda colombiana, banda de cumbia Berlín, banda del Caribe colombiano, bullerengue, afrocolombiano, folclor colombiano, cumbia, puya, mapalé, música colombiana, Berlín",
            "group": "Banda colombiana con sede en Berlín que toca bullerengue, cumbia, puya, mapalé y folclor afrocolombiano.",
        },
        "de": {
            "title": "Palo Santo · Kolumbianische Band in Berlin | Musik der kolumbianischen Karibik",
            "description": "Palo Santo ist eine kolumbianische Band in Berlin und spielt live die Musik der kolumbianischen Karibikküste: Bullerengue, Cumbia, Porro, Puya und Mapalé. Für Konzerte, Festivals, Karneval, Tanz und Theater.",
            "social": "Kolumbianische Band in Berlin · Bullerengue · Afrokolumbianisch · Folklore",
            "keywords": "Palo Santo, kolumbianische Band Berlin, kolumbianische Band buchen, Cumbia Band Berlin, Band kolumbianische Karibik, Bullerengue, afrokolumbianisch, Folklore, kolumbianische Folklore, Cumbia, Puya, Mapalé, kolumbianische Musik, Berlin, Latin Band Berlin",
            "group": "Kolumbianische Band aus Berlin, die Bullerengue, Cumbia, Puya, Mapalé und afrokolumbianische Folklore spielt.",
        },
    },
    "projects.html": {
        "es": {
            "title": "Proyectos: danza teatro, carnaval y colaboraciones culturales | Palo Santo",
            "description": "Palo Santo es una banda afrocolombiana en Berlín que también facilita espacios para la música, el baile y la cultura. Contextos, Karneval der Kulturen, Bulla de Matronas y más.",
            "social": "Palo Santo es una banda afrocolombiana en Berlín que también crea espacios para la música, el baile y la cultura.",
            "keywords": "Palo Santo, banda afrocolombiana Berlín, Contextos, Karneval der Kulturen, Alborada Bullerenguera, Bulla de Matronas, danza teatro Berlín, proyectos culturales Berlín, bullerengue Berlín, música colombiana Berlín",
            "group": "Banda del Caribe colombiano con sede en Berlín que también facilita espacios para la música, el baile y la cultura.",
        },
        "de": {
            "title": "Projekte: Tanztheater, Karneval und kulturelle Kooperationen | Palo Santo",
            "description": "Palo Santo ist eine afrokolumbianische Band in Berlin, die auch Räume für Musik, Tanz und Kultur schafft. Contextos, Karneval der Kulturen, Bulla de Matronas und mehr.",
            "social": "Palo Santo ist eine afrokolumbianische Band in Berlin, die auch Räume für Musik, Tanz und Kultur schafft.",
            "keywords": "Palo Santo, afrokolumbianische Band Berlin, Contextos, Karneval der Kulturen, Alborada Bullerenguera, Bulla de Matronas, Tanztheater Berlin, Kulturprojekte Berlin, Bullerengue Berlin, kolumbianische Musik Berlin",
            "group": "Band der kolumbianischen Karibik aus Berlin, die auch Räume für Musik, Tanz und Kultur schafft.",
        },
    },
    "our-rhythms.html": {
        "es": {
            "title": "Cumbia y bullerengue explicados: ritmos afrocolombianos | Palo Santo",
            "description": "¿Qué es el bullerengue? ¿Cuáles son sus tres aires? Una guía de la cumbia y el bullerengue, los ritmos afrocolombianos detrás del sonido de Palo Santo.",
            "social": "¿Qué es el bullerengue? Una guía de la cumbia y el bullerengue, los ritmos afrocolombianos de Palo Santo.",
            "keywords": "bullerengue, bullerengue Berlín, qué es el bullerengue, cumbia colombiana, origen de la cumbia, banda afrocolombiana Berlín, folclor colombiano, mapalé, puya, Palo Santo, banda colombiana Berlín, música del Caribe",
            "group": "Banda colombiana con sede en Berlín que toca cumbia, bullerengue, puya, mapalé y otros ritmos afrocolombianos de la costa Caribe.",
        },
        "de": {
            "title": "Cumbia und Bullerengue erklärt: afrokolumbianische Rhythmen | Palo Santo",
            "description": "Was ist Bullerengue? Welche drei Aires gibt es? Ein Leitfaden zu Cumbia und Bullerengue, den afrokolumbianischen Rhythmen hinter dem Sound von Palo Santo.",
            "social": "Was ist Bullerengue? Ein Leitfaden zu Cumbia und Bullerengue, den afrokolumbianischen Rhythmen von Palo Santo.",
            "keywords": "Bullerengue, Bullerengue Berlin, was ist Bullerengue, kolumbianische Cumbia, Ursprung der Cumbia, afrokolumbianische Band Berlin, kolumbianische Folklore, Mapalé, Puya, Palo Santo, kolumbianische Band Berlin, karibische Musik",
            "group": "Kolumbianische Band aus Berlin, die Cumbia, Bullerengue, Puya, Mapalé und weitere afrokolumbianische Rhythmen der Karibikküste spielt.",
        },
    },
    "projects/contextos/index.html": {
        "es": {
            "title": "Contextos: danza teatro y bullerengue en vivo | Palo Santo",
            "description": "Contextos, un intercambio de danza teatro entre Memorias Danza Teatro (Cartagena) y Schw3rpunkt Kollektiv (Berlín), con bullerengue en vivo de Palo Santo. ACUD Theater, sep 2025.",
            "social": "Un intercambio de danza teatro entre Cartagena y Berlín, con bullerengue en vivo de Palo Santo.",
            "keywords": "Contextos, Memorias Danza Teatro, Schw3rpunkt Kollektiv, ACUD Theater, danza teatro Berlín, bullerengue, bailes cantados, Palo Santo, Goethe-Institut",
            "event": "Un intercambio de danza teatro entre Memorias Danza Teatro (Cartagena) y Schw3rpunkt Kollektiv (Berlín), con raíces en los bailes cantados del Caribe afrocolombiano y bullerengue en vivo de Palo Santo.",
        },
        "de": {
            "title": "Contextos: Tanztheater mit Live-Bullerengue | Palo Santo",
            "description": "Contextos, ein Tanztheater-Austausch zwischen Memorias Danza Teatro (Cartagena) und dem Schw3rpunkt Kollektiv (Berlin), mit Live-Bullerengue von Palo Santo. ACUD Theater, Sep. 2025.",
            "social": "Ein Tanztheater-Austausch zwischen Cartagena und Berlin, mit Live-Bullerengue von Palo Santo.",
            "keywords": "Contextos, Memorias Danza Teatro, Schw3rpunkt Kollektiv, ACUD Theater, Tanztheater Berlin, Bullerengue, Bailes cantados, Palo Santo, Goethe-Institut",
            "event": "Ein Tanztheater-Austausch zwischen Memorias Danza Teatro (Cartagena) und dem Schw3rpunkt Kollektiv (Berlin), verwurzelt in den Bailes cantados der afrokolumbianischen Karibik, mit Live-Bullerengue von Palo Santo.",
        },
    },
    "projects/karneval-der-kulturen-2026/index.html": {
        "es": {
            "title": "Alborada Bullerenguera en el Karneval der Kulturen 2026 | Palo Santo",
            "description": "Comparsa No. 43: Palo Santo, Canoafolk y Memorias Danza Teatro sacaron el bullerengue a las calles de Berlín en el Karneval der Kulturen 2026. Fotos e historia.",
            "social": "La Comparsa No. 43 sacó el bullerengue a las calles de Berlín en el Karneval der Kulturen 2026.",
            "keywords": "Karneval der Kulturen 2026, Alborada Bullerenguera, Comparsa 43, bullerengue Berlín, Canoafolk, Memorias Danza Teatro, Palo Santo, carnaval Berlín, afrocolombiano",
            "event": "Palo Santo, Canoafolk y Memorias Danza Teatro desfilaron como Comparsa No. 43 en el Karneval der Kulturen de Berlín y sacaron el bullerengue a la calle.",
        },
        "de": {
            "title": "Alborada Bullerenguera beim Karneval der Kulturen 2026 | Palo Santo",
            "description": "Comparsa Nr. 43: Palo Santo, Canoafolk und Memorias Danza Teatro brachten den Bullerengue beim Karneval der Kulturen 2026 auf die Straßen Berlins. Fotos und Geschichte.",
            "social": "Die Comparsa Nr. 43 brachte den Bullerengue beim Karneval der Kulturen 2026 auf die Straßen Berlins.",
            "keywords": "Karneval der Kulturen 2026, Alborada Bullerenguera, Comparsa 43, Bullerengue Berlin, Canoafolk, Memorias Danza Teatro, Palo Santo, Karneval Berlin, afrokolumbianisch",
            "event": "Palo Santo, Canoafolk und Memorias Danza Teatro zogen als Comparsa Nr. 43 beim Karneval der Kulturen durch Berlin und brachten den Bullerengue auf die Straße.",
        },
    },
    "projects/bulla-de-matronas-2026/index.html": {
        "es": {
            "title": "Bulla de Matronas en Berlín: concierto de bullerengue en vivo 2026 | Palo Santo",
            "description": "Vacile Collective y Palo Santo trajeron a Bulla de Matronas, maestras del bullerengue del Caribe colombiano, a Panke Culture en Berlín para un concierto y un taller. Fotos e historia.",
            "social": "Las maestras de Bulla de Matronas en vivo en Berlín, con Palo Santo en tarima.",
            "keywords": "Bulla de Matronas, La Poderosa, Eco de Tambo, bullerengue Berlín, Panke Culture, El Vacile, Vacile Collective, Palo Santo, música afrocolombiana Berlín, Caribe colombiano",
            "event": "Vacile Collective y Palo Santo trajeron a Berlín a las maestras del bullerengue de Bulla de Matronas para un concierto en vivo en Panke Culture y un taller abierto.",
        },
        "de": {
            "title": "Bulla de Matronas in Berlin: Live-Bullerengue-Konzert 2026 | Palo Santo",
            "description": "Vacile Collective und Palo Santo holten Bulla de Matronas, Bullerengue-Maestras von der kolumbianischen Karibikküste, für ein Konzert und einen Workshop ins Panke Culture Berlin. Fotos und Geschichte.",
            "social": "Die Bullerengue-Maestras von Bulla de Matronas live in Berlin, mit Palo Santo auf der Bühne.",
            "keywords": "Bulla de Matronas, La Poderosa, Eco de Tambo, Bullerengue Berlin, Panke Culture, El Vacile, Vacile Collective, Palo Santo, afrokolumbianische Musik Berlin, kolumbianische Karibik",
            "event": "Vacile Collective und Palo Santo holten die Bullerengue-Maestras von Bulla de Matronas für ein Live-Konzert im Panke Culture und einen offenen Workshop nach Berlin.",
        },
    },
    "projects/tonada-berlin-2026/index.html": {
        "es": {
            "title": "Tonada en Berlín · Bullerengue 2026 | Palo Santo, banda colombiana en Berlín",
            "description": "Palo Santo, banda colombiana en Berlín, se unió a Calentura y Somos para traer a Tonada, uno de los grandes grupos de bullerengue del Caribe colombiano, a Panke Culture para un concierto y talleres.",
            "social": "Tonada, bullerengue de Barranquilla, en vivo en Berlín con Palo Santo, banda colombiana en Berlín, y Calentura.",
            "keywords": "banda colombiana Berlín, Palo Santo banda colombiana, Tonada, Tonada bullerengue, Mathieu Ruz, bullerengue Berlín, Panke Culture, Calentura Berlín, Palo Santo, música afrocolombiana Berlín, Caribe colombiano, Barranquilla",
            "event": "Palo Santo, banda colombiana en Berlín, junto con Calentura y Somos trajo a Tonada, uno de los grandes grupos de bullerengue del Caribe colombiano, a Panke Culture en Berlín para un concierto y talleres.",
        },
        "de": {
            "title": "Tonada in Berlin · Bullerengue 2026 | Palo Santo, kolumbianische Band in Berlin",
            "description": "Palo Santo, eine kolumbianische Band in Berlin, holte mit Calentura und Somos Tonada, eine der führenden Bullerengue-Gruppen der kolumbianischen Karibik, für ein Konzert und Workshops ins Panke Culture.",
            "social": "Tonada, Bullerengue aus Barranquilla, live in Berlin mit Palo Santo, der kolumbianischen Band aus Berlin, und Calentura.",
            "keywords": "kolumbianische Band Berlin, Palo Santo kolumbianische Band, Tonada, Tonada Bullerengue, Mathieu Ruz, Bullerengue Berlin, Panke Culture, Calentura Berlin, Palo Santo, afrokolumbianische Musik Berlin, kolumbianische Karibik, Barranquilla",
            "event": "Palo Santo, eine kolumbianische Band in Berlin, holte zusammen mit Calentura und Somos Tonada, eine der führenden Bullerengue-Gruppen der kolumbianischen Karibik, für ein Konzert und Workshops ins Panke Culture nach Berlin.",
        },
    },
}

PAIR = re.compile(r"'([\w-]+)'\s*:\s*'((?:\\.|[^'\\])*)'")


def lang_dict(src: str, lang: str) -> dict:
    start = src.index(f"  {lang}:{{")
    end = src.index("\n  }", start)
    return {k: v.replace("\\'", "'") for k, v in PAIR.findall(src[start:end])}


def page_path(name: str) -> str:
    """index.html -> '', projects/contextos/index.html -> 'projects/contextos/'."""
    return name[: -len("index.html")] if name.endswith("index.html") else name


def lang_href(name: str, here: str, to: str) -> str:
    """Relative link from page `name` in language `here` to the same page in `to`."""
    depth = name.count("/") + (0 if here == "en" else 1)
    href = "../" * depth + ("" if to == "en" else to + "/") + page_path(name)
    return href or "./"


def to_parent(url: str) -> str:
    """Relative asset URLs need one more ../ once the page lives under /es/ or /de/.

    Page links stay as they are, so they resolve to the page in the same language.
    """
    if re.match(r"(\.\./)*assets/", url):
        return "../" + url
    return url


def text(html: str) -> str:
    return BeautifulSoup(html, "html.parser").get_text()


def build(name: str, lang: str, cfg: dict) -> None:
    src = (ROOT / name).read_text(encoding="utf-8")
    words = lang_dict(src, lang)
    soup = BeautifulSoup(src, "html.parser")
    url = BASE + lang + "/" + page_path(name)

    soup.html["lang"] = lang

    # Translate every data-i18n element.
    for el in soup.select("[data-i18n]"):
        val = words.get(el["data-i18n"])
        if val is not None:
            el.clear()
            el.append(BeautifulSoup(val, "html.parser"))

    # Head: title, description, social, canonical, locale.
    soup.title.string = cfg["title"]
    for sel, attr, val in [
        ('meta[name="description"]', "content", cfg["description"]),
        ('meta[name="keywords"]', "content", cfg["keywords"]),
        ('meta[property="og:title"]', "content", cfg["title"]),
        ('meta[name="twitter:title"]', "content", cfg["title"]),
        ('meta[property="og:description"]', "content", cfg["social"]),
        ('meta[name="twitter:description"]', "content", cfg["social"]),
        ('meta[property="og:locale"]', "content", LOCALE[lang]),
        ('meta[property="og:locale:alternate"]', "content", LOCALE["en"]),
        ('link[rel="canonical"]', "href", url),
        ('meta[property="og:url"]', "content", url),
    ]:
        tag = soup.select_one(sel)
        if tag:
            tag[attr] = val

    # Relative URLs -> one level up.
    for tag in soup.find_all(True):
        for attr in ("src", "href", "poster", "data-full"):
            if tag.has_attr(attr):
                tag[attr] = to_parent(tag[attr])
        if tag.has_attr("srcset"):
            tag["srcset"] = ", ".join(
                " ".join([to_parent(part.split()[0])] + part.split()[1:])
                for part in tag["srcset"].split(",")
            )
    for style in soup.find_all("style"):
        style.string = re.sub(r"url\('((?:\.\./)*)assets/", r"url('../\1assets/", style.string)

    # Language switch: same page in every language, current one marked.
    for a in soup.select("#lang-sw a"):
        to = a["hreflang"]
        a["href"] = lang_href(name, lang, to)
        if to == lang:
            a["aria-current"] = "true"
        elif a.has_attr("aria-current"):
            del a["aria-current"]

    # Structured data in this language.
    for script in soup.find_all("script", type="application/ld+json"):
        data = json.loads(script.string)
        if data.get("@type") == "Event" and "event" in cfg:
            data["description"] = cfg["event"]
        if data.get("@type") == "MusicGroup" and "group" in cfg:
            data["description"] = cfg["group"]
        if data.get("@type") == "FAQPage":
            for i, item in enumerate(data["mainEntity"], start=1):
                if f"faq{i}-q" in words:
                    item["name"] = text(words[f"faq{i}-q"])
                    item["acceptedAnswer"]["text"] = text(words[f"faq{i}-a"])
        script.string = "\n" + json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    out = ROOT / lang / name
    out.parent.mkdir(parents=True, exist_ok=True)
    html = str(soup)
    html = html.replace(
        "<!DOCTYPE html>",
        "<!DOCTYPE html>\n<!-- GENERATED by tools/build_es.py from " + name + " — edit the English page and re-run. -->",
        1,
    )
    out.write_text(html, encoding="utf-8")
    print("wrote", f"{lang}/{name}", f"({len(words)} strings)")


# Old URLs that moved. Each gets a small page that sends visitors (and Google) to the new one,
# so links already shared keep working. GitHub Pages has no server-side redirects.
REDIRECTS = {
    "work.html": "projects.html",
    "work/contextos/index.html": "projects/contextos/index.html",
    "work/karneval-der-kulturen-2026/index.html": "projects/karneval-der-kulturen-2026/index.html",
    "work/bulla-de-matronas-2026/index.html": "projects/bulla-de-matronas-2026/index.html",
}

REDIRECT_PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>Palo Santo</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace("{url}" + location.hash)</script>
</head><body><a href="{url}">{url}</a></body></html>
"""


def write_redirects() -> None:
    for old, new in REDIRECTS.items():
        for lang in ("en",) + LANGS:
            prefix = "" if lang == "en" else lang + "/"
            out = ROOT / (prefix + old)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(REDIRECT_PAGE.format(url=BASE + prefix + page_path(new)), encoding="utf-8")
            print("redirect", prefix + old, "->", prefix + page_path(new))


if __name__ == "__main__":
    for name, cfgs in PAGES.items():
        for lang in LANGS:
            build(name, lang, cfgs[lang])
    write_redirects()
