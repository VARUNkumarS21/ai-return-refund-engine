import pptx

prs = pptx.Presentation(r'C:\Users\Varun Kumar\.gemini\antigravity\brain\a2c05dc9-25c2-4eeb-8cf8-f11fffa9da60\.user_uploaded\media_1795243912680_33b45e86.pptx')
slide7 = prs.slides[6]
print("Slide 7 shapes:")
for s in slide7.shapes:
    txt = s.text.strip().replace('\n', ' ') if s.has_text_frame else ''
    is_pic = (s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE)
    print(f"Shape id={s.shape_id}, name='{s.name}', pic={is_pic}, pos=({s.left},{s.top},{s.width},{s.height}), text='{txt}'")
