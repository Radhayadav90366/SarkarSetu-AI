from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
OUTPUT_FOLDER = Path(__file__).resolve().parent.parent / "sample_documents"
OUTPUT_FOLDER.mkdir(exist_ok=True)
# Use a Windows font for clear text.
FONT_PATH = r"C:\Windows\Fonts\arial.ttf"
def create_document(title, fields, filename):
    image = Image.new("RGB", (1200, 850), "white")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(FONT_PATH, 42)
    heading_font = ImageFont.truetype(FONT_PATH, 28)
    body_font = ImageFont.truetype(FONT_PATH, 25)
    draw.rectangle((30, 30, 1170, 820), outline="black", width=4)
    draw.text((70, 60), "SYNTHETIC DEMO DOCUMENT", fill="red",
              font=heading_font)
    draw.text((70, 130), title, fill="black", font=title_font)
    draw.line((70, 200, 1130, 200), fill="black", width=3)
    y = 250
    for label, value in fields.items():
        draw.text((90, y), f"{label}: {value}",
                  fill="black", font=body_font)
        y += 90
    draw.text(
        (70, 750),
        "FICTIONAL DATA - NOT A GOVERNMENT DOCUMENT",
        fill="red",
        font=heading_font
    )
    image.save(OUTPUT_FOLDER / filename)
    print(f"Created: {filename}")
# 1. Identity document - fictional demo
create_document(
    "IDENTITY RECORD",
    {
        "Farmer Name": "Ravi Kumar",
        "Demo ID": "DEMO1001",
        "Date of Birth": "15-05-1995",
        "Village": "Rampur",
        "District": "Demo District"
    },
    "identity.png"
)
# 2. Land record
create_document(
    "LAND OWNERSHIP RECORD",
    {
        "Owner Name": "Ravi Kumar",
        "Survey Number": "SUR102",
        "Land Area": "2.5 acres",
        "Village": "Rampur",
        "District": "Demo District"
    },
    "land_record.png"
)
# 3. Bank passbook
create_document(
    "BANK ACCOUNT RECORD",
    {
        "Account Holder": "Ravi K",
        "Account Number": "XXXX1234",
        "IFSC": "DEMO0001234",
        "Branch": "Rampur",
        "Bank": "Demo Bank"
    },
    "bank_passbook.png"
)
# 4. Farmer registration
create_document(
    "FARMER REGISTRATION",
    {
        "Farmer Name": "Ravi Kumar",
        "Farmer ID": "FR1024",
        "Village": "Rampur",
        "Registration": "ACTIVE",
        "Land Area": "2.5 acres"
    },
    "farmer_registration.png"
)
print("\nAll four synthetic documents created!")