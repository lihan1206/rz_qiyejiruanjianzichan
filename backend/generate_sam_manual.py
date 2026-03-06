from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
from datetime import datetime

def create_sam_manual(target_file):
    doc = Document()
    
    # --- 封面 ---
    # 增加空行，使标题居中
    for _ in range(5):
        doc.add_paragraph()
        
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run('企业级软件资产管理及许可合规系统 V1.0\n用户使用说明书')
    title_run.font.size = Pt(24)
    title_run.bold = True
    
    for _ in range(15):
        doc.add_paragraph()
        
    date_para = doc.add_paragraph()
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_run = date_para.add_run(f'{datetime.now().strftime("%Y年%m月")}')
    date_run.font.size = Pt(14)
    
    doc.add_page_break()
    
    # --- 1. 引言 ---
    doc.add_heading('1. 引言', level=1)
    
    doc.add_heading('1.1 编写目的', level=2)
    doc.add_paragraph('本使用说明书旨在详细介绍“企业级软件资产管理及许可合规系统V1.0”的安装、配置、功能以及操作流程。通过本手册，不同角色的用户（系统管理员、审计员、普通用户）能够快速熟悉并独立完成系统操作，全面提升企业软件资产及许可证生命周期的管理效率，有效防范许可违规风险。本说明书亦作为软件著作权登记的重要材料。')
    
    doc.add_heading('1.2 软件简介', level=2)
    doc.add_paragraph('“企业级软件资产管理及许可合规系统”是一款专为现代企业信息化管理打造的核心业务平台。该系统通过数字化手段，实现对企业内部采购的各类软件、许可证（含单机及浮动授权池）、硬件设备及相关合同的全量台账管理。系统集成了智能合规审查引擎，能够实时比对软件安装分布与现有授权额度，及时发现合规漏洞与过期风险并自动告警，助力企业降本增效并达成法务合规目标。系统主要采用前后端分离架构，前端选用Next.js与React生态，后端基于FastAPI与MySQL，并全面支持Docker容器化部署运维。')
    
    # --- 2. 运行环境 ---
    doc.add_heading('2. 运行环境', level=1)
    
    doc.add_heading('2.1 硬件环境', level=2)
    doc.add_paragraph('服务器：Intel Core i5或同等性能以上多核CPU，8GB及以上内存，100GB及以上可用硬盘空间。')
    doc.add_paragraph('客户端：标准PC，显示器分辨率推荐1920x1080及以上。')
    
    doc.add_heading('2.2 软件环境', level=2)
    doc.add_paragraph('服务端操作系统：Windows Server 2019 / Linux (Ubuntu 22.04 / CentOS 8)。')
    doc.add_paragraph('数据库系统：MySQL 8.0。')
    doc.add_paragraph('支撑环境：Docker 24.0+，Docker Compose。')
    doc.add_paragraph('客户端环境：Google Chrome 90+、Microsoft Edge等现代主流浏览器。')
    
    # --- 3. 系统登录与基础操作 ---
    doc.add_heading('3. 系统登录与工作台', level=1)
    
    doc.add_heading('3.1 系统登录', level=2)
    doc.add_paragraph('1. 打开浏览器，在地址栏输入系统部署的URL地址（例如：http://localhost:3000）。')
    doc.add_paragraph('2. 系统将自动跳转至登录页面。输入由系统管理员分配的用户名与密码（默认管理员需在初次登录后修改密码）。')
    doc.add_paragraph('3. 点击“登录”按钮。若身份验证成功，系统将重定向至个人专属工作台。')
    doc.add_paragraph('【附图：登录界面截图说明】')
    
    doc.add_heading('3.2 系统工作台 (Dashboard)', level=2)
    doc.add_paragraph('工作台是登录后的首屏界面，提供了宏观视角的企业资产健康度概览。主要包含以下数据指标：')
    doc.add_paragraph('- 资产总览统计：展示软件库总量、许可证总数、硬件设备总数及系统活跃用户数量。')
    doc.add_paragraph('- 合规预警区域：高亮显示即将于30天内过期的许可证数量，以及当前的整体合规率。')
    doc.add_paragraph('- 告警通知中心：实时展示最新的合规违规事件（例如浮动许可池超额使用、授权到期等），支持点击查看详情。')
    
    # --- 4. 核心功能操作指南 ---
    doc.add_heading('4. 核心功能操作指南', level=1)
    
    doc.add_heading('4.1 软件资产库管理', level=2)
    doc.add_paragraph('软件台账模块用于统一登记企业采买或自研的所有软件资产基础信息。')
    doc.add_paragraph('1. 录入软件：点击“新增”按钮，录入软件名称（如“Microsoft Office 365”）、版本号、供应商及其所属分类（办公软件、开发工具、设计软件等）。')
    doc.add_paragraph('2. 生命周期状态跟踪：支持将软件标记为“评估中”、“已购买”、“已部署”或“已停用废弃”，帮助IT部门准确掌握资产有效性。')
    doc.add_paragraph('3. 查询与导出：支持多条件模糊检索，并可通过列表右上角的导出功能生成CSV对账单。')
    
    doc.add_heading('4.2 许可证池管理 (License Management)', level=2)
    doc.add_paragraph('此模块为合规系统的核心，负责精细化管理数字授权的余量与期限。')
    doc.add_paragraph('1. 授权类型配置：支持录入“单机节点许可”、“浮动池许可(Floating)”、“订阅制按量许可”。')
    doc.add_paragraph('2. 凭证归档与绑定：在录入时需上传对应的授权证明（如采购截图、电子授权证书等），并与具体的“软件库”条目产生绑定关系。')
    doc.add_paragraph('3. 耗用实时运算：系统可根据手动分配或自动化扫描接口，实时更新“已使用授权额度”，当占用额度接近上限（如达到95%）时触发全局告警。')
    
    doc.add_heading('4.3 硬件设备与关联追踪', level=2)
    doc.add_paragraph('除了纯软件，许可证的使用往往依附于具体物理机或虚拟机。')
    doc.add_paragraph('1. 设备台账建设：录入包括服务器终端、PC在内的设备基本信息（IP、MAC地址、操作系统环境及责任人等）。')
    doc.add_paragraph('2. 安装关系映射：在设备详情中可管理该设备所安装的受控软件列表，从而自动抵扣许可证池内的数量。')
    
    doc.add_heading('4.4 采购合同数字归档', level=2)
    doc.add_paragraph('合同模块用于溯源每一次软件采购的法律凭证与维保周期。')
    doc.add_paragraph('1. 录入合同编号、签约供应商、采购金额（支持多币种核算）、签署日期及维保截止日期。')
    doc.add_paragraph('2. PDF电子扫描件等附件的上传与统一调阅，确保在软件原厂发起审计时，能够快速出证。')
    
    doc.add_heading('4.5 智能合规审查 (Compliance Checker)', level=2)
    doc.add_paragraph('合规审查作为系统的后台守护进程，每日定时比对“许可证总额”与“设备挂载占用额”。')
    doc.add_paragraph('1. 日常巡检机制：产生合规报告。报告项包括：合规(Compliant)、风险(Risk，接近阈值)、违规(Violation，超出授权池或许可已过期)。')
    doc.add_paragraph('2. 违规处置闭环：在合规面板，审计员可对提示出的“违规事件”下达整改工单，如要求设备责任人卸载未经授权的软件，处置后标记为“已解决”。')
    
    # --- 5. 系统后台管理 ---
    doc.add_heading('5. 系统后台管理', level=1)
    
    doc.add_heading('5.1 角色与权限划分', level=2)
    doc.add_paragraph('系统内置经典的RBAC（基于角色的访问控制），区分三层权限模型：')
    doc.add_paragraph('- 系统管理员 (Admin)：最高权限，拥有用户增删改、字典配置、全局数据接管权。')
    doc.add_paragraph('- 审计专员 (Auditor)：只读监控权限，查看并导出合规报告，无法直接修改资产数据。')
    doc.add_paragraph('- 业务办理员 (User)：仅能操作自己所负责的部门资产，提交软硬件领用工单。')
    
    doc.add_heading('5.2 审计日志 (Audit Log)', level=2)
    doc.add_paragraph('为防备恶意篡改，系统内一切增、删、改敏感操作均被永久记录在操作日志表中。日志字段涵盖操作人账号、发生时间段、涉及到的实体模块及操作源IP，满足等保对日志留存的要求。')
    
    # --- 附录 ---
    doc.add_heading('6. 常见问题解答 (FAQ)', level=1)
    doc.add_paragraph('问：为何我的仪表盘持续提示存在许可违规风险？')
    doc.add_paragraph('答：请进入“合规审查”模块，这通常是因为某一软件的“已用数量”大于采购合同中的“合法授权数量”，或某项订阅许可已经超期。请追加许可证或者清理不必要的设备安装环境。')
    
    doc.add_paragraph('问：系统内的凭证文件（图片/PDF）无法预览怎么办？')
    doc.add_paragraph('答：请联系IT管理人员确认基础架构中的静态资源(static)挂载目录是否具有足够的读写权限。')
    
    doc.save(target_file)
    print(f"SAM Copyright manual generated successfully: {target_file}")

if __name__ == "__main__":
    create_sam_manual("sam_copyright_manual.docx")
