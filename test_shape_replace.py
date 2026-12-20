import pptx
import os

template_path = r'C:\Users\Varun Kumar\.gemini\antigravity\brain\a2c05dc9-25c2-4eeb-8cf8-f11fffa9da60\.user_uploaded\media_1795243912680_33b45e86.pptx'
prs = pptx.Presentation(template_path)

slide1 = prs.slides[0]
for s in list(slide1.shapes):
    if s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE and s.width > 2500000:
        print(f"Removing old picture on slide 1: {s.name}")
        sp = s._element
        sp.getparent().remove(sp)

# Add new picture
hero_path = os.path.join("report_assets", "slide1_hero_graphic.png")
if os.path.exists(hero_path):
    slide1.shapes.add_picture(hero_path, 5486400, 1188720, 3291840, 2240280)
    print("New hero picture added successfully!")

test_out = "test_out.pptx"
prs.save(test_out)
print(f"Saved test presentation: {os.path.getsize(test_out)} bytes")
os.remove(test_out)
