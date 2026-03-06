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
    
    # Extract project name from source
    project_name = "工会数字信任与治理平台 V1.0"
    target_doc.add_paragraph(f'\n软件名称：{project_name}').alignment = 1
    target_doc.add_paragraph(f'版本号：V1.0').alignment = 1
    target_doc.add_paragraph(f'生成日期：{datetime.now().strftime("%Y年%m月%d日")}').alignment = 1
    
    target_doc.add_page_break()
    
    # 2. Introduction
    target_doc.add_heading('1. 引言', level=1)
    target_doc.add_heading('1.1 编写目的', level=2)
    target_doc.add_paragraph("本手册旨在为“工会数字信任与治理平台（工家链）”的用户提供详尽的操作指南、系统架构说明及核心功能阐述，作为软件著作权申请的重要证明材料。")
    
    target_doc.add_heading('1.2 软件简介', level=2)
    intro_txt = "工家链 是一款专为工会组织打造的基于区块链技术的分布式信任与治理平台。系统利用联盟链（长安链）不可篡改、全程可追溯的技术特性，解决了传统工会业务中存在的“数据孤岛”、“资金流向难审计”、“权益发放不透明”等问题。"
    target_doc.add_paragraph(intro_txt)
    
    # 3. Running Environment
    target_doc.add_heading('2. 运行环境', level=1)
    target_doc.add_heading('2.1 硬件环境', level=2)
    target_doc.add_paragraph("服务器：8核 2.5GHz及以上 CPU，16GB及以上内存，500GB及以上可用硬盘空间。\n客户端：普通PC或智能终端。")
    
    target_doc.add_heading('2.2 软件环境', level=2)
    target_doc.add_paragraph("操作系统: Windows 10/11, Linux (Ubuntu/CentOS)\n数据库: MySQL 8.0, Redis\n底层支持：长安链 (ChainMaker) 节点\n开发语言: Go, TypeScript, HTML, CSS\n运行框架: Docker")
    
    # 4. Functional Description
    target_doc.add_heading('3. 功能说明', level=1)
    
    # Copy all headings and content from source doc as functionality description
    target_doc.add_paragraph("本系统主要包含以下核心功能模块与特性：")
    
    paras = src_doc.paragraphs
    for idx, para in enumerate(paras):
        text = para.text.strip()
        if not text:
            continue
        
        # Skip the introduction parts we already covered
        if "引言" in text or "编写目的" in text or "软件简介" in text or "使用说明书" in text:
            continue
            
        style_name = para.style.name
        if style_name.startswith('Heading') or (text[0].isdigit() and '.' in text[:3]):
            if len(text) < 50:
                target_doc.add_heading(text, level=2 if '.' in text else 1)
        else:
            if len(text) > 10:
                target_doc.add_paragraph(text)
                
    # 5. Conclusion
    target_doc.add_heading('4. 结语', level=1)
    target_doc.add_paragraph("本说明书记录了“工会数字信任与治理平台”的核心设计与功能实现，所有权属归申请者所有。")
    
    target_doc.save(target_file)
    print(f"Copyright manual generated: {target_file}")

if __name__ == "__main__":
    generate_copyright_manual("mb1.docx", "copyright_manual_v2.docx")
