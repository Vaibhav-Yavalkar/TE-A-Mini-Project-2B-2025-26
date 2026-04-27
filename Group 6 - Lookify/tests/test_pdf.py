import os
import json
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# Mocking server's globals
BASE_DIR = os.getcwd() # Run from root
if not BASE_DIR.endswith('Frontend'):
    BASE_DIR = os.path.join(BASE_DIR, 'Frontend')

def generate_pdf_receipt(order):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('LookifyTitle', parent=styles['Heading1'], fontSize=28, fontName='Helvetica-Bold', textColor=colors.black, spaceAfter=20, alignment=1)
    section_header = ParagraphStyle('SectionHeader', parent=styles['Heading3'], fontSize=12, fontName='Helvetica-Bold', textColor=colors.black, spaceAfter=10, spaceBefore=20)
    
    elements.append(Paragraph("RECEIPT", title_style))
    elements.append(Paragraph(f"Order Number: {order['order_id']}", styles['Normal']))
    elements.append(Paragraph(f"Date: {datetime.now().strftime('%d %b %Y')}", styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    elements.append(Paragraph(f"Shipment 1 of 1", section_header))
    
    parent_dir = os.path.dirname(BASE_DIR)
    images_dir = os.path.join(parent_dir, 'fashion-dataset', 'images')
    
    data = []
    from reportlab.platypus import Image as RLImage
    
    subtotal = 0
    for item in order['items']:
        img_filename = os.path.basename(item.get('image', ''))
        img_path = os.path.join(images_dir, img_filename)
        img_obj = None
        if os.path.exists(img_path):
            try:
                img_obj = RLImage(img_path, width=1.2*inch, height=1.5*inch)
            except: pass
        if not img_obj:
            img_obj = "No Image"
            
        details = [
            Paragraph(f"<b>{item['name']}</b>", styles['Normal']),
            Paragraph(f"Size: {item.get('size', 'N/A')}", styles['Normal']),
            Paragraph(f"Qty: 1", styles['Normal']),
            Paragraph(f"<font color='red'>Rs. {item['price']}</font>", styles['Normal'])
        ]
        subtotal += int(item['price'])
        data.append([img_obj, details, f"Rs. {item['price']}"])
    
    table = Table(data, colWidths=[1.5*inch, 3*inch, 1.5*inch])
    table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 10),
    ]))
    elements.append(table)
    
    pay_data = [["Subtotal", f"Rs. {subtotal}"]]
    pay_table = Table(pay_data, colWidths=[4*inch, 1.5*inch])
    elements.append(pay_table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer

if __name__ == "__main__":
    order = {
        "order_id": "ORD-123",
        "items": [{"name": "Test Item", "price": 100, "size": "M", "image": "123.jpg"}],
        "total": 100,
        "address": "Test Address",
        "payment": "COD"
    }
    print("Generating PDF...")
    buf = generate_pdf_receipt(order)
    print(f"PDF Generated. Size: {len(buf.getvalue())}")
    with open("test_receipt.pdf", "wb") as f:
        f.write(buf.getvalue())
    print("PDF saved to test_receipt.pdf")
