import pptx
import os

ppt_path = r'C:\Users\Varun Kumar\.gemini\antigravity\brain\a2c05dc9-25c2-4eeb-8cf8-f11fffa9da60\.user_uploaded\media_1795243912680_33b45e86.pptx'
prs = pptx.Presentation(ppt_path)

print(f"Total slides: {len(prs.slides)}")
for i, slide in enumerate(prs.slides):
    print(f"\n--- Slide {i+1} ---")
    for s_idx, s in enumerate(slide.shapes):
        t_text = ""
        if s.has_text_frame:
            t_text = " | ".join(p.text.strip() for p in s.text_frame.paragraphs if p.text.strip())
        is_pic = (s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE)
        print(f"Shape {s_idx}: name='{s.name}', type={s.shape_type}, pic={is_pic}, pos=({s.left},{s.top},{s.width},{s.height}), text='{t_text[:80]}'")
