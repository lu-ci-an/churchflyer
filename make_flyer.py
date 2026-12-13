import qrcode
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen import canvas

# ------------------------------------------------------------------
# EDIT THESE
# ------------------------------------------------------------------
CHURCH_NAME = "Love Citizens Church"
FORM_LINK   = "https://forms.gle/your-form-id"   # your Google Form link
WHEN        = "[DAY] at [SERVICE TIME]"
WHERE       = "[CHURCH ADDRESS]"
CONTACT     = "[PHONE / WHATSAPP]"
HEADLINE    = "New here? We'd love to meet you."
SUBTEXT     = ("Visiting for the first time? Fill out our quick first-timer "
               "form so our welcome team can say hello and help you feel at home.")
OUTPUT_PDF  = "first_timers_flyer.pdf"

# Colours
IVORY, NAVY = HexColor("#F6F1E7"), HexColor("#1B2440")
GOLD, GOLD_DARK, GOLD_LIGHT = HexColor("#B8862B"), HexColor("#8A5F10"), HexColor("#E8B94A")

# ------------------------------------------------------------------
# QR CODE (from Step 1)
# ------------------------------------------------------------------
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                   box_size=12, border=1)
qr.add_data(FORM_LINK)
qr.make(fit=True)
qr_img = qr.make_image(fill_color="#1B2440", back_color="white").convert("RGB")
qr_img.save("qr.png")

# ------------------------------------------------------------------
# PAGE SETUP
# ------------------------------------------------------------------
W, H = letter            # 612 x 792 points
M = 42                   # page margin
c = canvas.Canvas(OUTPUT_PDF, pagesize=letter)
c.setTitle("First-Timers Welcome Flyer")


def tracked(x, y, text, font, size, color, space=2.2):
    """Draw letter-spaced text (used for small uppercase labels)."""
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(space)
    t.textOut(text)
    t.setCharSpace(0)    # reset so spacing doesn't leak into later text
    c.drawText(t)


def wrapped(x, y, text, font, size, leading, width, color, center=False):
    """Draw wrapped text. Returns the y of the last line drawn."""
    c.setFont(font, size)
    c.setFillColor(color)
    for line in simpleSplit(text, font, size, width):
        if center:
            c.drawCentredString(x, y, line)
        else:
            c.drawString(x, y, line)
        y -= leading
    return y + leading


# ------------------------------------------------------------------
# STEP 2: BACKGROUND, HEADLINE, TEXT
# ------------------------------------------------------------------
# Background and gold bar across the top
c.setFillColor(IVORY)
c.rect(0, 0, W, H, fill=1, stroke=0)
c.setFillColor(GOLD)
c.rect(0, H - 10, W, 10, fill=1, stroke=0)

# Small label, headline, intro text
y = H - 62
tracked(M, y, f"YOU'RE INVITED  \u00b7  {CHURCH_NAME.upper()}", "Helvetica-Bold", 10.5, GOLD_DARK)
y = wrapped(M, y - 50, HEADLINE, "Times-Bold", 54, 56, W - 2 * M, NAVY)
y = wrapped(M, y - 32, SUBTEXT, "Helvetica", 15, 22, 400, NAVY)

# ------------------------------------------------------------------
# STEP 3: QR CARD (left) + DETAILS (right)
# ------------------------------------------------------------------
card_w, card_h = 240, 304
card_top = y - 26
card_y = card_top - card_h

# Navy card
c.setFillColor(NAVY)
c.roundRect(M, card_y, card_w, card_h, 14, fill=1, stroke=0)

# White square holding the QR code
qr_box = 200
qx = M + (card_w - qr_box) / 2
qy = card_top - 20 - qr_box
c.setFillColor(white)
c.roundRect(qx, qy, qr_box, qr_box, 10, fill=1, stroke=0)
c.drawImage(ImageReader(qr_img), qx + 8, qy + 8, qr_box - 16, qr_box - 16)

# Caption under the QR code
cx = M + card_w / 2
c.setFont("Times-Bold", 20)
c.setFillColor(white)
c.drawCentredString(cx, qy - 28, "Scan to join us")
short_link = FORM_LINK.replace("https://", "").replace("http://", "")
wrapped(cx, qy - 46, f"or visit {short_link}", "Helvetica", 9.5, 12,
        card_w - 30, GOLD_LIGHT, center=True)

# Details on the right: WHEN / WHERE / QUESTIONS?
x0 = M + card_w + 26
col_w = W - M - x0
blocks = [("WHEN", WHEN, "Times-Bold", 22, 25),
          ("WHERE", WHERE, "Times-Bold", 22, 25),
          ("QUESTIONS?", CONTACT, "Helvetica-Bold", 16, 20)]
step = card_h / 3
for i, (label, value, font, size, leading) in enumerate(blocks):
    top = card_top - i * step
    c.setStrokeColor(GOLD)
    c.setLineWidth(2.5)
    c.line(x0, top, x0 + col_w, top)
    tracked(x0, top - 20, label, "Helvetica-Bold", 9, GOLD_DARK, 2)
    wrapped(x0, top - 46, value, font, size, leading, col_w, NAVY)

# ------------------------------------------------------------------
c.showPage()
c.save()
print(f"Saved {OUTPUT_PDF}")