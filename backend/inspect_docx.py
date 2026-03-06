from docx import Document
import os

def inspect_docx(file_path):
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    
    doc = Document(file_path)
    print(f"Document: {file_path}")
    print(f"Number of paragraphs: {len(doc.paragraphs)}")
    
    print("\n--- First 10 paragraphs ---")
    for i, para in enumerate(doc.paragraphs[:10]):
        print(f"{i+1}: {para.text[:100]}...")
        
    print("\n--- Tables ---")
    print(f"Number of tables: {len(doc.tables)}")
    for i, table in enumerate(doc.tables):
        print(f"Table {i+1}: {len(table.rows)} rows, {len(table.columns)} columns")

if __name__ == "__main__":
    inspect_docx("mb1.docx")
