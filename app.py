from flask import Flask, request, send_file
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

def draw_multiline_text(c, text, x, y, max_width, line_height=14):
    lines = simpleSplit(text, 'Helvetica', 10, max_width)
    for line in lines:
        c.drawString(x, y, line)
        y -= line_height
    return y

def generate_form_q_pdf(emp_data):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    est_name = emp_data.get('establishmentName', '')
    emp_name_and_addr = emp_data.get('employerName', '')

    y = height - 110
    x_label = 30 * mm
    x_value = 80 * mm
    max_width = 100 * mm
    line_height = 14

    c.setFont("Times-Bold", 18)
    c.drawCentredString(width / 2, height - 40, "FORM Q")
    c.setFont("Times-Roman", 12)
    c.drawCentredString(width / 2, height - 60, "[ See Rule 24(9A) ]")
    c.setFont("Times-Bold", 14)
    c.drawCentredString(width / 2, height - 80, "APPOINTMENT ORDER")

    c.setFont("Times-Bold", 12)
    c.drawString(x_label, y, "1. Name & Address of the Establishment:")
    c.setFont("Times-Roman", 10)
    y = draw_multiline_text(c, est_name, x_value, y, max_width) - line_height

    c.setFont("Times-Bold", 12)
    c.drawString(x_label, y, "2. Name & Address of the Employer:")
    c.setFont("Times-Roman", 10)
    y = draw_multiline_text(c, emp_name_and_addr, x_value, y, max_width) - line_height

    details = [
        ("3. Name of the Employee:", emp_data.get("name", "")),
        ("4. His/Her Postal Address:", emp_data.get("address", "")),
        ("5. His/Her Permanent Address:", emp_data.get("permanentAddress", "")),
        ("6. Father/Husband Name:", emp_data.get("fatherName", "")),
        ("7. Date of Birth:", emp_data.get("dob", "")),
        ("8. Date of entry into employment:", emp_data.get("doj", "")),
        ("9. Designation:", emp_data.get("designation", "")),
        ("10. Nature of work entrusted to him/her:", emp_data.get("natureOfWork", "")),
        ("11. Serial number in Register of Employment:", emp_data.get("serialNumber", ""))
    ]

    c.setFont("Times-Bold", 12)
    for label, value in details:
        if '\n' in value or len(value) * 6 > max_width:
            c.drawString(x_label, y, label)
            c.setFont("Times-Roman", 10)
            y = draw_multiline_text(c, value, x_value, y, max_width) - line_height
            c.setFont("Times-Bold", 12)
        else:
            c.drawString(x_label, y, label)
            c.setFont("Times-Roman", 10)
            c.drawString(x_value, y, value)
            c.setFont("Times-Bold", 12)
            y -= line_height

    c.drawString(x_label, y, "12. Rates of wages payable to him/her:")
    y -= line_height

    c.setFont("Times-Roman", 10)
    basic = emp_data.get('basicWage', 0)
    vda = emp_data.get('vda', 0)
    other = emp_data.get('other', 0)
    total = basic + vda + other

    c.drawString(x_label + 20, y, f"Basic: ₹ {basic:.2f}")
    c.drawString(x_label + 100 * mm, y, f"VDA: ₹ {vda:.2f}")
    y -= line_height
    c.drawString(x_label + 20, y, f"Other allowances if any: ₹ {other:.2f}")
    y -= line_height
    c.drawString(x_label + 20, y, f"Total: ₹ {total:.2f}")
    y -= 2 * line_height

    c.setFont("Times-Roman", 12)
    c.drawString(x_label, y, "Place: _______________________")
    c.drawString(x_label + 100 * mm, y, "Date: _______________________")

    y -= 2 * line_height
    c.drawString(x_label, y, "Signature of Employer")
    c.drawString(x_label + 100 * mm, y, "Acknowledgement by Employee")

    y -= line_height
    c.setFont("Times-Italic", 10)
    c.drawString(x_label, y, "Seal of the Establishment")

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

from flask import jsonify, send_file
@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    emp_data = request.json
    pdf_buffer = generate_form_q_pdf(emp_data)
    filename = f"FormQ_{emp_data.get('name','Employee').replace(' ', '')}.pdf"
    return send_file(pdf_buffer, as_attachment=True, download_name=filename, mimetype='application/pdf')

if __name__ == "__main__":
    app.run(port=5000)
