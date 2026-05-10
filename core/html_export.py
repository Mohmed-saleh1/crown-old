from io import BytesIO

from django.http import HttpResponse
from django.template import loader
from wkhtmltopdf import render_to_temporary_file, wkhtmltopdf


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
        document = parser.parse_html_string(html)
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
