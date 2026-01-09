import os
from datetime import datetime
from flask import Flask, render_template, request, send_file, redirect, url_for, flash, jsonify
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
app.secret_key = 'iqac-secret'

UPLOAD_FOLDER = 'static/uploads'
PDF_FOLDER = 'static/pdfs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PDF_FOLDER, exist_ok=True)

def save_file(file_storage):
    if file_storage and file_storage.filename:
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = f"{ts}_{file_storage.filename}"
        path = os.path.join(UPLOAD_FOLDER, safe_name)
        file_storage.save(path)
        return safe_name
    return ''

def generate_event_pdf(event_name, event_type, event_date, venue, department,
                       speaker, attendance_image_names, photos, invitation, feedback):

    pdf_path = os.path.join(PDF_FOLDER, f"{event_name}_report.pdf")
    c = canvas.Canvas(pdf_path, pagesize=A4)
    width, height = A4
    y = height - 50

    def check_space(min_required):
        nonlocal y
        if y < min_required:
            c.showPage()
            y = height - 50

    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, y, f"Event Report: {event_name}")
    y -= 40

    # Event details
    c.setFont("Helvetica", 12)
    for line in [
        f"Event Type: {event_type}",
        f"Date: {event_date}",
        f"Venue: {venue}",
        f"Department: {department}",
        f"Speaker: {speaker}"
    ]:
        c.drawString(50, y, line)
        y -= 20

    # Attendance images
    if attendance_image_names:
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "Attendance Sheets:")
        y -= 30
        for i, img_name in enumerate(attendance_image_names):
            img_path = os.path.join(UPLOAD_FOLDER, img_name)
            if os.path.exists(img_path):
                check_space(250)
                c.drawImage(img_path, 50, y - 200, width=400, height=200)
                y -= 220

    # Invitation
    if invitation:
        inv_path = os.path.join(UPLOAD_FOLDER, invitation)
        if os.path.exists(inv_path):
            c.setFont("Helvetica-Bold", 14)
            check_space(250)
            c.drawString(50, y, "Invitation:")
            y -= 25
            try:
                c.drawImage(inv_path, 50, y - 200, width=400, height=200)
                y -= 220
            except Exception:
                pass

    # Event photos
    if photos:
        photo_list = photos.split(",")
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "Event Photos:")
        y -= 30
        for photo in photo_list[:5]:
            photo_path = os.path.join(UPLOAD_FOLDER, photo)
            if os.path.exists(photo_path):
                try:
                    check_space(200)
                    c.drawImage(photo_path, 50, y - 150, width=200, height=150)
                    y -= 170
                except Exception:
                    continue

    # Feedback
    if feedback:
        check_space(100)
        c.setFont("Helvetica-Oblique", 12)
        c.drawString(50, y, f"Feedback: {feedback}")
        y -= 40

    c.save()
    return pdf_path

@app.route('/')
def home():
    return redirect(url_for('event_form'))

@app.route('/event_form', methods=['GET', 'POST'])
def event_form():
    if request.method == 'POST':
        event_name = request.form.get('event_name') or 'Untitled'
        event_type = request.form.get('event_type') or ''
        event_date = request.form.get('event_date') or ''
        venue = request.form.get('venue') or ''
        department = request.form.get('department') or ''
        speaker = request.form.get('speaker') or ''
        feedback = request.form.get('feedback') or ''

        # Attendance images
        attendance_files = request.files.getlist('attendance_images')
        attendance_image_names = []
        for file in attendance_files:
            if file and file.filename:
                attendance_image_names.append(save_file(file))

        # Invitation
        invitation = save_file(request.files.get('invitation'))

        # Photos
        photo_files = request.files.getlist('photos')
        photo_names = []
        for photo in photo_files[:5]:
            if photo and photo.filename:
                photo_names.append(save_file(photo))
        photos = ','.join(photo_names)

        # Generate PDF
        pdf_path = generate_event_pdf(
            event_name, event_type, event_date, venue, department, speaker,
            attendance_image_names, photos, invitation, feedback
        )

        flash('Report generated successfully.')
        return send_file(pdf_path, as_attachment=True, download_name=os.path.basename(pdf_path))

    return render_template('event_form.html')

@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')

@app.route('/chatbot_api', methods=['POST'])
def chatbot_api():
    user_message = request.json.get("message", "")
    bot_reply = f"You said: {user_message}. (Demo reply)"
    return jsonify({"reply": bot_reply})

if __name__ == '__main__':
    app.run(debug=True)