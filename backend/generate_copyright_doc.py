from docx import Document
import os
from datetime import datetime

def generate_copyright_manual(source_file, target_file):
    if not os.path.exists(source_file):
        print(f"Source file not found: {source_file}")
        return
    
    src_doc = Document(source_file)
    target_doc = Document()
    
    # 1. Cover Page Title
    title = target_doc.add_heading('软件著作权登记材料：软件说明书', 0)
    title.alignment = 1
    
    # Extract project name from source (usually 1st paragraph)
    project_name = "企业级软件资产管理及许可合规系统"
    target_doc.add_paragraph(f'\n软件名称：{project_name}').alignment = 1
    target_doc.add_paragraph(f'版本号：V1.0').alignment = 1
    target_doc.add_paragraph(f'生成日期：{datetime.now().strftime("%Y年%m月%d日")}').alignment = 1
    
    target_doc.add_page_break()
    
    # 2. Introduction
    target_doc.add_heading('1. 引言', level=1)
    target_doc.add_heading('1.1 编写目的', level=2)
    # Generic or extracted
    target_doc.add_paragraph("本说明书旨在对软件系统的设计目标、架构模型以及核心功能模块进行详细阐述，旨在作为软件著作权申请的重要证明材料。")
    
    target_doc.add_heading('1.2 软件简介', level=2)
    # Extract from source if possible
    intro_txt = ""
    paras = src_doc.paragraphs
    for idx, para in enumerate(paras):
        if "简介" in para.text:
            if idx + 1 < len(paras):
                intro_txt = paras[idx+1].text
                break
    if not intro_txt:
        intro_txt = "本系统是一款针对企业软件资产、许可证、合规性进行全生命周期管理的专业平台。"
    target_doc.add_paragraph(intro_txt)
    
    # 3. Running Environment
    target_doc.add_heading('2. 运行环境', level=1)
    target_doc.add_heading('2.1 硬件环境', level=2)
    target_doc.add_paragraph("CPU: 4核 2.5GHz及以上\n内存: 8GB及以上\n硬盘: 100GB可用空间")
    
    target_doc.add_heading('2.2 软件环境', level=2)
    target_doc.add_paragraph("操作系统: Windows 10/11, Linux (Ubuntu/CentOS)\n数据库: MySQL 8.0\n开发语言: Python 3.11, TypeScript\n运行框架: FastAPI, Next.js")
    
    # 4. Functional Description
    target_doc.add_heading('3. 功能说明', level=1)
    
    # Extract headings and content from source
    current_level1 = None
    for idx, para in enumerate(paras):
        # Simplistic extraction of main modules
        if para.style.name.startswith('Heading') or (para.text.strip() and para.text[0].isdigit() and '.' in para.text[:3]):
            if len(para.text) < 30: # Likely a title
                target_doc.add_heading(para.text, level=2 if '.' in para.text else 1)
                # Find next paragraph for content
                if idx + 1 < len(paras):
                    content = paras[idx+1].text
                    if len(content) > 10:
                        target_doc.add_paragraph(content)
                        
    # 5. Conclusion
    target_doc.add_heading('4. 结语', level=1)
    target_doc.add_paragraph("本说明书记录了系统的核心设计与功能实现，所有权属归申请者所有。")
    
    target_doc.save(target_file)
    print(f"Copyright manual generated: {target_file}")

if __name__ == "__main__":
    generate_copyright_manual("mb1.docx", "copyright_manual.docx")
