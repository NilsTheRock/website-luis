"""Erzeugt den ausfüllbaren Fragenkatalog (PDF mit Formularfeldern) für die Website.

Aufruf:  python generate_fragenkatalog.py [ausgabe.pdf]
Benötigt: reportlab, Schriften Open Sans und Liberation Serif (Fedora-Pakete).
"""

import sys
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.acroform import AcroForm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN_X = 50
MARGIN_TOP = 60
MARGIN_BOTTOM = 60
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN_X

COLOR_TEXT = HexColor("#1f2421")
COLOR_MUTED = HexColor("#5f6862")
COLOR_ACCENT = HexColor("#2f5d3a")
COLOR_LINE = HexColor("#d5dad6")
COLOR_FIELD_FILL = HexColor("#f6f8f6")
COLOR_FIELD_BORDER = HexColor("#9aa59d")
COLOR_CARD = HexColor("#fafbfa")

def _circle_arc_stream(size, r, arcs=(0, 1, 2, 3), rotated=False):
    """Korrigierte Fassung von AcroForm.circleArcStream.

    reportlab skaliert Mittelpunkt und Radius zusätzlich mit size/20, wodurch
    Radio-Buttons kleiner als 20 pt verzerrt und versetzt gezeichnet werden.
    """
    half = size * 0.5
    control = 0.55231 * r
    matrix = "0.7071 0.7071 -0.7071 0.7071" if rotated else "1 0 0 1"
    segments = {
        0: (f"{r} 0 m", f"{r} {control} {control} {r} 0 {r} c"),
        1: (f"0 {r} m", f"{-control} {r} {-r} {control} {-r} 0 c"),
        2: (f"{-r} 0 m", f"{-r} {-control} {-control} {-r} 0 {-r} c"),
        3: (f"0 {-r} m", f"{control} {-r} {r} {-control} {r} 0 c"),
    }
    parts = [f"{matrix} {half} {half} cm"]
    for arc in (0, 1, 2, 3):
        if arc in arcs:
            move, curve = segments[arc]
            if len(parts) == 1:
                parts.append(move)
            parts.append(curve)
    return "\n".join(parts)


AcroForm.circleArcStream = staticmethod(_circle_arc_stream)

FONT_DIR_SANS = Path("/usr/share/fonts/open-sans")
FONT_DIR_SERIF = Path("/usr/share/fonts/liberation-serif-fonts")


def register_fonts():
    """Registriert die eingebetteten TrueType-Schriften."""
    fonts = {
        "Sans": FONT_DIR_SANS / "OpenSans-Regular.ttf",
        "Sans-Bold": FONT_DIR_SANS / "OpenSans-Bold.ttf",
        "Sans-Semibold": FONT_DIR_SANS / "OpenSans-Semibold.ttf",
        "Sans-ExtraBold": FONT_DIR_SANS / "OpenSans-ExtraBold.ttf",
        "Sans-Italic": FONT_DIR_SANS / "OpenSans-Italic.ttf",
        "Serif": FONT_DIR_SERIF / "LiberationSerif-Regular.ttf",
        "Serif-Bold": FONT_DIR_SERIF / "LiberationSerif-Bold.ttf",
    }
    for font_name, font_path in fonts.items():
        pdfmetrics.registerFont(TTFont(font_name, str(font_path)))


# --------------------------------------------------------------------------
# Inhalte: Farbwelten
# --------------------------------------------------------------------------

COLOR_THEMES = [
    {
        "name": "Waldgrün klassisch",
        "description": "Tiefes Grün mit warmem Creme und goldenem Akzent. Naturverbunden, seriös.",
        "swatches": ["#1f3d2b", "#4f7942", "#c8a24a", "#f4f1e8", "#1c1c1c"],
        "background": "#f4f1e8", "header": "#1f3d2b", "heading": "#1f3d2b",
        "text": "#4a4a4a", "accent": "#c8a24a", "accent_text": "#1c1c1c",
    },
    {
        "name": "Holz & Erde",
        "description": "Warme Braun- und Sandtöne mit olivgrünem Akzent. Handwerklich, bodenständig.",
        "swatches": ["#4e3626", "#8b5e3c", "#6b8e23", "#e8dcc8", "#faf7f2"],
        "background": "#faf7f2", "header": "#4e3626", "heading": "#4e3626",
        "text": "#5a4a3e", "accent": "#6b8e23", "accent_text": "#ffffff",
    },
    {
        "name": "Anthrazit & Signalorange",
        "description": "Dunkles Grau mit kräftigem Orange wie Schutzkleidung. Modern, kraftvoll.",
        "swatches": ["#262626", "#4a4a4a", "#e8671a", "#f2f2f2", "#ffffff"],
        "background": "#ffffff", "header": "#262626", "heading": "#262626",
        "text": "#555555", "accent": "#e8671a", "accent_text": "#ffffff",
    },
    {
        "name": "Nadelwald & Signalgelb",
        "description": "Dunkles Tannengrün mit leuchtendem Gelb. Auffällig, gut erkennbar.",
        "swatches": ["#173630", "#2f5d50", "#f2c230", "#eef2ef", "#ffffff"],
        "background": "#eef2ef", "header": "#173630", "heading": "#173630",
        "text": "#3f4f4a", "accent": "#f2c230", "accent_text": "#173630",
    },
    {
        "name": "Hell & natürlich",
        "description": "Viel Weiß mit sanftem Salbeigrün. Ruhig, luftig, minimalistisch.",
        "swatches": ["#344e41", "#588157", "#a3b18a", "#f3f5f0", "#ffffff"],
        "background": "#ffffff", "header": "#f3f5f0", "heading": "#344e41",
        "text": "#5c6b60", "accent": "#588157", "accent_text": "#ffffff",
    },
    {
        "name": "Dunkler Wald",
        "description": "Dunkle Seite mit hellem Text und frischem Grün. Edel, atmosphärisch.",
        "swatches": ["#111a15", "#1f2b24", "#7fb069", "#d9e2dc", "#f5f7f5"],
        "background": "#111a15", "header": "#1f2b24", "heading": "#f5f7f5",
        "text": "#b5c2b9", "accent": "#7fb069", "accent_text": "#111a15",
    },
]

FONT_STYLES = [
    ("Modern & sachlich", "Sans-Bold", "Sans", False,
     "Klare, serifenlose Schrift. Gut lesbar, zeitgemäß."),
    ("Klassisch & traditionell", "Serif-Bold", "Serif", False,
     "Schrift mit Serifen. Wirkt etabliert und vertrauenswürdig."),
    ("Kräftig & robust", "Sans-ExtraBold", "Sans", True,
     "Fette Überschriften in Großbuchstaben. Wirkt stark und handfest."),
]


# --------------------------------------------------------------------------
# Layout-Engine
# --------------------------------------------------------------------------

class QuestionnaireBuilder:
    """Setzt Fragen, Formularfelder und Grafiken fortlaufend auf A4-Seiten."""

    def __init__(self, output_path):
        self.canvas = canvas.Canvas(str(output_path), pagesize=A4)
        self.canvas.setTitle("Fragenkatalog Website")
        self.canvas.setAuthor("Fragenkatalog Website")
        self.form = self.canvas.acroForm
        self.cursor_y = PAGE_HEIGHT - MARGIN_TOP
        self.page_number = 1
        self.field_counter = 0

    # ---- Seitenverwaltung -------------------------------------------------

    def _draw_footer(self):
        c = self.canvas
        c.setStrokeColor(COLOR_LINE)
        c.setLineWidth(0.5)
        c.line(MARGIN_X, 40, PAGE_WIDTH - MARGIN_X, 40)
        c.setFont("Sans", 8)
        c.setFillColor(COLOR_MUTED)
        c.drawString(MARGIN_X, 28, "Fragenkatalog Website · Waldservice")
        c.drawRightString(PAGE_WIDTH - MARGIN_X, 28, f"Seite {self.page_number}")

    def new_page(self):
        """Schließt die aktuelle Seite ab und beginnt eine neue."""
        self._draw_footer()
        self.canvas.showPage()
        self.page_number += 1
        self.cursor_y = PAGE_HEIGHT - MARGIN_TOP

    def ensure_space(self, height):
        """Bricht um, falls der Block nicht mehr auf die Seite passt."""
        if self.cursor_y - height < MARGIN_BOTTOM:
            self.new_page()

    def save(self):
        self._draw_footer()
        self.canvas.save()

    def unique_name(self, prefix):
        self.field_counter += 1
        return f"{prefix}_{self.field_counter}"

    # ---- Text ------------------------------------------------------------

    def draw_wrapped(self, text, x, y, width, font="Sans", size=10, leading=None, color=COLOR_TEXT):
        """Zeichnet umbrochenen Text ab Oberkante y und liefert die Höhe."""
        leading = leading or size * 1.4
        lines = simpleSplit(text, font, size, width)
        c = self.canvas
        c.setFont(font, size)
        c.setFillColor(color)
        for index, line in enumerate(lines):
            c.drawString(x, y - size - index * leading, line)
        return len(lines) * leading

    @staticmethod
    def wrapped_height(text, width, font="Sans", size=10, leading=None):
        leading = leading or size * 1.4
        return len(simpleSplit(text, font, size, width)) * leading

    def paragraph(self, text, size=10, color=COLOR_TEXT, font="Sans", space_after=8):
        height = self.wrapped_height(text, CONTENT_WIDTH, font, size)
        self.ensure_space(height)
        self.draw_wrapped(text, MARGIN_X, self.cursor_y, CONTENT_WIDTH, font, size, color=color)
        self.cursor_y -= height + space_after

    def section(self, number, title, intro=None, start_new_page=False):
        """Abschnittsüberschrift; beginnt neue Seite, wenn wenig Platz bleibt."""
        if start_new_page and self.cursor_y < PAGE_HEIGHT - MARGIN_TOP:
            self.new_page()
        self.ensure_space(140)
        c = self.canvas
        c.setFillColor(COLOR_ACCENT)
        c.setFont("Sans-Bold", 16)
        c.drawString(MARGIN_X, self.cursor_y - 16, f"{number}  {title}")
        self.cursor_y -= 26
        c.setStrokeColor(COLOR_ACCENT)
        c.setLineWidth(1.2)
        c.line(MARGIN_X, self.cursor_y, MARGIN_X + CONTENT_WIDTH, self.cursor_y)
        self.cursor_y -= 12
        if intro:
            self.paragraph(intro, size=9.5, color=COLOR_MUTED, space_after=10)

    # ---- Fragen ------------------------------------------------------------

    def question(self, number, text, body_height, draw_body, hint=None):
        """Setzt Fragetitel, optionalen Hinweis und den Antwortbereich als Block."""
        title_width = CONTENT_WIDTH - 30
        title_height = self.wrapped_height(text, title_width, "Sans-Semibold", 10.5)
        hint_height = self.wrapped_height(hint, title_width, "Sans-Italic", 8.5) + 2 if hint else 0
        total = title_height + hint_height + 6 + body_height + 16
        self.ensure_space(total)

        c = self.canvas
        c.setFont("Sans-Bold", 10.5)
        c.setFillColor(COLOR_ACCENT)
        c.drawString(MARGIN_X, self.cursor_y - 10.5, number)
        self.draw_wrapped(text, MARGIN_X + 30, self.cursor_y, title_width, "Sans-Semibold", 10.5)
        self.cursor_y -= title_height
        if hint:
            self.cursor_y -= 2
            self.draw_wrapped(hint, MARGIN_X + 30, self.cursor_y, title_width, "Sans-Italic", 8.5,
                              color=COLOR_MUTED)
            self.cursor_y -= hint_height - 2
        self.cursor_y -= 6
        draw_body(MARGIN_X + 30, self.cursor_y, CONTENT_WIDTH - 30)
        self.cursor_y -= body_height + 16

    # ---- Formularfelder ----------------------------------------------------

    def _text_field(self, name, x, y_bottom, width, height, multiline=False, tooltip=""):
        self.form.textfield(
            name=name, tooltip=tooltip or name, x=x, y=y_bottom, width=width, height=height,
            fontName="Helvetica", fontSize=9.5, borderColor=COLOR_FIELD_BORDER,
            fillColor=COLOR_FIELD_FILL, textColor=COLOR_TEXT, borderWidth=0.7,
            forceBorder=True, fieldFlags="multiline" if multiline else "",
        )

    def _toggle(self, multi, group_name, value, x, y_bottom, size=11, tooltip=""):
        # fieldFlags explizit setzen: reportlab markiert Buttons sonst als Pflichtfeld.
        if multi:
            self.form.checkbox(
                name=f"{group_name}_{value}", tooltip=tooltip, x=x, y=y_bottom, size=size,
                buttonStyle="check", fieldFlags="", borderColor=COLOR_FIELD_BORDER, fillColor=white,
                textColor=COLOR_ACCENT, borderWidth=0.8, forceBorder=True,
            )
        else:
            self.form.radio(
                name=group_name, tooltip=tooltip, value=value, selected=False, x=x, y=y_bottom,
                size=size, buttonStyle="circle", shape="circle", fieldFlags="radio",
                borderColor=COLOR_FIELD_BORDER,
                fillColor=white, textColor=COLOR_ACCENT, borderWidth=0.8, forceBorder=True,
            )

    def ask_text(self, number, text, lines=1, hint=None):
        """Frage mit Freitextfeld (ein- oder mehrzeilig)."""
        name = self.unique_name(f"frage_{number}")
        height = 20 if lines == 1 else 14 * lines + 8

        def draw(x, y, width):
            self._text_field(name, x, y - height, width, height, multiline=lines > 1, tooltip=text)

        self.question(number, text, height, draw, hint)

    def ask_fields(self, number, text, labeled_fields, hint=None, label_width=150):
        """Frage mit mehreren beschrifteten einzeiligen Feldern."""
        row_height = 24
        height = row_height * len(labeled_fields) - 4

        def draw(x, y, width):
            for index, (label, lines) in enumerate(labeled_fields):
                row_top = y - index * row_height
                field_height = 20
                self.canvas.setFont("Sans", 9.5)
                self.canvas.setFillColor(COLOR_TEXT)
                self.canvas.drawString(x, row_top - 13.5, label)
                self._text_field(self.unique_name(f"frage_{number}"), x + label_width,
                                 row_top - field_height, width - label_width, field_height,
                                 multiline=lines > 1, tooltip=label)

        self.question(number, text, height, draw, hint)

    def ask_choice(self, number, text, options, multi=False, columns=2, other_label=None, hint=None):
        """Frage mit Einfach- (Radio) oder Mehrfachauswahl (Checkbox), optional mit Freitext."""
        group_name = self.unique_name(f"frage_{number}")
        column_gap = 12
        label_offset = 17

        def layout(width):
            column_width = (width - column_gap * (columns - 1)) / columns
            rows = [options[i:i + columns] for i in range(0, len(options), columns)]
            row_heights = []
            for row in rows:
                tallest = max(len(simpleSplit(o, "Sans", 9.5, column_width - label_offset)) for o in row)
                row_heights.append(max(18, tallest * 13 + 5))
            return column_width, rows, row_heights

        column_width, rows, row_heights = layout(CONTENT_WIDTH - 30)
        height = sum(row_heights) + (22 if other_label else 0)

        def draw(x, y, width):
            row_top = y
            option_index = 0
            for row, row_height in zip(rows, row_heights):
                for column, option in enumerate(row):
                    option_x = x + column * (column_width + column_gap)
                    self._toggle(multi, group_name, f"opt{option_index}", option_x, row_top - 12,
                                 tooltip=option)
                    self.draw_wrapped(option, option_x + label_offset, row_top + 1.5,
                                      column_width - label_offset, "Sans", 9.5, leading=13)
                    option_index += 1
                row_top -= row_height
            if other_label:
                self._toggle(multi, group_name, "sonstiges", x, row_top - 12, tooltip=other_label)
                self.canvas.setFont("Sans", 9.5)
                self.canvas.setFillColor(COLOR_TEXT)
                self.canvas.drawString(x + label_offset, row_top - 10.5, f"{other_label}:")
                label_width = pdfmetrics.stringWidth(f"{other_label}:", "Sans", 9.5)
                field_x = x + label_offset + label_width + 6
                self._text_field(f"{group_name}_sonstiges_text", field_x, row_top - 15,
                                 x + width - field_x, 18, tooltip=other_label)

        self.question(number, text, height, draw, hint)

    def ask_visual_choice(self, number, text, options, illustration_height=70, hint=None):
        """Einfachauswahl mit kleiner Skizze pro Option (nebeneinander)."""
        group_name = self.unique_name(f"frage_{number}")
        column_gap = 14
        width_total = CONTENT_WIDTH - 30
        column_width = (width_total - column_gap * (len(options) - 1)) / len(options)
        label_height = max(self.wrapped_height(label, column_width - 17, "Sans", 9.5, 13)
                           for label, _ in options)
        height = illustration_height + 8 + label_height

        def draw(x, y, width):
            for index, (label, draw_illustration) in enumerate(options):
                column_x = x + index * (column_width + column_gap)
                draw_illustration(self.canvas, column_x, y - illustration_height,
                                  column_width, illustration_height)
                label_top = y - illustration_height - 8
                self._toggle(False, group_name, f"opt{index}", column_x, label_top - 12, tooltip=label)
                self.draw_wrapped(label, column_x + 17, label_top + 1.5, column_width - 17,
                                  "Sans", 9.5, leading=13)

        self.question(number, text, height, draw, hint)

    # ---- Spezialblöcke: Farben und Schriften -------------------------------

    def ask_color_theme(self, number, text, hint=None):
        """Farbwelten als Karten mit Farbfeldern, Verlauf und Mini-Vorschau."""
        group_name = self.unique_name(f"frage_{number}")
        card_height = 104
        card_gap = 10

        # Erste Karte zusammen mit der Frage platzieren, restliche einzeln umbrechen.
        def draw_first(x, y, width):
            self._draw_theme_card(group_name, 0, COLOR_THEMES[0], x, y, width, card_height)

        self.question(number, text, card_height, draw_first, hint)
        self.cursor_y += 16 - card_gap
        for index, theme in enumerate(COLOR_THEMES[1:], start=1):
            self.ensure_space(card_height + card_gap)
            self._draw_theme_card(group_name, index, theme, MARGIN_X + 30, self.cursor_y,
                                  CONTENT_WIDTH - 30, card_height)
            self.cursor_y -= card_height + card_gap

        other_height = 22
        self.ensure_space(other_height + 16)
        x = MARGIN_X + 30
        self._toggle(False, group_name, "eigene", x, self.cursor_y - 12, tooltip="Eigene Farben")
        label = "Eigene Farben / Firmenfarben:"
        self.canvas.setFont("Sans", 9.5)
        self.canvas.setFillColor(COLOR_TEXT)
        self.canvas.drawString(x + 17, self.cursor_y - 10.5, label)
        field_x = x + 17 + pdfmetrics.stringWidth(label, "Sans", 9.5) + 6
        self._text_field(f"{group_name}_eigene_text", field_x, self.cursor_y - 15,
                         MARGIN_X + CONTENT_WIDTH - field_x, 18, tooltip=label)
        self.cursor_y -= other_height + 16

    def _draw_theme_card(self, group_name, index, theme, x, y_top, width, height):
        c = self.canvas
        c.setFillColor(COLOR_CARD)
        c.setStrokeColor(COLOR_LINE)
        c.setLineWidth(0.6)
        c.roundRect(x, y_top - height, width, height, 6, stroke=1, fill=1)

        # Auswahl, Name, Beschreibung
        self._toggle(False, group_name, f"opt{index}", x + 10, y_top - 24, tooltip=theme["name"])
        c.setFont("Sans-Bold", 10)
        c.setFillColor(COLOR_TEXT)
        c.drawString(x + 27, y_top - 22, theme["name"])
        self.draw_wrapped(theme["description"], x + 27, y_top - 30, 130, "Sans", 8.2,
                          leading=11, color=COLOR_MUTED)

        # Farbfelder mit Hex-Werten
        swatch_x = x + 168
        swatch_size = 30
        swatch_step = 34
        swatch_top = y_top - 14
        for swatch_index, hex_value in enumerate(theme["swatches"]):
            sx = swatch_x + swatch_index * swatch_step
            c.setFillColor(HexColor(hex_value))
            c.setStrokeColor(COLOR_LINE)
            c.roundRect(sx, swatch_top - swatch_size, swatch_size, swatch_size, 4, stroke=1, fill=1)
            c.setFont("Sans", 6)
            c.setFillColor(COLOR_MUTED)
            c.drawCentredString(sx + swatch_size / 2, swatch_top - swatch_size - 9, hex_value.upper())

        # Farbverlauf über alle Töne
        gradient_width = swatch_step * 4 + swatch_size
        gradient_y = y_top - height + 14
        c.saveState()
        path = c.beginPath()
        path.roundRect(swatch_x, gradient_y, gradient_width, 22, 5)
        c.clipPath(path, stroke=0, fill=0)
        c.linearGradient(swatch_x, gradient_y, swatch_x + gradient_width, gradient_y,
                         [HexColor(h) for h in theme["swatches"]], extend=False)
        c.restoreState()
        c.setStrokeColor(COLOR_LINE)
        c.roundRect(swatch_x, gradient_y, gradient_width, 22, 5, stroke=1, fill=0)

        self._draw_theme_preview(theme, x + width - 128, y_top - height + 10, 118, height - 20)

    def _draw_theme_preview(self, theme, x, y, width, height):
        """Stark vereinfachte Website-Vorschau in den Farben des Themas."""
        c = self.canvas
        c.saveState()
        frame = c.beginPath()
        frame.roundRect(x, y, width, height, 4)
        c.clipPath(frame, stroke=0, fill=0)
        c.setFillColor(HexColor(theme["background"]))
        c.rect(x, y, width, height, stroke=0, fill=1)

        header_height = 13
        c.setFillColor(HexColor(theme["header"]))
        c.rect(x, y + height - header_height, width, header_height, stroke=0, fill=1)
        header_is_light = theme["header"] in ("#f3f5f0",)
        nav_color = HexColor(theme["heading"]) if header_is_light else HexColor("#ffffff")
        c.setFillColor(nav_color)
        c.setFont("Sans-Bold", 5.5)
        c.drawString(x + 6, y + height - 9, "WALDSERVICE")
        for nav_index in range(3):
            c.roundRect(x + width - 50 + nav_index * 15, y + height - 7.5, 11, 2, 1, stroke=0, fill=1)

        c.setFillColor(HexColor(theme["heading"]))
        c.setFont("Sans-Bold", 9)
        c.drawString(x + 6, y + height - 28, "Baumfällung &")
        c.drawString(x + 6, y + height - 38, "Waldarbeiten")

        c.setFillColor(HexColor(theme["text"]))
        for line_index, line_width in enumerate((0.82, 0.7, 0.76)):
            c.roundRect(x + 6, y + height - 47 - line_index * 5.5, (width - 12) * line_width, 2.2, 1,
                        stroke=0, fill=1)

        c.setFillColor(HexColor(theme["accent"]))
        c.roundRect(x + 6, y + 6, 46, 12, 3, stroke=0, fill=1)
        c.setFillColor(HexColor(theme["accent_text"]))
        c.setFont("Sans-Bold", 5.5)
        c.drawCentredString(x + 29, y + 10, "Jetzt anrufen")
        c.restoreState()
        c.setStrokeColor(COLOR_LINE)
        c.setLineWidth(0.6)
        c.roundRect(x, y, width, height, 4, stroke=1, fill=0)

    def ask_font_style(self, number, text, hint=None):
        """Schriftstile als Karten mit echter Schriftprobe."""
        group_name = self.unique_name(f"frage_{number}")
        card_height = 66
        card_gap = 8
        total_height = len(FONT_STYLES) * (card_height + card_gap) - card_gap

        def draw(x, y, width):
            c = self.canvas
            for index, (label, heading_font, body_font, uppercase, description) in enumerate(FONT_STYLES):
                top = y - index * (card_height + card_gap)
                c.setFillColor(COLOR_CARD)
                c.setStrokeColor(COLOR_LINE)
                c.setLineWidth(0.6)
                c.roundRect(x, top - card_height, width, card_height, 6, stroke=1, fill=1)
                self._toggle(False, group_name, f"opt{index}", x + 10, top - 24, tooltip=label)
                c.setFont("Sans-Bold", 10)
                c.setFillColor(COLOR_TEXT)
                c.drawString(x + 27, top - 22, label)
                self.draw_wrapped(description, x + 27, top - 28, 140, "Sans", 8.2, leading=11,
                                  color=COLOR_MUTED)

                sample_x = x + 185
                headline = "Baumfällung & Waldarbeiten"
                c.setFillColor(COLOR_TEXT)
                c.setFont(heading_font, 15 if not uppercase else 13.5)
                c.drawString(sample_x, top - 27, headline.upper() if uppercase else headline)
                self.draw_wrapped(
                    "Wir fällen Bäume sicher und sauber – auch an schwierigen Stellen "
                    "nahe Haus und Garten.", sample_x, top - 34, width - 195, body_font, 9,
                    leading=12, color=COLOR_MUTED)

        self.question(number, text, total_height, draw, hint)


# --------------------------------------------------------------------------
# Skizzen für Layout-Fragen
# --------------------------------------------------------------------------

SKETCH_FRAME = HexColor("#c9d0cb")
SKETCH_BLOCK = HexColor("#dfe4e0")
SKETCH_DARK = HexColor("#9aa59d")
SKETCH_IMAGE = HexColor("#b8c7bc")


def _sketch_frame(c, x, y, width, height):
    c.setFillColor(white)
    c.setStrokeColor(SKETCH_FRAME)
    c.setLineWidth(0.8)
    c.roundRect(x, y, width, height, 4, stroke=1, fill=1)
    c.setFillColor(SKETCH_DARK)
    c.rect(x + 1, y + height - 8, width - 2, 7, stroke=0, fill=1)


def sketch_onepager(c, x, y, width, height):
    """Eine lange Seite mit mehreren Abschnitten untereinander."""
    page_width = min(width, 54)
    px = x + (width - page_width) / 2
    _sketch_frame(c, px, y, page_width, height)
    c.setFillColor(SKETCH_IMAGE)
    c.rect(px + 4, y + height - 24, page_width - 8, 13, stroke=0, fill=1)
    c.setFillColor(SKETCH_BLOCK)
    for block_index in range(4):
        c.rect(px + 4, y + height - 36 - block_index * 9, page_width - 8, 6, stroke=0, fill=1)
    c.setStrokeColor(SKETCH_DARK)
    c.setLineWidth(0.8)
    c.line(px + page_width + 5, y + height - 12, px + page_width + 5, y + 6)
    c.line(px + page_width + 3, y + 9, px + page_width + 5, y + 6)
    c.line(px + page_width + 7, y + 9, px + page_width + 5, y + 6)


def sketch_multipage(c, x, y, width, height):
    """Startseite mit Verweisen auf Unterseiten."""
    page_width, page_height = 34, 40
    main_x = x + (width - page_width) / 2
    _sketch_frame(c, main_x, y + height - page_height, page_width, page_height)
    c.setFillColor(SKETCH_BLOCK)
    c.rect(main_x + 4, y + height - 28, page_width - 8, 10, stroke=0, fill=1)
    sub_width, sub_height = 24, 22
    sub_xs = [x + (width - 3 * sub_width - 2 * 8) / 2 + i * (sub_width + 8) for i in range(3)]
    c.setStrokeColor(SKETCH_DARK)
    for sub_x in sub_xs:
        c.line(main_x + page_width / 2, y + height - page_height, sub_x + sub_width / 2, y + sub_height)
    for sub_x in sub_xs:
        _sketch_frame(c, sub_x, y, sub_width, sub_height)


def sketch_undecided(c, x, y, width, height):
    """Fragezeichen für „Empfehlung gewünscht“."""
    c.setFillColor(SKETCH_BLOCK)
    c.circle(x + width / 2, y + height / 2, 24, stroke=0, fill=1)
    c.setFillColor(SKETCH_DARK)
    c.setFont("Sans-Bold", 28)
    c.drawCentredString(x + width / 2, y + height / 2 - 10, "?")


def sketch_hero_fullwidth(c, x, y, width, height):
    """Großes Foto über die ganze Breite mit Text darauf."""
    _sketch_frame(c, x, y, width, height)
    c.setFillColor(SKETCH_IMAGE)
    c.rect(x + 1, y + 1, width - 2, height - 10, stroke=0, fill=1)
    c.setFillColor(white)
    c.rect(x + 10, y + height / 2, width * 0.5, 6, stroke=0, fill=1)
    c.rect(x + 10, y + height / 2 - 9, width * 0.35, 4, stroke=0, fill=1)


def sketch_hero_split(c, x, y, width, height):
    """Text links, Foto rechts."""
    _sketch_frame(c, x, y, width, height)
    c.setFillColor(SKETCH_DARK)
    c.rect(x + 8, y + height / 2 + 2, width * 0.36, 6, stroke=0, fill=1)
    c.setFillColor(SKETCH_BLOCK)
    for line_index in range(3):
        c.rect(x + 8, y + height / 2 - 6 - line_index * 6, width * 0.32, 3, stroke=0, fill=1)
    c.setFillColor(SKETCH_IMAGE)
    c.rect(x + width * 0.52, y + 7, width * 0.42, height - 22, stroke=0, fill=1)


def sketch_hero_plain(c, x, y, width, height):
    """Schlichter Einstieg nur mit Text."""
    _sketch_frame(c, x, y, width, height)
    c.setFillColor(SKETCH_DARK)
    c.rect(x + width * 0.2, y + height / 2 + 2, width * 0.6, 6, stroke=0, fill=1)
    c.setFillColor(SKETCH_BLOCK)
    c.rect(x + width * 0.28, y + height / 2 - 7, width * 0.44, 3.5, stroke=0, fill=1)
    c.rect(x + width * 0.32, y + height / 2 - 14, width * 0.36, 3.5, stroke=0, fill=1)


# --------------------------------------------------------------------------
# Fragenkatalog
# --------------------------------------------------------------------------

def build_cover(builder):
    c = builder.canvas
    c.setFillColor(COLOR_ACCENT)
    c.rect(0, PAGE_HEIGHT - 150, PAGE_WIDTH, 150, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Sans-Bold", 26)
    c.drawString(MARGIN_X, PAGE_HEIGHT - 85, "Fragenkatalog Website")
    c.setFont("Sans", 12)
    c.drawString(MARGIN_X, PAGE_HEIGHT - 108, "Waldservice · Inhalte, Aufbau und Design")
    builder.cursor_y = PAGE_HEIGHT - 190

    builder.paragraph(
        "Mit diesem Fragebogen sammeln wir alles, was für die neue Website wichtig ist: "
        "deine Firma, deine Leistungen, was auf die Seite soll und wie sie aussehen soll. "
        "Die Antworten sind die Grundlage für den ersten Entwurf.", size=10.5, space_after=14)

    c.setFont("Sans-Bold", 11)
    c.setFillColor(COLOR_TEXT)
    c.drawString(MARGIN_X, builder.cursor_y - 11, "So funktioniert’s")
    builder.cursor_y -= 20
    steps = [
        "PDF in einem Programm öffnen, das Formulare kann, z. B. Firefox, Adobe Acrobat Reader "
        "oder die Vorschau auf dem Mac.",
        "Kästchen anklicken und Textfelder ausfüllen. Bei Kreisen ist eine Antwort möglich, "
        "bei eckigen Kästchen mehrere.",
        "Speichern und per E-Mail zurückschicken.",
        "Nicht alles muss beantwortet werden. Wenn du unsicher bist, einfach frei lassen – "
        "das klären wir dann im Gespräch.",
    ]
    for step_index, step in enumerate(steps, start=1):
        c.setFont("Sans-Bold", 10)
        c.setFillColor(COLOR_ACCENT)
        c.drawString(MARGIN_X, builder.cursor_y - 10, f"{step_index}.")
        height = builder.draw_wrapped(step, MARGIN_X + 18, builder.cursor_y, CONTENT_WIDTH - 18, size=10)
        builder.cursor_y -= height + 5

    builder.cursor_y -= 16
    legend_y = builder.cursor_y
    c.setStrokeColor(COLOR_FIELD_BORDER)
    c.setFillColor(white)
    c.setLineWidth(0.8)
    c.circle(MARGIN_X + 5.5, legend_y - 6.5, 5.5, stroke=1, fill=1)
    c.rect(MARGIN_X + 150, legend_y - 12, 11, 11, stroke=1, fill=1)
    c.setFont("Sans", 9.5)
    c.setFillColor(COLOR_TEXT)
    c.drawString(MARGIN_X + 17, legend_y - 10.5, "Kreis = eine Antwort")
    c.drawString(MARGIN_X + 167, legend_y - 10.5, "Kästchen = mehrere Antworten möglich")
    builder.cursor_y -= 40

    builder.ask_fields("", "Ausgefüllt von", [("Name", 1), ("Datum", 1)], label_width=60)


def build_questions(builder):
    """Alle Abschnitte und Fragen des Katalogs."""
    builder.section("1", "Firma und Kontakt",
                    "Diese Angaben erscheinen auf der Website (Kontakt, Impressum).")
    builder.ask_text("1.1", "Wie soll der Firmenname auf der Website stehen?",
                     hint="Genau so geschrieben, wie er erscheinen soll – z. B. auch mit Zusatz wie „Waldservice“.")
    builder.ask_text("1.2", "Gibt es einen kurzen Slogan oder eine Unterzeile?",
                     hint="Optional, z. B. eine Zeile, die beschreibt, wofür die Firma steht.")
    builder.ask_choice("1.3", "Rechtsform", ["Einzelunternehmen", "GbR", "GmbH / UG"],
                       columns=3, other_label="Andere")
    builder.ask_fields("1.4", "Kontaktdaten", [
        ("Inhaber / Ansprechpartner", 1),
        ("Straße, Hausnummer", 1),
        ("PLZ, Ort", 1),
        ("Telefon (Festnetz)", 1),
        ("Mobil", 1),
        ("E-Mail", 1),
    ])
    builder.ask_choice("1.5", "Welche Kontaktwege sollen auf der Website angeboten werden?",
                       ["Telefon (direkt anrufen per Klick)", "E-Mail (öffnet das Mailprogramm)"],
                       multi=True, columns=2,
                       hint="Ein Kontaktformular ist bewusst nicht vorgesehen – so braucht die Seite "
                            "keinen Cookie-Banner und keine zusätzliche Technik.")
    builder.ask_choice("1.6", "Soll die Adresse außerhalb des Impressums sichtbar sein?",
                       ["Ja, vollständig", "Nur der Ort", "Nein, nur im Impressum"], columns=3,
                       hint="Im Impressum ist die vollständige Anschrift gesetzlich Pflicht.")
    builder.ask_text("1.7", "Wann bist du erreichbar?", lines=2,
                     hint="z. B. Mo–Fr 7–18 Uhr, Sa nach Absprache")
    builder.ask_text("1.8", "Gibt es schon eine Wunsch-Domain (Internetadresse)?",
                     hint="z. B. name-waldservice.de – gern auch mehrere Varianten, falls eine vergeben ist.")

    builder.section("2", "Leistungen und Zielgruppe")
    builder.ask_choice("2.1", "Welche Leistungen bietest du an?", [
        "Baumfällung", "Problem- / Risikofällung (nahe Gebäuden)", "Seilklettertechnik",
        "Baumpflege / Kronenschnitt", "Wurzelstock fräsen", "Sturmschaden-Beseitigung",
        "Durchforstung / Holzeinschlag", "Holzrücken", "Brennholz-Verkauf", "Heckenschnitt",
        "Häckseln / Grünschnitt-Entsorgung", "Rodung / Grundstücksräumung",
    ], multi=True, columns=2, other_label="Weitere")
    builder.ask_text("2.2", "Welche 1–3 Leistungen sind am wichtigsten und sollen besonders hervorstechen?",
                     lines=2)
    builder.ask_choice("2.3", "Wer sind deine Kunden hauptsächlich?", [
        "Privatkunden (Haus und Garten)", "Waldbesitzer", "Hausverwaltungen / Gewerbe",
        "Kommunen / öffentliche Hand", "Landwirte",
    ], multi=True, columns=2, other_label="Andere")
    builder.ask_text("2.4", "In welchem Gebiet bist du unterwegs?",
                     hint="z. B. Orte, Landkreise oder ein Umkreis wie „30 km um …“", lines=2)
    builder.ask_choice("2.5", "Gibt es einen Notdienst, z. B. bei Sturmschäden?",
                       ["Ja, rund um die Uhr", "Ja, nach Absprache", "Nein"], columns=3)
    builder.ask_choice("2.6", "Welche Qualifikationen oder Nachweise sollen genannt werden?", [
        "Motorsägen-Lehrgang (z. B. AS Baum I / II)", "Seilklettertechnik (SKT-A / SKT-B)",
        "Fachagrarwirt Baumpflege", "European Tree Worker (ETW)", "Betriebshaftpflicht-Versicherung",
        "Forstwirt / forstliche Ausbildung",
    ], multi=True, columns=2, other_label="Weitere")
    builder.ask_text("2.7", "Gibt es besondere Maschinen oder Ausrüstung, die erwähnt werden sollen?",
                     lines=2, hint="z. B. Hebebühne, Forstschlepper, Seilwinde, Stubbenfräse, Häcksler")
    builder.ask_choice("2.8", "Sollen Preise auf der Website stehen?", [
        "Nein, nur „Angebot auf Anfrage“", "Ja, als „ab“-Preise", "Nur für Brennholz o. Ä.",
        "Hinweis auf kostenlose Besichtigung / Angebot",
    ], columns=2)

    builder.section("3", "Aufbau und Inhalte")
    builder.ask_visual_choice("3.1", "Wie soll die Website aufgebaut sein?", [
        ("Eine Seite zum Durchscrollen", sketch_onepager),
        ("Startseite mit Unterseiten", sketch_multipage),
        ("Weiß nicht – Empfehlung gewünscht", sketch_undecided),
    ], hint="Eine einzelne Seite ist übersichtlich und reicht oft für kleine Betriebe. "
            "Unterseiten lohnen sich bei vielen Leistungen oder viel Text.")
    builder.ask_choice("3.2", "Welche Bereiche soll die Website haben?", [
        "Startbereich mit großem Bild", "Leistungen", "Über uns / Team",
        "Ablauf (von der Anfrage bis zur Arbeit)", "Bildergalerie / Referenzen",
        "Kundenstimmen", "Einsatzgebiet", "Qualifikationen / Zertifikate", "Häufige Fragen (FAQ)",
        "Kontakt",
    ], multi=True, columns=2, other_label="Weitere")
    builder.ask_text("3.3", "Was sollen Besucher über dich und die Firma erfahren?", lines=4,
                     hint="z. B. seit wann es die Firma gibt, wie viele Leute mitarbeiten, was dir wichtig ist.")
    builder.ask_choice("3.4", "Wie sollen Besucher angesprochen werden?",
                       ["Mit „Sie“", "Mit „du“", "Egal"], columns=3)
    builder.ask_choice("3.5", "Wer schreibt die Texte?", [
        "Ich schreibe sie selbst", "Ich liefere Stichpunkte, die ausformuliert werden",
        "Gemeinsam im Gespräch",
    ], columns=1)
    builder.ask_choice("3.6", "Was sollen Besucher am Ende vor allem tun?", [
        "Anrufen", "E-Mail schreiben", "Sich erst einmal informieren",
    ], columns=3)
    builder.ask_choice("3.7", "Gibt es Kundenstimmen, die verwendet werden dürfen?", [
        "Ja, mit Einverständnis der Kunden", "Nein", "Später sammeln",
    ], columns=3)

    builder.section("4", "Logo und Bilder")
    builder.ask_choice("4.1", "Gibt es ein Logo?", [
        "Ja, als Datei (z. B. SVG, PDF, PNG)", "Ja, aber nur auf Fahrzeug / Visitenkarte",
        "Nein, der Firmenname als Schriftzug reicht", "Nein, eins soll noch entstehen",
    ], columns=2)
    builder.ask_choice("4.2", "Gibt es bereits Firmenfarben (z. B. auf Fahrzeugen, Kleidung, Visitenkarten)?",
                       ["Nein"], columns=1, other_label="Ja, und zwar")
    builder.ask_choice("4.3", "Gibt es eigene Fotos von Einsätzen, Team oder Maschinen?", [
        "Ja, viele", "Ein paar", "Nein, aber ich kann welche machen", "Nein",
    ], columns=2, hint="Eigene Fotos wirken deutlich glaubwürdiger als Stockfotos. "
                       "Bei Personen auf Fotos wird deren Einverständnis gebraucht.")
    builder.ask_choice("4.4", "Sind gekaufte Stockfotos in Ordnung, wo eigene fehlen?",
                       ["Ja", "Nur zur Not", "Nein"], columns=3)

    builder.section("5", "Design", "Die Beispiele sind nur zur Orientierung – Feinheiten werden "
                                   "später gemeinsam abgestimmt.", start_new_page=True)
    builder.ask_color_theme("5.1", "Welche Farbwelt gefällt dir am besten?",
                            hint="Links die Farbtöne mit Farbcode, darunter als Verlauf, rechts eine "
                                 "stark vereinfachte Vorschau, wie eine Seite damit wirken könnte.")
    builder.ask_choice("5.2", "Wie soll die Website wirken? (bis zu 3)", [
        "Bodenständig / handwerklich", "Modern / sachlich", "Naturverbunden",
        "Kraftvoll / robust", "Hochwertig / edel", "Freundlich / nahbar",
    ], multi=True, columns=3)
    builder.ask_font_style("5.3", "Welcher Schriftstil passt am besten?")
    builder.ask_visual_choice("5.4", "Wie soll der Startbereich aussehen?", [
        ("Großes Foto über die ganze Breite", sketch_hero_fullwidth),
        ("Text und Foto nebeneinander", sketch_hero_split),
        ("Schlicht, ohne großes Foto", sketch_hero_plain),
    ], illustration_height=64)
    builder.ask_text("5.5", "Gibt es Websites, die dir gefallen? Was genau gefällt dir daran?", lines=4,
                     hint="Gern auch aus anderen Branchen – Adressen einfach hineinkopieren.")
    builder.ask_text("5.6", "Gibt es etwas, das auf keinen Fall auf die Website soll?", lines=3)

    builder.section("6", "Rechtliches und Organisatorisches",
                    "Impressum und Datenschutzerklärung sind Pflicht. Die Texte werden nicht selbst "
                    "formuliert – sie kommen z. B. von einem Generator, Steuerberater oder Anwalt.")
    builder.ask_fields("6.1", "Angaben für das Impressum", [
        ("Vertretungsberechtigte Person(en)", 1),
        ("Handelsregister + Nummer", 1),
        ("USt-IdNr.", 1),
    ], label_width=180, hint="Nur ausfüllen, was zutrifft. Registereintrag und USt-IdNr. sind nicht "
                             "bei jeder Firma vorhanden.")
    builder.ask_choice("6.2", "Wie entsteht die Datenschutzerklärung?", [
        "Ich erstelle sie mit einem Generator", "Steuerberater / Anwalt liefert sie",
        "Ich brauche Hilfe bei der Wahl einer Lösung",
    ], columns=1)
    builder.ask_fields("6.3", "Gibt es Profile, auf die verlinkt werden soll?", [
        ("Google-Unternehmensprofil", 1), ("Instagram", 1), ("Facebook", 1), ("Andere", 1),
    ], label_width=170, hint="Es wird nur ein einfacher Link gesetzt – keine eingebetteten Inhalte, "
                             "damit die Seite ohne Cookie-Banner auskommt.")
    builder.ask_choice("6.4", "Wie oft werden sich Inhalte voraussichtlich ändern?", [
        "Selten (1–2× im Jahr)", "Gelegentlich (z. B. neue Bilder)", "Oft (z. B. Preise, Aktuelles)",
    ], columns=3)
    builder.ask_text("6.5", "Bis wann soll die Website online sein?")
    builder.ask_text("6.6", "Sonstige Wünsche, Ideen oder Fragen", lines=6)
    builder.cursor_y -= 10
    builder.paragraph("Danke fürs Ausfüllen! Bitte das PDF speichern und per E-Mail zurückschicken.",
                      size=10.5, font="Sans-Semibold", color=COLOR_ACCENT)


def main():
    output_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("fragenkatalog.pdf")
    register_fonts()
    builder = QuestionnaireBuilder(output_path)
    build_cover(builder)
    builder.new_page()
    build_questions(builder)
    builder.save()
    print(f"Geschrieben: {output_path}")


if __name__ == "__main__":
    main()
