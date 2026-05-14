from io import BytesIO

from django.http import HttpResponse
from django.template import loader
from django.utils.html import strip_tags
from wkhtmltopdf import render_to_temporary_file, wkhtmltopdf


def _first_available_docx_table_style():
    """Pick a built-in Word table style that exists in this Word/locale build."""
    from docx import Document

    doc = Document()
    table = doc.add_table(1, 1)
    for name in (
        'Table Grid',
        'Light Grid Accent 1',
        'Medium Shading 1 Accent 1',
        'Plain Table 1',
    ):
        try:
            table.style = name
            return name
        except KeyError:
            continue
    return None


def _polish_docx_document(document, title=None):
    """
    Apply page setup and typography after HTML conversion. Linked CSS in templates
    is ignored by htmldocx (head is skipped), so defaults are set here for Word.
    """
    from docx import Document as DocxDocument
    from docx.enum.text import WD_LINE_SPACING
    from docx.shared import Cm, Pt, RGBColor

    if not isinstance(document, DocxDocument):
        return

    brand_teal = RGBColor(0, 125, 140)

    for section in document.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(1.7)
        section.right_margin = Cm(1.7)

    normal = document.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for level in range(1, 4):
        try:
            heading = document.styles[f'Heading {level}']
            heading.font.color.rgb = brand_teal
            heading.font.name = 'Calibri'
        except KeyError:
            continue

    if title:
        plain = strip_tags(str(title)).strip()
        if plain:
            document.core_properties.title = plain[:255]


def html_to_pdf(template, context=None):
    if context is None:
        context = {}

    template_obj = loader.get_template(template)
    temp_file = render_to_temporary_file(template_obj, context=context, dir="temp")

    try:
        pdf_output = wkhtmltopdf(
            pages=[temp_file.name],
            page_size='A4',
            margin_top='0in',
            margin_right='0in',
            margin_bottom='0in',
            margin_left='0in',
        )
    except Exception:
        pdf_output = None
    finally:
        temp_file.close()

    if pdf_output:
        response = HttpResponse(pdf_output, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename=' + context['filename'] + '.pdf'
        return response
    return None


def html_to_docx(template, context=None):
    if context is None:
        context = {}

    html = loader.render_to_string(template, context)
    try:
        from htmldocx import HtmlToDocx

        parser = HtmlToDocx()
        table_style = _first_available_docx_table_style()
        if table_style:
            parser.table_style = table_style

        try:
            document = parser.parse_html_string(html)
        except ValueError as exc:
            if table_style and 'Unable to apply style' in str(exc):
                parser = HtmlToDocx()
                document = parser.parse_html_string(html)
            else:
                raise

        doc_title = context.get('docx_document_title')
        if doc_title is None and context.get('trip') is not None:
            trip = context['trip']
            doc_title = getattr(trip, 'title_en', None) or getattr(trip, 'title_ar', None)
        if doc_title is None and context.get('reservation') is not None:
            r = context['reservation']
            doc_title = 'Ticket — {} {} / {}'.format(
                r.first_name,
                r.last_name,
                getattr(r.group.flight_departure, 'code', ''),
            )
        if doc_title is None and context.get('reservations') is not None:
            reservations = context['reservations']
            try:
                seq = list(reservations[:1]) if hasattr(reservations, '__getitem__') else list(reservations)[:1]
                if seq:
                    g = seq[0].group
                    doc_title = 'Group ticket — {} / {}'.format(
                        g.reservation_name() if hasattr(g, 'reservation_name') else '',
                        getattr(g.flight_departure, 'code', ''),
                    )
            except (TypeError, IndexError, AttributeError):
                pass
        _polish_docx_document(document, title=doc_title)

        buf = BytesIO()
        document.save(buf)
        data = buf.getvalue()
    except Exception:
        data = None

    if data:
        response = HttpResponse(
            data,
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        )
        filename = context.get('filename', 'export')
        response['Content-Disposition'] = 'attachment; filename="' + filename + '.docx"'
        return response
    return None
