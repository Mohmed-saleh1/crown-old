from django.http import HttpResponse
from django.template import loader
from wkhtmltopdf import render_to_temporary_file, wkhtmltopdf


def html_to_pdf(template, context=None):
    if context is None:
        context = {}

    template = loader.get_template(template)
    temp_file = render_to_temporary_file(template, context=context, dir="temp")

    pdf_output = ''
    try:
        pdf_output = wkhtmltopdf(pages=[temp_file.name])
    finally:
        temp_file.close()

    if pdf_output:
        response = HttpResponse(pdf_output, content_type='application/pdf')
        response['Content-Disposition'] = "attachment; filename=" + context['filename'] + '.pdf'
        return response
    return None
