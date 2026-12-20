import pptx
import os

ppt_path = r'C:\Users\Varun Kumar\Downloads\refund policy\REVERA_AI_Presentation.pptx'
prs = pptx.Presentation(ppt_path)

print(f"Total slides: {len(prs.slides)}")
assert len(prs.slides) == 14, f"Expected 14 slides, got {len(prs.slides)}"

for i, slide in enumerate(prs.slides):
    shapes = slide.shapes
    title = ""
    texts = []
    pics = 0
    for s in shapes:
        if s.has_text_frame:
            for p in s.text_frame.paragraphs:
                txt = p.text.strip()
                if txt:
                    texts.append(txt)
        elif s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
            pics += 1
    
    slide_title = texts[0] if texts else "No Text"
    print(f"Slide {i+1:2d}: Title='{slide_title:45s}' | {len(shapes):2d} shapes | {pics} pics | {len(texts)} text lines")
    if i in [0, 3, 5, 6, 7, 10]:
        print(f"   -> Highlights: {texts[:2]}")

print("\nAll 14 slides verified successfully!")
