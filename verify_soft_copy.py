import docx
import zipfile
import os

docx_path = r'C:\Users\Varun Kumar\Downloads\refund policy\REVERA_AI_Source_Code_and_Execution_Outputs.docx'
doc = docx.Document(docx_path)
print(f"DOCX paragraphs: {len(doc.paragraphs)}")
print(f"DOCX tables: {len(doc.tables)}")

images = [rel.target_ref for rel in doc.part.rels.values() if 'image' in rel.target_ref]
print(f"DOCX embedded images: {len(images)}")

zip_path = r'C:\Users\Varun Kumar\Downloads\refund policy\REVERA_AI_Source_Code_and_Outputs.zip'
with zipfile.ZipFile(zip_path, 'r') as zf:
    namelist = zf.namelist()
    print(f"ZIP total archived files: {len(namelist)}")
    print("Sample files in ZIP:")
    for n in namelist[:12]:
        print(f"  - {n}")

print("\nVerification completed successfully!")
