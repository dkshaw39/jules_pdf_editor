from flask import Flask, request, send_file
from flask_cors import CORS
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
import io
import os

app = Flask(__name__)
CORS(app)

# Create an uploads folder if it doesn't exist
if not os.path.exists('uploads'):
    os.makedirs('uploads')

@app.route('/api/status')
def status():
    return {'status': 'ok'}

@app.route('/api/merge', methods=['POST'])
def merge_pdfs():
    if 'files' not in request.files:
        return 'No files uploaded', 400

    files = request.files.getlist('files')
    merger = PdfMerger()

    for file in files:
        merger.append(file)

    output_buffer = io.BytesIO()
    merger.write(output_buffer)
    merger.close()
    output_buffer.seek(0)

    return send_file(
        output_buffer,
        as_attachment=True,
        download_name='merged.pdf',
        mimetype='application/pdf'
    )

@app.route('/api/split', methods=['POST'])
def split_pdf():
    if 'file' not in request.files:
        return 'No file uploaded', 400
    if 'pages' not in request.form:
        return 'No page range specified', 400

    file = request.files['file']
    pages_str = request.form['pages']

    try:
        reader = PdfReader(file)
        writer = PdfWriter()

        # Parse page ranges: "1-3,5,7-9"
        page_ranges = (x.split('-') for x in pages_str.split(','))
        pages_to_extract = set()
        for r in page_ranges:
            if len(r) == 1:
                pages_to_extract.add(int(r[0]) - 1)
            elif len(r) == 2:
                pages_to_extract.update(range(int(r[0]) - 1, int(r[1])))

        for i in sorted(list(pages_to_extract)):
            if 0 <= i < len(reader.pages):
                writer.add_page(reader.pages[i])

        if not writer.pages:
            return 'Invalid page range or no pages selected', 400

        output_buffer = io.BytesIO()
        writer.write(output_buffer)
        output_buffer.seek(0)

        return send_file(
            output_buffer,
            as_attachment=True,
            download_name='split.pdf',
            mimetype='application/pdf'
        )
    except Exception as e:
        return str(e), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
