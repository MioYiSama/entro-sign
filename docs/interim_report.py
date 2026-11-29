"""以模板为底稿生成《软件工程综合训练中期报告》：填写封面，替换目录与正文。"""

import shutil
from pathlib import Path

import officecli

DOCS = Path(__file__).parent
TEMPLATE = DOCS / "软件工程综合训练中期报告模板.docx"
OUTPUT = DOCS / "中期报告.docx"

COURSE = "软件工程综合训练"
TOPIC = "熵签：多因子课堂考勤系统"
ADVISOR = "陈佳"
DEPARTMENT = "软件工程"
TERM = "2026—2027 学年第一学期"
MEMBERS = [
    ("2024090906021", "吴俊超"),
    ("2024090912004", "宋玉昂"),
    ("2024090908014", "张昊宇"),
    ("2024090908013", "潘君"),
]

# 模板段落的 w14:paraId
OLD_TOC = [
    "390AF173",
    "73DD993F",
    "174D093D",
    "01682CAD",
    "14868F37",
    "0930E476",
    "33B939AE",
    "63E689E2",
    "1E44981B",
    "488BFC4E",
    "3D5B1487",
]
TEMPLATE_NOTES = [
    "6A2F50DD",
    "5416EE62",
    "343E159D",
    "4CCFEE05",
    "5FEB0251",
    "55C4C8B9",
]
TOC_SECTION_END = "79553F3D"
CH1_PLACEHOLDERS = [
    "6FB2EF52",
    "50E74817",
    "53C57205",
    "0FF9B34E",
    "79607AB1",
    "054FE3D2",
    "64E3AB28",
]
CH1_END = "0D29FC65"
CH2_PLACEHOLDERS = ["6EB7A023", "1587460B", "0196DA0F"]
CH2_END = "13381E8F"
CH3_END = "709E66C0"
REFERENCE_PROTOTYPES = ["1FF83B0D", "10FE2550"]

TEXT_WIDTH = 8504  # 正文版心宽度（twip）

COVER_RUN = '<w:rPr><w:rFonts w:ascii="Times" w:hAnsi="Times"/><w:sz w:val="32"/><w:u w:val="single"/></w:rPr>'
COVER_CELL_RUN = '<w:rPr><w:rFonts w:ascii="Times" w:hAnsi="Times" w:cs="宋体"/><w:color w:val="000000"/></w:rPr>'

HEADING_STYLES = {
    "2": """<w:style w:type="paragraph" w:styleId="2"><w:name w:val="heading 2"/><w:basedOn w:val="a"/>
<w:next w:val="14"/><w:link w:val="20"/><w:uiPriority w:val="9"/><w:qFormat/><w:pPr><w:keepNext/>
<w:numPr><w:numId w:val="0"/></w:numPr><w:spacing w:before="360" w:after="240" w:line="400" w:lineRule="exact"/>
<w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="黑体"/>
<w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>""",
    "3": """<w:style w:type="paragraph" w:styleId="3"><w:name w:val="heading 3"/><w:basedOn w:val="a"/>
<w:next w:val="14"/><w:link w:val="30"/><w:uiPriority w:val="9"/><w:qFormat/><w:pPr><w:keepNext/>
<w:spacing w:before="240" w:after="120" w:line="400" w:lineRule="exact"/><w:outlineLvl w:val="2"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="黑体"/><w:sz w:val="24"/>
<w:szCs w:val="24"/></w:rPr></w:style>""",
    "21": """<w:style w:type="paragraph" w:styleId="21"><w:name w:val="toc 2"/><w:basedOn w:val="a"/>
<w:next w:val="a"/><w:uiPriority w:val="39"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8494"/></w:tabs>
<w:spacing w:line="400" w:lineRule="exact"/><w:ind w:left="240"/><w:jc w:val="left"/></w:pPr><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:noProof/><w:sz w:val="24"/><w:szCs w:val="24"/>
</w:rPr></w:style>""",
    "31": """<w:style w:type="paragraph" w:styleId="31"><w:name w:val="toc 3"/><w:basedOn w:val="a"/>
<w:next w:val="a"/><w:uiPriority w:val="39"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8494"/></w:tabs>
<w:spacing w:line="400" w:lineRule="exact"/><w:ind w:left="480"/><w:jc w:val="left"/></w:pPr><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:noProof/><w:sz w:val="24"/><w:szCs w:val="24"/>
</w:rPr></w:style>""",
}
# officecli 生成目录时使用的样式 → 模板里的目录样式
TOC_STYLES = {"TOC1": "11", "TOC2": "21", "TOC3": "31"}


def para(para_id: str) -> str:
    return f"/body/p[@paraId={para_id}]"


def csv_cell(text: str) -> str:
    return '"' + text.replace('"', '""') + '"'


class Report:
    def __init__(self, doc: officecli.Document) -> None:
        self.doc = doc
        self.anchor = ""

    def send(self, item: dict) -> dict:
        result = self.doc.send(item)
        if not isinstance(result, dict) or not result.get("success"):
            raise RuntimeError(f"officecli 执行失败：{item}\n{result}")
        return result

    def raw(self, part: str, xpath: str, action: str, xml: str | None = None) -> None:
        self.send(
            {
                "command": "raw-set",
                "part": part,
                "xpath": xpath,
                "action": action,
                "xml": xml,
            }
        )

    def remove(self, para_ids: list[str]) -> None:
        for para_id in para_ids:
            self.send({"command": "remove", "path": para(para_id)})

    def add(self, kind: str, props: dict) -> str:
        result = self.send(
            {
                "command": "add",
                "parent": "/body",
                "type": kind,
                "before": self.anchor,
                "props": props,
            }
        )
        return result["data"].rsplit(" at ", 1)[1]

    def set(self, path: str, props: dict) -> None:
        self.send({"command": "set", "path": path, "props": props})

    # 正文元素，依次插入到 self.anchor 之前

    def h2(self, text: str) -> None:
        self.add("paragraph", {"style": "2", "text": text})

    def h3(self, text: str) -> None:
        self.add("paragraph", {"style": "3", "text": text})

    def p(self, text: str) -> None:
        self.add(
            "paragraph",
            {
                "style": "14",
                "text": text,
                "firstLineIndent": "24pt",
                "align": "justify",
            },
        )

    def caption(self, text: str, keep_next: bool) -> None:
        props = {
            "style": "14",
            "text": text,
            "align": "center",
            "size": "10.5pt",
            "font.ea": "黑体",
        }
        if keep_next:
            props |= {"keepNext": "true", "spaceBefore": "6pt"}
        else:
            props |= {"spaceAfter": "6pt"}
        self.add("paragraph", props)

    def eq(self, formula: str) -> None:
        self.add("equation", {"formula": formula, "mode": "display"})

    def table(self, caption: str, rows: list[list[str]], widths: list[int]) -> None:
        assert len(widths) == len(rows[0]) and sum(widths) <= TEXT_WIDTH
        self.caption(caption, keep_next=True)
        data = ";".join(",".join(csv_cell(cell) for cell in row) for row in rows)
        path = self.add(
            "table",
            {
                "data": data,
                "colWidths": ",".join(map(str, widths)),
                "align": "center",
                "border.all": "single;0.5pt;000000",
            },
        )
        self.set(f"{path}/tr[1]", {"header": "true", "cantSplit": "true"})
        for col in range(1, len(widths) + 1):
            self.set(
                f"{path}/tr[1]/tc[{col}]",
                {
                    "bold": "true",
                    "align": "center",
                    "valign": "center",
                    "fill": "F2F2F2",
                },
            )
        self.add("paragraph", {"style": "14", "text": ""})

    def figure(
        self, caption: str, mermaid: str, width: str = "14.5cm", height: str = "10cm"
    ) -> None:
        path = self.add(
            "diagram",
            {
                "mermaid": mermaid.strip(),
                "width": width,
                "height": height,
                "background": "white",
                "render": "image",
            },
        )
        self.set(path, {"align": "center", "keepNext": "true", "spaceBefore": "6pt"})
        self.caption(caption, keep_next=False)

    def section(self, end_para_id: str):
        """之后的元素插入到该节最后一段（带分节符）之前；写完后清空这一段的占位文字。"""
        report = self

        class Section:
            def __enter__(self) -> Report:
                report.anchor = para(end_para_id)
                return report

            def __exit__(self, *exc) -> None:
                if exc[0] is None:
                    report.set(para(end_para_id), {"text": ""})

        return Section()


def fill_cover(r: Report) -> None:
    fields = {
        "课程名称：": COURSE,
        "课题名称：": TOPIC,
        "指导教师：": ADVISOR,
        "所在系别：": DEPARTMENT,
        "执行学期：": TERM,
    }
    for label, value in fields.items():
        line = f"//w:txbxContent//w:p[w:r/w:t='{label}']"
        r.raw("/document", f"{line}/w:r[position()>1]", "remove")
        r.raw(
            "/document",
            f"{line}/w:pPr",
            "prepend",
            '<w:tabs><w:tab w:val="center" w:pos="4160"/><w:tab w:val="right" w:pos="6250"/></w:tabs>',
        )
        r.raw(
            "/document",
            line,
            "append",
            f"<w:r>{COVER_RUN}<w:tab/></w:r><w:r>{COVER_RUN}<w:t>{value}</w:t></w:r><w:r>{COVER_RUN}<w:tab/></w:r>",
        )
    for row, (student_no, name) in enumerate(MEMBERS, start=2):
        for col, value in ((2, student_no), (3, name)):
            r.raw(
                "/document",
                f"//w:txbxContent//w:tbl/w:tr[{row}]/w:tc[{col}]/w:p",
                "append",
                f"<w:r>{COVER_CELL_RUN}<w:t>{value}</w:t></w:r>",
            )


def restyle(r: Report) -> None:
    for style_id, xml in HEADING_STYLES.items():
        r.raw(
            "/styles",
            f"//w:style[@w:styleId='{style_id}']",
            "replace",
            xml.replace("\n", ""),
        )


def contents(r: Report) -> None:
    r.remove(OLD_TOC + TEMPLATE_NOTES)
    r.anchor = para(TOC_SECTION_END)
    r.add("toc", {"levels": "1-3", "hyperlinks": "true"})


ARCHITECTURE = """
block-beta
  columns 1
  block:client
    columns 3
    c0["客户端"] c1["教师端<br/>课程 · 课堂 · 投屏 · 审核"] c2["学生端<br/>扫码 · 人脸 · 定位 · 申请"]
  end
  block:access
    columns 4
    a0["接入层"] a1["HTTPS 终止"] a2["证书自动签发"] a3["反向代理"]
  end
  block:route
    columns 5
    r0["路由层"] r1["auth"] r2["teacher"] r3["student"] r4["files"]
  end
  block:guard
    columns 4
    g0["鉴权层"] g1["会话校验"] g2["RBAC 角色校验"] g3["资源归属校验"]
  end
  block:service
    columns 6
    s0["领域服务层"] s1["seal<br/>签到码"] s2["face<br/>人脸"] s3["geo<br/>定位"] s4["attendance<br/>考勤判定"] s5["calibration<br/>校准采样"]
  end
  block:data
    columns 4
    d0["数据层"] d1[("SQLite<br/>12 张业务表")] d2[("上传图片")] d3[("ONNX 模型<br/>YuNet · SFace")]
  end
  classDef layer fill:#e8e8e8,stroke:#888,font-weight:bold
  class c0,a0,r0,g0,s0,d0 layer
"""

ER = """
erDiagram
  direction LR
  USERS ||--o{ COURSES : "教授"
  USERS ||--o{ ENROLLMENTS : "选修"
  COURSES ||--o{ ENROLLMENTS : "包含"
  COURSES ||--o{ LESSONS : "开设"
  LESSONS ||--o{ CHECKPOINTS : "发起"
  CHECKPOINTS ||--o{ RECORDS : "产生"
  USERS ||--o{ RECORDS : "提交"
  RECORDS ||--o{ REQUESTS : "申诉"
  USERS ||--o| FACE_PROFILES : "录入"
  LESSONS ||--o{ ATTENDANCE_OVERRIDES : "修正"
  USERS {
    int id PK
    string role
  }
  LESSONS {
    int id PK
    int radius_m
  }
  CHECKPOINTS {
    int id PK
    string kind
    bytes secret
  }
  RECORDS {
    int id PK
    bool face_ok
    bool location_ok
  }
  REQUESTS {
    int id PK
    string status
  }
"""

SEAL_PIPELINE = """
flowchart LR
  subgraph S1[头部解码]
    direction TB
    A[上传画面] --> B[zxing 解码头部二维码] --> C[校验时隙窗口]
  end
  subgraph S2[几何配准]
    direction TB
    D[同步环 32 段模板匹配] --> E[三轮由粗到细<br/>拟合单应矩阵] --> F[重采样<br/>按 28×28 格分块]
  end
  subgraph S3[信息量估计]
    direction TB
    G[定位连续 3 帧] --> H[逐块典型相关分析] --> I[率失真下界累加]
  end
  S1 --> S2 --> S3 --> J{不低于<br/>阈值 θ?}
  J -- 是 --> K[生成检查点记录]
  J -- 否 --> X[拒绝]
"""

SEQUENCE = """
sequenceDiagram
  autonumber
  participant T as 教师端
  participant P as 投屏页
  participant API as 服务端
  participant S as 学生端
  T->>API: 开始上课（位置、半径、时长）
  API-->>T: 课堂与签到检查点
  loop 每 5 秒一个时隙
    P->>API: 获取令牌与时隙种子
    API-->>P: ES2 令牌、seed
    P->>P: 30 Hz 渲染 150 帧噪声场
  end
  S->>API: 上传拍摄画面
  API->>API: 解码头部、估计信息量
  API-->>S: 检查点记录（10 分钟内完成两项因子）
  S->>API: 申请动作挑战
  API-->>S: 随机动作序列
  S->>API: 按序采集的人脸帧
  API-->>S: 活体与识别结果
  S->>API: 经纬度与定位精度
  API-->>S: 距离判定结果
  T->>API: 轮询花名册（3 秒）
  API-->>T: 实时考勤状态
"""

STATUS_FLOW = """
flowchart TD
  A[课堂 × 学生] --> B{教师人工修正?}
  B -- 有 --> R1[采用修正结果]
  B -- 无 --> C{当日请假?}
  C -- 已批准 --> R2[请假]
  C -- 待审核 --> R3[待定]
  C -- 无 --> D[逐个检查点求状态]
  D --> E{按优先级归约<br/>失败 > 待定 > 迟到 > 成功}
  E -- 有失败 --> R4[缺勤]
  E -- 有待定 --> R3
  E -- 有迟到 --> R5[迟到]
  E -- 全部成功 --> R6[出勤]
"""


def chapter1(r: Report) -> None:
    r.h2("1.1 针对工程问题的方案设计")

    r.h3("1.1.1 问题背景与需求分析")
    r.p(
        "高校课程考勤长期难以兼顾效率与准确率。课题组前期调研了目前常见的四类考勤方式，并与本课题方案对比如下"
        "（表1-1）：线下点名准确率较高，但百人规模的班级往往耗时五分钟以上，且存在代答；定位签到效率高，但教学楼"
        "内卫星信号弱易造成误拒（假阴性），安卓系统又可借助模拟位置伪造坐标（假阳性）；二维码、手势和口令签到可被"
        "截图或转述，几乎不设防；动态二维码虽把有效期压缩到数秒，但视频通话的端到端延迟通常不足一秒，教室里只要"
        "有一名学生开一路直播，教室外的学生就能实时扫码。此外，现有方式普遍无法识别早退，难以区分迟到时长，也很难"
        "发现一人携带多台手机代签。"
    )
    r.table(
        "表1-1 常见考勤方式对比",
        [
            ["考勤方式", "效率", "准确率", "主要缺陷"],
            ["线下点名", "低", "较高", "耗时长，存在代答，无法识别早退"],
            ["定位签到", "高", "一般", "室内信号弱导致误拒；模拟位置可伪造坐标"],
            ["静态二维码、手势、口令", "高", "很低", "可截图、转述，传播成本几乎为零"],
            ["动态二维码", "高", "中", "无法抵御视频通话的实时转播"],
            [
                "熵签（本课题）",
                "高（全班并行，30～60 秒）",
                "高",
                "需要摄像头与定位权限",
            ],
        ],
        [2100, 1900, 1000, 3500],
    )
    r.p("在此基础上，课题组把系统需求归纳为四类：")
    r.p("（1）效率需求：全班并行签到，教师投屏一次，单次签到在 30～60 秒内完成。")
    r.p(
        "（2）可信需求：签到结果必须同时证明“本人”“在场”“在规定时段”三件事，并能抵御截图、视频转播、"
        "照片冒充和位置伪造四类典型攻击。"
    )
    r.p(
        "（3）过程需求：覆盖一节课的全过程，支持签到、任意次续签和至多一次签退，并包含迟到、请假、"
        "单项申诉与教师复核的完整处理流程。"
    )
    r.p(
        "（4）工程需求：教师端和学生端都以手机浏览器为主要载体，免安装；部署和运维成本低；人脸等敏感个人信息[22]"
        "只保存在校内服务器。"
    )

    r.h3("1.1.2 设计目标与总体思路")
    r.p(
        "针对上述需求，系统以信息论和 ABAC（基于属性的访问控制）为两条主线。信息论用来回答本课题最难的"
        "问题：如何证明学生的相机确实对着教室里的屏幕。课题组设计了一种“签到码”，使任何码率受限的视频流"
        "都无法在信息量上完整携带一帧画面，从而把防转播从经验性的攻防对抗转化为可定量论证的工程问题。"
    )
    r.p(
        "ABAC 用来组织多因子认证。NIST SP 800-162 将访问决策建模为主体、客体、行为、环境四类属性的联合判定[3]。"
        "系统把一次签到看作学生对“本节课出勤”这一资源的访问请求，四类属性分别对应人脸、签到码、检查点和定位"
        "（表1-2）。四个因子相互独立，攻击者必须同时伪造本人面部动作、实时现场画面与地理位置；即便其中一项"
        "被攻破，其余因子仍能形成约束。"
    )
    r.table(
        "表1-2 ABAC 属性与考勤认证因子的映射",
        [
            ["属性类别", "考勤中的对应", "采集与校验方式", "防御的攻击"],
            [
                "主体（Subject）",
                "学生本人",
                "随机动作挑战 + 人脸识别",
                "他人代签、照片冒充",
            ],
            [
                "客体（Object）",
                "课堂现场的签到码",
                "拍摄签到码，服务端估计画面信息量",
                "截图外传、视频转播",
            ],
            [
                "行为（Action）",
                "签到、续签、签退",
                "检查点模型，教师随时发起",
                "早退、中途离开",
            ],
            [
                "环境（Environment）",
                "教室地理位置",
                "浏览器定位 + 球面距离判定",
                "远程签到",
            ],
        ],
        [1900, 1800, 2800, 2000],
    )
    r.p(
        "过程方面，系统引入“检查点”抽象，把签到、续签和签退统一建模为同类可重复事件；迟到、请假和申诉则作为"
        "附着在检查点记录上的审核流程。新增一种考勤环节只需增加一个检查点类型，不必改动已有的判定逻辑。"
    )

    r.h3("1.1.3 系统总体架构")
    r.p(
        "系统按前后端分离的 B/S 架构设计，整体划分为客户端、接入层、应用服务层和数据层四层（图1-1）。"
    )
    r.figure("图1-1 系统总体架构", ARCHITECTURE, height="10cm")
    r.p(
        "客户端设计为基于 SvelteKit 构建的静态单页应用，按角色划分为教师端与学生端，规划 17 个页面。所有请求"
        "均通过 orval 依据 OpenAPI 文档生成的类型化接口代码发出，接口一旦变更，前端在编译期就会报错。"
    )
    r.p(
        "接入层规划由 Caddy 反向代理负责 HTTPS 终止和证书自动签发。移动端浏览器只在安全上下文中开放摄像头和"
        "定位能力，因此 HTTPS 是系统在真实课堂运行的前提。"
    )
    r.p(
        "应用服务层基于 FastAPI 构建，内部再分为三层：路由层划分为 auth、teacher、student、files "
        "四个路由器，共设计 38 个 REST 接口[19]；鉴权层以依赖注入的方式完成会话校验、角色校验和资源归属校验；"
        "领域服务层规划签到码（seal）、人脸（face）、定位（geo）、考勤判定（attendance）和校准采样"
        "（calibration）五个互不依赖的服务。"
    )
    r.p(
        "数据层采用 SQLite 存储 12 张业务表，上传图片与人脸模型文件保存在同一数据目录中，复制该目录即可"
        "完成整体备份。签到码校验、人脸推理等 CPU 密集任务交由线程池执行，避免阻塞事件循环；考勤状态不直接落库，"
        "设计为在查询时由纯函数根据原始记录实时推导，使任何审核或修正都能立即一致地反映到所有视图中。"
    )

    r.h3("1.1.4 功能模块设计")
    r.p(
        "根据用例分析结果，系统规划为教师端、学生端和公共服务三组，共 12 个功能模块（表1-3）。"
    )
    r.table(
        "表1-3 系统功能模块",
        [
            ["所属", "模块", "主要功能"],
            [
                "教师端",
                "课程管理",
                "创建、重命名、删除课程；邀请码与邀请链接；移除学生；重置学生人脸",
            ],
            [
                "教师端",
                "课堂控制",
                "地图选点开课；设定签到半径与放映时长；发起续签、签退；结束放映；下课",
            ],
            ["教师端", "投屏", "单独标签页全屏展示签到码，30 Hz 刷新并显示倒计时"],
            [
                "教师端",
                "考勤看板",
                "花名册实时状态；逐检查点查看人脸照片、距离；人工修正；CSV 导出",
            ],
            ["教师端", "审核中心", "处理单项申诉、迟到审核和请假申请，可附审核意见"],
            [
                "学生端",
                "账号与人脸录入",
                "注册登录；通过动作挑战录入人脸，录入后不能自行更改",
            ],
            [
                "学生端",
                "签到",
                "拍摄签到码加入检查点；签到放映结束后、开课 15 分钟内走迟到通道",
            ],
            ["学生端", "因子验证", "10 分钟内完成人脸活体与定位验证，每项最多 3 次"],
            ["学生端", "申请", "单项因子失败时申诉；上传凭据请假"],
            ["学生端", "考勤记录", "按课程查看每节课及每个检查点的结果"],
            ["公共", "鉴权", "会话管理、角色校验、资源归属校验"],
            ["公共", "文件", "图片上传与带权限校验的访问"],
        ],
        [1100, 1700, 5700],
    )

    r.h3("1.1.5 数据模型设计")
    r.p(
        "数据模型围绕“课程—课堂—检查点—记录”四级结构展开（图1-2），主要数据表及其约束见表1-4。"
        "为了避免异步环境下 ORM 懒加载带来的隐式 I/O，所有模型都不声明 relationship，关联数据一律通过显式查询"
        "批量加载；子表外键统一设置 ON DELETE CASCADE，删除课程时由数据库保证级联清理。时间列使用自定义的 "
        "UTCDateTime 类型，写入时统一换算为 UTC，读出时补回时区信息，以弥补 SQLite 不保存时区的缺陷。"
    )
    r.figure("图1-2 核心实体关系", ER, height="9cm")
    r.table(
        "表1-4 主要数据表",
        [
            ["数据表", "职责", "关键约束与设计"],
            ["users", "教师与学生账号", "用户名唯一；口令以 Argon2 哈希存储"],
            ["auth_sessions", "登录会话", "主键为令牌的 SHA-256 摘要，带过期时间"],
            ["face_profiles", "人脸档案", "每人一份，保存 128 维特征向量"],
            ["face_challenges", "动作挑战", "一次性使用，有效期 120 秒"],
            [
                "courses / enrollments",
                "课程与选课",
                "8 位邀请码，排除易混淆字符；选课为复合主键",
            ],
            ["lessons", "课堂", "记录教室坐标与签到半径；同一课程至多一节进行中"],
            [
                "checkpoints",
                "检查点",
                "类型为签到、续签或签退；各自持有 32 字节随机密钥",
            ],
            [
                "records",
                "检查点记录",
                "（检查点，学生）唯一；记录两项因子结果与尝试次数",
            ],
            ["requests", "申请", "申诉、迟到、请假三类；记录审核人、时间与意见"],
            ["attendance_overrides", "人工修正", "（课堂，学生）唯一，优先级最高"],
        ],
        [2300, 1700, 4500],
    )

    r.h3("1.1.6 接口与安全设计")
    r.p(
        "FastAPI 依据类型注解自动生成 OpenAPI 文档，并以路由函数名作为 operationId；前端通过 orval "
        "生成带 TanStack Query 钩子的类型化客户端。前后端以 OpenAPI 文档为唯一契约，后端字段一旦改动，前端"
        "在类型检查阶段即可检出。主要安全措施设计如下："
    )
    r.p(
        "（1）会话机制：登录成功后生成 256 位随机令牌，通过 HttpOnly、SameSite=Lax 的 Cookie 下发[16]；"
        "服务端仅在数据库中保存令牌的 SHA-256 摘要，即使库表泄露也无法据此冒用会话。"
    )
    r.p("（2）口令存储：采用 Argon2 内存困难型哈希[17]，提高离线暴力破解的成本。")
    r.p(
        "（3）访问控制：角色层实行 RBAC[15]，教师与学生路由器分别挂载角色依赖；资源层校验归属关系，访问非本人"
        "所属的课程、课堂或申请时统一返回 404 而非 403，不暴露资源是否存在。"
    )
    r.p("（4）防重放：人脸动作挑战由服务端随机生成，120 秒内有效，用后即作废。")
    r.p(
        "（5）上传约束：只接受图片类型，单个文件不超过 8 MB；文件读取同样校验归属，教师只能查看本人所授课程内"
        "学生的照片。"
    )

    r.h2("1.2 针对工程问题的推理分析")

    r.h3("1.2.1 考勤可信性的信息论建模")
    r.p(
        "动态二维码失效的根本原因在于：二维码承载的信息只有几百比特，而一路普通视频通话每秒就能传输上百万"
        "比特，攻击者的信道容量远大于需要传输的信息量。要从原理上阻止转播，就要反过来，让一帧画面携带的信息量"
        "超过视频流分给每一帧的预算[1]。设视频码率为 R（bit/s）、帧率为 f，则每帧可用的比特数上界为："
    )
    r.eq(r"b_{\mathrm{frame}} = \frac{R}{f}")
    r.p(
        "如果签到码每一帧都包含远多于 b_frame 比特的不可预测内容，且相邻帧之间互不相关，编码器的帧间预测"
        "便失去作用，每一帧都只能独立编码。此时无论采用 H.264[4]、HEVC[5] 还是 AV1[6]，解码画面都不可能"
        "保留足够的信息。只要服务端能够度量上传画面所保留的原始画面信息量，并设定下限 θ，就能拒绝"
        "所有码率低于 θ·f 的转播。例如取 θ = 48 kbit、帧率 30 帧/秒时，码率低于 1.44 Mbps 的视频流"
        "在理论上必然被拒绝，该结论不依赖编码器的具体实现。"
    )
    r.p(
        "该模型成立的前提是画面内容对攻击者不可预测。若噪声由普通的伪随机数发生器生成，攻击者可从"
        "一帧模糊画面反推出种子，再在本地重建清晰画面。因此噪声序列必须由密码学伪随机函数展开："
    )
    r.eq(
        r"\mathrm{seed} = \mathrm{HMAC}_{K_c}(c \parallel s),\quad x_k = \mathrm{SHAKE256}(\mathrm{seed} \parallel k)"
    )
    r.p(
        "其中 K_c 是检查点 c 创建时生成的 32 字节随机密钥，s 是每 5 秒递增的时隙编号，k 是时隙内的帧序号。"
        "HMAC-SHA256 保证不同检查点、不同时隙的种子相互独立[7]；SHAKE256 作为可扩展输出函数[8]，保证展开结果"
        "在计算上与真随机序列不可区分。"
    )

    r.h3("1.2.2 防转播方案的比较与选优")
    r.p(
        "围绕防转播这一核心问题，课题组先后评估了五种方案（表1-5），从抗截图、抗视频转播、"
        "对设备特性的依赖程度以及能否给出可验证的安全论证四个维度加以比较。"
    )
    r.table(
        "表1-5 防转播方案比较",
        [
            ["方案", "抗截图", "抗视频转播", "主要问题", "结论"],
            ["静态二维码", "否", "否", "内容固定，可无限传播", "淘汰"],
            ["短时效动态二维码", "是", "否", "转播延迟远小于有效期", "淘汰"],
            [
                "HMAC 动态令牌 + 服务端时间窗口",
                "是",
                "否",
                "信息量仍只有几百比特",
                "保留为头部",
            ],
            [
                "屏幕摩尔纹、反光等特征检测",
                "部分",
                "部分",
                "依赖具体设备，误判率高，需大量训练数据",
                "不采用",
            ],
            ["高信息量签到码（本方案）", "是", "是", "需要信道仿真标定阈值", "采用"],
        ],
        [2500, 900, 1100, 2900, 1100],
    )
    r.p(
        "工程实施采用两阶段渐进式路线：第一阶段（v1，当前已完成）先用 HMAC 动态令牌配合服务端时间窗口打通"
        "核心考勤链路，同时将条码解析隔离为唯一的替换入口；第二阶段（下一阶段重点任务）待高信息量签到码完成编码"
        "与信道仿真定参后整体替换。替换时将二维码保留为签到码头部，只写入检查点编号和时隙编号，不含任何秘密，"
        "用于快速定位与配准。这一路线使前期业务开发与防转播算法研究得以并行推进，降低了算法接入对其余模块的影响。"
    )

    r.h3("1.2.3 签到码的编码与校验流程")
    r.p(
        "据此设计的高信息量签到码为边长 224 格的正方形图案，结构见表1-6。教师端设计按整数倍设备像素放大显示，"
        "避免插值带来的模糊。噪声场每秒更换 30 次，一个 5 秒时隙内的 150 帧互不重复；按每格 8 比特计算，"
        "一帧噪声场的原始信息量约为 338 kbit。"
    )
    r.table(
        "表1-6 签到码画面结构",
        [
            ["区域", "位置", "内容", "作用"],
            [
                "同步环",
                "最外 4 格",
                "2×2 格一块的固定黑白图案，由 SHAKE256 派生",
                "精确配准",
            ],
            ["噪声场", "其余 42300 格", "每格一个字节的灰度，每帧更换", "承载信息量"],
            [
                "头部",
                "中央 66×66 格",
                "版本 2 二维码，每模块 2 格，留 4 模块空白",
                "标识检查点与时隙",
            ],
        ],
        [1200, 1700, 3800, 1800],
    )
    r.p("服务端校验流程设计如图1-3 所示，共分六步：")
    r.figure("图1-3 签到码校验流水线", SEAL_PIPELINE, height="8cm")
    r.p(
        "（1）用 zxing 读出头部的文本与四角坐标，校验时隙是否处于有效窗口（当前时隙加 10 秒宽限）[23]。"
        "（2）二维码只占画面中央一小块，由它外推出的整体位置误差较大，因此沿同步环取 32 段做模板匹配，"
        "由粗到细三轮重新拟合单应矩阵[10]。（3）把画面重采样为每格 2×2 个采样点，按 28×28 格分块。"
        "（4）卷帘快门和曝光时间会使单次拍摄混入相邻几帧，先定位画面对应的连续 3 帧，再逐块执行典型"
        "相关分析[9]：以每格周围 6×6 个采样点及中心值的二次、三次项为自变量，线性重建这 3 帧的某一线性组合并"
        "取相关性最高者，其中二次、三次项用于吸收屏幕与相机的非线性色调曲线。（5）由每块的归一化重建误差计算信息量"
        "下界。（6）各块累加得到整张画面的信息量，与阈值 θ 比较。"
    )
    r.p(
        "第（5）步的依据是率失真理论[2][11]。对于方差为 σ² 的均匀信源，香农下界表明：只要画面能以均方误差 D "
        "重建原信号，无论它经过了什么处理，都至少携带 ½log₂(σ²/D) − ½log₂(πe/6) 比特/格的信息。整张画面的"
        "信息量估计为："
    )
    r.eq(
        r"I = \sum_{k} n_k \left( \frac{1}{2}\log_2\frac{\sigma^2}{D_k} - \frac{1}{2}\log_2\frac{\pi e}{6} \right)^{+}"
    )
    r.p(
        "其中 n_k 为第 k 块的格数，D_k 为该块的重建误差，上标“+”表示负值按 0 计。这里选用重建误差而非"
        "相关系数作为度量：相关系数可通过锐化、二值化等后处理人为抬高，而重建误差受数据处理不等式"
        "约束，任何后处理都不会凭空增加原始噪声的信息量[2]。以错误种子检测同一画面时理论结果为 0，"
        "亦可作为后续算法实现的自检依据。"
    )

    r.h3("1.2.4 考勤业务流程设计")
    r.p(
        "单节课的考勤建模为“课堂 + 若干检查点”。教师开课时在地图上选定教室位置、签到半径（50～500 米）"
        "和放映时长，系统在同一事务中创建课堂与首个签到检查点；课中可发起任意次续签和至多一次签退，签退后"
        "不能再续签；同一课堂同时只能放映一个检查点，同一课程同时至多存在一节进行中的课堂。上述约束"
        "全部在服务端通过状态校验实现，前端只负责展示。目标态的学生侧交互时序设计如图1-4 所示。"
    )
    r.figure("图1-4 一次签到的交互时序", SEQUENCE, height="15cm")
    r.p(
        "学生扫码成功后立即获得一条检查点记录，随后需在 10 分钟内完成人脸和定位两项因子验证，每项最多尝试 3 次。"
        "人脸验证设计为随机动作挑战：服务端下发“正对、左转、右转”的随机顺序，前端按提示逐帧采集；服务端调用 "
        "YuNet[12]检测人脸关键点，由鼻尖相对两眼中点的水平偏移估计偏航角，判断动作是否符合要求，再用 SFace[13]"
        "提取 128 维特征，与录入特征比较余弦相似度（阈值 0.363），同时要求各转头帧与正脸帧属于同一人。"
        "定位验证用 Haversine 公式[14]计算学生与教室之间的球面距离："
    )
    r.eq(
        r"d = 2r_{\oplus}\arcsin\sqrt{\sin^2\frac{\Delta\varphi}{2}"
        r"+\cos\varphi_1\cos\varphi_2\sin^2\frac{\Delta\lambda}{2}}"
    )
    r.p(
        "当 d ≤ r + min(a, 50 m) 时判定在场，其中 r 为教师设定的签到半径，a 为浏览器报告的定位精度。把精度纳入"
        "判定可以减少室内定位漂移造成的误拒，50 米的上限则防止攻击者通过上报极大的精度值放宽范围。"
    )
    r.p(
        "迟到和请假作为流程分支设计：签到放映结束后、开课 15 分钟以内，学生可走迟到通道，只完成人脸和定位"
        "两项验证，系统自动生成迟到审核交给教师；请假由学生上传凭据发起，审核通过后覆盖当天该课程的全部检查点，"
        "待审期间拒绝该生重复扫码。只有一项因子失败时，允许学生发起单项申诉；两项均失败则视为本次检查点失败，"
        "不允许申诉。"
    )

    r.h3("1.2.5 考勤状态判定逻辑")
    r.p(
        "考勤状态判定集中了系统的主要业务规则。早期方案曾考虑在扫码、因子验证、审核、修正等每次事件发生时"
        "更新状态字段，但这种做法需在十余处写入点同步维护同一套规则，稍有遗漏便会产生不一致。最终设计改为"
        "“只存事实、实时推导”：数据库只记录扫码、因子结果、申请和人工修正等原始事实，状态在查询时由 attendance "
        "模块的纯函数实时计算，供课堂花名册、课程统计、学生历史和报表导出统一复用。"
    )
    r.figure("图1-5 课堂考勤状态判定流程", STATUS_FLOW, height="11cm")
    r.p(
        "判定模型分为两级。检查点级：没有记录时，放映期及宽限期内为待定，签到检查点在 15 分钟迟到窗口内同样为"
        "待定，否则为失败；迟到记录的状态取决于迟到审核结果；普通记录两项因子均通过为成功，均失败为失败，恰好"
        "一项失败时取决于对应申诉结果。课堂级按图1-5 的优先级合成：教师人工修正最高，其次是请假，最后将各检查点"
        "状态按“失败 > 待定 > 迟到 > 成功”的顺序归约为缺勤、待定、迟到或出勤。判定函数不访问数据库，当前时间"
        "通过可注入的时钟获取，以便后续编写自动化测试精确模拟任意时刻。"
    )

    r.h2("1.3 针对工程问题的具体实现")

    r.h3("1.3.1 开发环境与工具链")
    r.p(
        "开发环境以可复现为首要原则（表1-7）。Python 依赖由 uv 管理并锁定在 uv.lock 中，前端依赖由 pnpm "
        "锁定，Node.js 与包管理器版本在 package.json 的 devEngines 字段中声明，团队成员克隆仓库后执行两条命令"
        "即可得到一致环境。前端的开发服务器、构建、检查和测试统一通过 Vite+（vp）工具链调用。"
    )
    r.table(
        "表1-7 开发环境与工具",
        [
            ["类别", "工具与版本", "用途"],
            ["运行时", "Python 3.13；Node.js 26", "后端与前端运行环境"],
            ["依赖管理", "uv；pnpm 11", "依赖解析与锁定"],
            ["前端工具链", "Vite+（vp）", "开发服务器、构建、类型检查、单元测试"],
            ["接口契约", "OpenAPI 3.1；orval 8", "由后端接口生成类型化前端客户端"],
            ["测试", "pytest 9；vitest", "后端与前端自动化测试"],
            ["静态检查", "ruff；TypeScript 6；svelte-check", "代码规范与类型检查"],
            ["版本控制", "Git；Conventional Commits", "协作开发与变更追溯"],
            ["部署（规划）", "Caddy 2；systemd", "HTTPS 反向代理与进程守护"],
        ],
        [1600, 3200, 3700],
    )

    r.h3("1.3.2 技术选型及理由")
    r.p(
        "技术选型综合考虑了课堂场景的规模、移动端的网络与性能约束、团队的技术积累以及数据不出校的要求（表1-8）。"
    )
    r.table(
        "表1-8 主要技术选型",
        [
            ["层次", "技术", "选择理由"],
            [
                "后端框架",
                "FastAPI",
                "原生异步；依据类型注解自动生成 OpenAPI 文档，前后端共享契约",
            ],
            [
                "数据访问",
                "SQLAlchemy 2（异步）+ aiosqlite",
                "声明式映射与异步会话，便于日后切换数据库",
            ],
            ["数据库", "SQLite", "单机零运维，百人级课堂足够；可平滑迁移到 PostgreSQL"],
            ["口令哈希", "Argon2（pwdlib）", "内存困难型哈希，抵御 GPU 暴力破解"],
            ["图像处理", "OpenCV 4 + NumPy", "单应估计、重采样与向量化数值计算"],
            [
                "条码识别",
                "zxing-cpp",
                "C++ 实现，速度快，v1 解码动态二维码，后续提供四角坐标用于配准",
            ],
            [
                "人脸",
                "YuNet + SFace（ONNX）",
                "轻量模型，CPU 毫秒级推理，本地部署，人脸数据不出校",
            ],
            [
                "前端框架",
                "SvelteKit 静态 SPA + Svelte 5",
                "编译期响应式，产物小，适合移动端弱网",
            ],
            ["数据请求", "TanStack Query + orval", "缓存、轮询与类型安全的请求钩子"],
            [
                "地图",
                "Leaflet + OpenStreetMap",
                "WGS84 坐标与浏览器定位一致，无需坐标转换",
            ],
            [
                "前端密码学",
                "@noble/hashes",
                "经过审计的纯 TypeScript SHAKE256，供投屏端逐帧展开噪声",
            ],
        ],
        [1500, 2700, 4300],
    )

    r.h3("1.3.3 后端阶段性实现")
    r.p(
        "截至中期检查，后端已完成约 1500 行 Python 代码，按“路由—服务—模型”分层搭建了系统 v1 原型，"
        "各模块当前进展见表1-9。已落地的关键设计包括："
    )
    r.table(
        "表1-9 后端主要模块及当前进展",
        [
            ["模块", "职责", "当前状态"],
            ["models.py / db.py", "12 张业务表 ORM 映射与 UTC 时间类型", "已完成（253 行）"],
            [
                "auth.py / routers/auth.py",
                "注册登录、会话校验、RBAC 与归属校验",
                "已完成（178 行）",
            ],
            ["routers/files.py", "图片上传与带归属校验的读取", "已完成（72 行）"],
            [
                "services/qr.py",
                "v1 动态二维码（ES1）令牌生成与窗口校验",
                "已完成（64 行，待替换为 seal.py）",
            ],
            ["services/geo.py", "Haversine 球面距离与精度上限判定", "已完成（13 行）"],
            [
                "services/face.py",
                "YuNet + SFace 模型加载与人脸特征比对",
                "进行中（已完成单帧比对，待补多步活体）",
            ],
            [
                "routers/teacher.py",
                "课程管理、开课、检查点控制与基础花名册",
                "进行中（待补审核联动、人工修正与导出）",
            ],
            [
                "routers/student.py",
                "选课、扫码入场与基础因子提交",
                "进行中（待补迟到通道、申诉与请假）",
            ],
            [
                "services/attendance.py",
                "检查点与课堂两级考勤状态纯函数推导",
                "进行中（已完成基础归约，待接入异常分支）",
            ],
        ],
        [2300, 3600, 2600],
    )
    r.p(
        "（1）异步与计算隔离：数据库访问统一使用异步会话，条码解析与人脸推理通过 run_in_threadpool 放入线程池，"
        "避免 CPU 密集任务阻塞事件循环。"
    )
    r.p(
        "（2）人脸引擎加载与并发保护：采用懒加载单例，首次调用时自动下载 ONNX 模型（先写入临时文件再原子重命名，"
        "防止下载中断留下损坏文件）；由于 OpenCV DNN 对象并非线程安全，推理过程由互斥锁串行化。"
    )
    r.p(
        "（3）可替换的条码校验入口：v1 在 services/qr.py 中生成每 5 秒轮换的 ES1 动态二维码令牌（含 HMAC 截断摘要），"
        "并将服务端图像解码收敛为单一入口函数，后续接入高信息量签到码（ES2）时无需改动外层路由结构。"
    )
    r.p(
        "（4）可注入时钟抽象：业务代码统一通过 clock.now() 获取当前 UTC 时间，避免直接调用系统时钟，为后续针对"
        "时间窗口编写确定性测试预留接口。"
    )

    r.h3("1.3.4 前端阶段性实现")
    r.p(
        "前端已完成 SPA 基础工程与核心业务页面开发（已实现 11 个路由页面，约 2100 行 TypeScript 和 Svelte 代码，"
        "不含 orval 自动生成的接口代码），主要成果如下："
    )
    r.p(
        "（1）契约生成与数据层：通过 orval 自动生成请求函数与 TanStack Query 钩子，实现教师课堂页与学生首页的"
        "定时轮询，并将接口错误统一转换为中文提示。"
    )
    r.p(
        "（2）课程管理与地图开课：实现课程创建、邀请码生成及选课加入页面；按需动态加载 Leaflet 组件，支持地图选点"
        "并用圆形覆盖物直观展示签到半径。"
    )
    r.p(
        "（3）v1 投屏与扫码链路：教师端按 5 秒时隙刷新展示 ES1 动态二维码与倒计时；学生端调用后置摄像头以 "
        "1920×1080 取景抓拍上传，并调用浏览器定位接口上报经纬度与精度。"
    )
    r.p(
        "（4）人脸录入与比对页：前置摄像头预览时镜像显示、抓拍时保留原始方向，已完成单帧正脸录入与比对联调。"
    )
    r.p(
        "（5）移动端界面体系：遵循窄屏优先原则，触控目标不小于 44 像素，颜色、圆角、间距统一由设计令牌定义。"
        "30 Hz 噪声场投屏渲染与常驻投屏页、扫码变焦控制、多步动作挑战引导以及请假申诉审核页面将在下一阶段完成。"
    )

    r.h3("1.3.5 质量保证与阶段验证")
    r.p(
        "（1）静态检查与契约约束：仓库已配置 ruff、uv check 与 vp check（包含 TypeScript 与 Svelte 类型检查），"
        "每次合并功能分支前执行静态检查与 OpenAPI 客户端同步校验。"
    )
    r.p(
        "（2）阶段联调情况：团队已在本地开发环境下通过多窗口模拟跑通“教师建课开课—投屏动态二维码—学生选课扫码—"
        "单帧人脸与定位核验—花名册状态更新”的基础流程。覆盖时间窗口与异常分支的自动化测试套件、跨语言签到码一致性"
        "测试以及移动端 HTTPS 部署验证尚待后续阶段完成。"
    )

    r.h2("1.4 知识技能学习情况")

    r.h3("1.4.1 工具与框架")
    r.p(
        "后端方面，团队系统学习了 FastAPI 的依赖注入、生命周期管理与 OpenAPI 生成机制，以及 SQLAlchemy 2 的"
        "异步会话模型，理解了异步环境下懒加载失效的原因，并据此确定了“不声明 relationship、显式批量查询”的规范。"
        "前端方面，学习了 Svelte 5 的 runes 响应式模型、SvelteKit 的静态适配与路由约定、TanStack Query 的缓存"
        "失效策略，以及 getUserMedia、Geolocation 等浏览器能力在安全上下文中的限制。工程方面，掌握了 uv、pnpm、"
        "Vite+ 的使用，以及基于 OpenAPI 的契约驱动开发流程。"
    )

    r.h3("1.4.2 理论与文献")
    r.p(
        "围绕签到码设计，团队研读了 Shannon 的奠基论文[1]与 Cover、Thomas 的教材[2]，重点学习微分熵、率失真函数"
        "和数据处理不等式，并参考 Berger 的专著[11]推导均匀信源的香农下界，确立了签到码度量方法的理论基础；同时"
        "阅读 H.264、HEVC 和 AV1 的技术综述[4-6]，理解帧内与帧间预测、变换量化与码率控制，从而论证“帧间无关的"
        "噪声”会使帧间预测失效，并学习了 HMAC 的构造[7]与 SHA-3 / SHAKE 标准[8]。在计算机视觉与人脸识别上，"
        "参考 Hartley 和 Zisserman 的专著[10]掌握了基于模板匹配的单应估计方法，结合 Hotelling 的经典论文[9]理解典型"
        "相关分析，并阅读了 YuNet[12]、SFace[13]的原始论文及人脸防伪相关研究[18]。此外，对照 NIST 的 ABAC "
        "指南[3]和 RBAC 模型[15]完成了权限设计，参考 Pressman 的教材[20]与《软件工程导论》[21]规范了需求分析、"
        "设计评审与迭代开发流程。"
    )

    r.h3("1.4.3 收获与体会")
    r.p(
        "前期工作最大的收获，是学会把看似只能靠经验对抗的安全问题转化为可建模、可计算、可验证的工程问题。"
        "“防转播”最初只有直觉上的思路，经信息论建模后归结为每帧信息量与“码率 ÷ 帧率”的比较，为后续算法实现与"
        "阈值标定提供了明确依据。此外，在架构上将条码解析隔离为单一替换点，使团队得以先用动态二维码跑通业务主干，"
        "避免算法攻关阻塞前后端开发；基于 OpenAPI 的契约驱动开发也让四名成员的并行协作保持了很低的联调成本。"
    )


def chapter2(r: Report) -> None:
    r.h2("2.1 存在的主要问题")

    r.h3("2.1.1 当前动态二维码无法抵御实时视频转播")
    r.p(
        "v1 原型采用的 ES1 动态二维码每 5 秒轮换一次令牌，配合服务端 10 秒宽限期可以阻止静态截图外传，但单个版本 2 "
        "二维码承载的信息仅数百比特，而主流视频通话在 1～2 Mbps 码率下的端到端延迟通常不足 1 秒，场内学生开启直播"
        "即可让场外学生在有效窗口内完成扫码。1.2.3 节设计的高信息量签到码尚未完成前后端编码，也缺少相机信道与视频"
        "编码信道的定量实验来标定判定阈值 θ。"
    )

    r.h3("2.1.2 单帧人脸核验易受照片冒充且远距扫码占比偏小")
    r.p(
        "当前人脸验证仅完成单帧正脸检测与特征比对，尚不能拦截手持他人打印照片或手机屏幕翻拍正脸照的冒充行为。"
        "同时，在阶梯教室等大空间场景中，中后排学生以默认焦距拍摄讲台屏幕时，画面中二维码像素占比偏小，容易影响"
        "识别与后续信息量测量；而教师每次发起续签或签退都需按检查点重新打开投屏页，课堂操作不够连贯。此外，系统还"
        "缺少对实测信息量、码宽和人脸相似度等运行指标的采样记录机制。"
    )

    r.h3("2.1.3 异常考勤分支、请假豁免与统计导出尚未完备")
    r.p(
        "v1 原型主要覆盖正常扫码签到流程，课堂全过程中的多类异常与管理场景尚未收口：签到放映结束后的 15 分钟迟到"
        "通道、单项因子失败申诉与双因子失败拒止边界、已提交或已批准请假对当日全部检查点的自动豁免，以及教师人工修正"
        "等分支尚未全部接入统一的状态推导函数；教师端考勤看板也还不支持按课程导出考勤汇总报表。"
    )

    r.h3("2.1.4 缺少覆盖时间窗口与权限边界的自动化测试")
    r.p(
        "考勤业务高度依赖时间边界（5 秒时隙、10 秒宽限期、10 分钟因子验证窗口、15 分钟迟到窗口）与严格的跨课程"
        "资源归属隔离。目前验证主要依赖人工在浏览器中点击调试，难以稳定复现临界时刻的状态转换，后续叠加申诉、请假与"
        "续签签退规则时容易引入回归缺陷；即将开发的签到码在 Python 服务端与 TypeScript 浏览器端各有一套生成逻辑，"
        "若无自动化比对，两侧实现也存在字节级不一致的风险。"
    )

    r.h3("2.1.5 移动端安全上下文受限且生产部署方案待落地")
    r.p(
        "现代移动浏览器仅在 HTTPS 或 localhost 安全上下文中开放摄像头（getUserMedia）与定位（Geolocation）接口。"
        "开发阶段以前后端分离端口在局域网直连时，手机端无法直接调起相机与定位，跨域请求还会影响 SameSite Cookie "
        "的携带[16]。此外，面向真实课堂试点的同源静态产物托管、HTTPS 证书自动签发、SQLite 单写并发控制及在线备份"
        "方案尚未落地。"
    )

    r.h2("2.2 解决方案")

    r.h3("2.2.1 实现高信息量签到码并通过双信道仿真标定阈值")
    r.p(
        "按照 1.2.3 节的设计实现 services/seal.py 与前端 src/lib/seal.ts，将二维码协议由 ES1 升级为 ES2："
        "前端基于 @noble/hashes 的 SHAKE256 在 Canvas 上以 30 Hz 逐帧绘制灰度噪声场；服务端以 NumPy 向量化实现"
        "同步环 32 段模板匹配与三轮单应重拟合[10]、28×28 分块连续 3 帧典型相关分析[9]及率失真下界累加[1][2][11]。"
        "在此基础上搭建相机退化信道（模拟透视、离焦、噪声、混帧、畸变与 JPEG 压缩）和视频转播信道（调用编码器测试"
        "不同帧率与码率下的 H.264[4]、HEVC[5]、AV1[6] 视频流）仿真脚本，根据两类信道的分离区间选定默认阈值并通过"
        "环境变量开放配置；同时新增校准采样模块，将每次扫码与人脸尝试的数值指标（不含原始照片[22]）追加写入 JSONL "
        "日志，支撑后续课堂实测校准。"
    )

    r.h3("2.2.2 引入随机多步动作活体与扫码变焦及常驻投屏")
    r.p(
        "针对照片冒充问题，对比被动颜色纹理防伪方法[18]（对前置摄像头 ISP 降噪差异较敏感且需额外部署分类模型）与"
        "交互式动作活体后，采用服务端随机下发“正对、左转、右转”三步动作挑战的方案：前端按步骤引导抓帧，服务端利用 "
        "YuNet[12]鼻尖相对两眼中点的水平偏移估计偏航角校验动作，并用 SFace[13]同时校验正脸与档案的相似度及各转头帧"
        "与正脸帧的同人一致性。针对大教室远距拍摄，在学生扫码端检测并接入摄像头硬件或数码变焦控制（zoom），放大"
        "远端屏幕区域；同时将教师投屏页改造为课堂级常驻标签页，自动跟随当前开启的签到、续签或签退检查点，并提前预取"
        "下一时隙种子以消除切换停顿。"
    )

    r.h3("2.2.3 完善纯函数状态推导、异常审核流程与 CSV 导出")
    r.p(
        "补齐 services/attendance.py 的两级纯函数状态归约逻辑，严格落实“人工修正 > 请假 > 失败 > 待定 > 迟到 > "
        "成功”的课堂级优先级。打通签到放映结束后的 15 分钟迟到申报通道、单项因子失败申诉（双因子均失败时直接拒绝"
        "申诉）以及按自然日生效的请假流程——学生存在待审核或已批准的当日请假时，自动豁免该课程当日全部检查点并拦截"
        "重复扫码。同时完善教师端审核中心、人工状态修正与带 UTF-8 BOM 的课程考勤 CSV 报表导出。"
    )

    r.h3("2.2.4 建设可注入时钟的自动化测试与跨语言一致性测试")
    r.p(
        "利用已预留的 clock.now() 接口与 FastAPI 依赖覆盖机制，注入可控虚拟时钟与确定性模拟人脸引擎，使用 pytest "
        "构建后端集成测试套件，逐一覆盖时隙宽限期、完整出勤、单项申诉、双因子失败、迟到窗口、续签签退顺序约束、当日"
        "请假豁免、教师修正、跨教师 404 归属隔离以及签到码篡改与低码率退化拒止等场景。同时在 Python 与 TypeScript "
        "两侧单元测试中固定同一组种子与帧序号的渲染画面 SHA-256 摘要，保证前后端签到码生成逐字节一致。"
    )

    r.h3("2.2.5 落地同源静态托管、Caddy HTTPS 反代与在线备份")
    r.p(
        "开发阶段为前端配置局域网自签名 HTTPS 调试模式，解决真机联调时的安全上下文限制；生产模式下在 FastAPI 中"
        "继承 StaticFiles 托管前端构建产物，将未命中静态资源的路由回退至 index.html，使前端页面与 /api 同源运行，"
        "彻底规避 Cookie 跨域问题[16]。部署层编写 Caddyfile 自动申请与续期 HTTPS 证书并反向代理至本机单 worker "
        "后端进程，避免 SQLite 多进程写锁争用；运维上通过 ENTRO_SIGN_ 环境变量管理配置，并采用 sqlite3 .backup "
        "命令实现不停机在线备份。"
    )


def chapter3(r: Report) -> None:
    r.h2("3.1 前期任务完成度自我评价")
    r.p(
        "课题于 2026 年 9 月上旬启动。9 月至 10 月中旬，团队完成了现有考勤方式调研、需求分析、文献研读，以及系统"
        "四层架构、12 张数据库表、OpenAPI 接口契约和高信息量签到码的理论建模；10 月下旬至 11 月底，搭建了可复现"
        "开发环境，完成了系统 v1 原型编码，在本地环境下跑通了“建课选课—开课投屏（ES1 动态二维码）—扫码入场—单帧"
        "人脸与定位核验—花名册展示”的主干流程。截至中期检查，前期总体完成度自评约为 60%，各项任务进展见表3-1。"
    )
    r.table(
        "表3-1 前期任务完成情况",
        [
            ["任务", "主要内容", "完成度"],
            [
                "需求分析与调研",
                "调研常见考勤方式，归纳效率、可信、过程、工程四类需求",
                "100%",
            ],
            [
                "总体与详细设计",
                "四层架构、12 张数据表、接口契约、考勤归约模型与签到码理论建模",
                "100%",
            ],
            [
                "后端开发",
                "已完成鉴权与 RBAC、课程与课堂主干、ES1 动态码；待完成 ES2、审核联动与导出",
                "65%",
            ],
            [
                "前端开发",
                "已完成登录、课程、开课与基础扫码页；待完成噪声投屏、变焦、动作采集与审核页",
                "60%",
            ],
            [
                "签到码防转播算法",
                "已完成信息论建模、画面结构与校验流水线设计；待前后端编码与信道仿真定参",
                "40%",
            ],
            [
                "人脸与定位模块",
                "已完成模型接入、单帧比对与球面距离判定；待完成随机动作活体与校准采样",
                "60%",
            ],
            [
                "自动化测试",
                "已接入静态类型与规范检查；待建设可注入时钟的集成测试与跨语言一致性测试",
                "25%",
            ],
            [
                "部署与工程文档",
                "已完成可复现工具链、设计方案与中期报告；待完成 HTTPS 部署配置与使用文档",
                "40%",
            ],
        ],
        [1800, 4800, 1900],
    )

    r.h2("3.2 团队成员分工与职责")
    r.p(
        "自 9 月课题启动以来，4 名成员按架构与算法、后端、前端、算法与测试划分角色（表3-2）。开发以双周为单位"
        "迭代推进，每周召开两次站会同步进度；代码统一由 Git 管理，采用功能分支开发、合并前经另一名成员评审的协作"
        "方式。组长负责维护任务看板与里程碑，确保每项工作具备明确的输入、输出和验收标准。"
    )
    r.table(
        "表3-2 团队成员分工",
        [
            ["成员", "角色", "前期已完成工作（9—11 月）", "承担责任"],
            [
                "吴俊超（组长）",
                "项目负责人、架构设计",
                "制定总体架构与渐进式技术路线；完成签到码信息论建模与结构设计；搭建开发环境与工具链；组织设计评审",
                "进度与质量把控；架构与防转播算法研发；对外汇报",
            ],
            [
                "宋玉昂",
                "后端开发",
                "完成 12 张表 ORM 模型、会话鉴权与 RBAC、文件上传、课程与课堂主干接口及 ES1 动态二维码服务",
                "接口契约与数据一致性；考勤状态判定与后端实现",
            ],
            [
                "张昊宇",
                "前端开发",
                "搭建 SvelteKit 前端工程与设计令牌体系；完成登录注册、课程管理、地图选点开课及 v1 扫码与投屏页面",
                "移动端交互体验与前端质量；投屏渲染与跨设备适配",
            ],
            [
                "潘君",
                "算法与测试",
                "完成 YuNet 与 SFace 本地模型接入、单帧人脸录入比对、Haversine 定位判定及静态检查配置",
                "人脸活体与信道仿真验证；自动化测试覆盖与部署验证",
            ],
        ],
        [1500, 1500, 3500, 2000],
    )

    r.h2("3.3 后续实施计划")
    r.p(
        "后续工作重心将从基础原型搭建转向高信息量签到码落地、异常考勤流程收口、自动化测试建设与 HTTPS 部署验证，"
        "按表3-3 分阶段推进。各阶段结束时组织一次评审，确认交付物达到验收标准后再进入下一阶段。"
    )
    r.table(
        "表3-3 后续实施计划",
        [
            ["时间", "工作内容", "负责人", "交付物"],
            [
                "11.30—12.08",
                "实现 ES2 高信息量签到码前后端编解码；搭建相机与视频转播双信道仿真并标定阈值",
                "吴俊超、张昊宇",
                "seal 模块、信道仿真脚本与算法说明文档",
            ],
            [
                "12.09—12.16",
                "实现随机多步动作活体与同人校验、校准采样日志；接入扫码变焦与课堂常驻投屏页",
                "潘君、张昊宇",
                "动作活体模块、校准采样、变焦扫码与投屏页",
            ],
            [
                "12.09—12.16",
                "完善两级考勤状态纯函数推导；打通迟到通道、单项申诉、当日请假豁免、人工修正与 CSV 导出",
                "宋玉昂",
                "attendance 判定模块、审核中心与导出接口",
            ],
            [
                "12.17—12.24",
                "编写可注入时钟的 pytest 集成测试与跨语言 SHA-256 一致性测试；配置同源托管、Caddy HTTPS 与备份",
                "潘君、宋玉昂",
                "自动化测试套件、Caddyfile 部署配置与运维文档",
            ],
            [
                "12.25—12.31",
                "多品牌手机局域网 HTTPS 真机联调，开展全流程回归测试并修复缺陷",
                "全体成员",
                "系统最终完整版本",
            ],
            [
                "2027.01.01—01.10",
                "汇总信道仿真数据与测试结果，撰写总结报告并制作答辩演示材料",
                "吴俊超牵头，全体成员",
                "总结报告、演示材料",
            ],
        ],
        [1700, 3600, 1500, 1700],
    )


REFERENCES = [
    "Shannon C E. A mathematical theory of communication[J]. Bell System Technical Journal, 1948, 27(3): 379-423.",
    "Cover T M, Thomas J A. Elements of Information Theory[M]. 2nd ed. Hoboken: Wiley-Interscience, 2006.",
    (
        "Hu V C, Ferraiolo D, Kuhn R, et al. Guide to Attribute Based Access Control (ABAC) Definition and "
        "Considerations[R]. NIST Special Publication 800-162. Gaithersburg: NIST, 2014."
    ),
    (
        "Wiegand T, Sullivan G J, Bjøntegaard G, et al. Overview of the H.264/AVC video coding standard[J]. "
        "IEEE Transactions on Circuits and Systems for Video Technology, 2003, 13(7): 560-576."
    ),
    (
        "Sullivan G J, Ohm J R, Han W J, et al. Overview of the High Efficiency Video Coding (HEVC) standard[J]. "
        "IEEE Transactions on Circuits and Systems for Video Technology, 2012, 22(12): 1649-1668."
    ),
    (
        "Han J, Li B, Mukherjee D, et al. A technical overview of AV1[J]. Proceedings of the IEEE, 2021, "
        "109(9): 1435-1462."
    ),
    "Krawczyk H, Bellare M, Canetti R. HMAC: Keyed-Hashing for Message Authentication[S]. RFC 2104, 1997.",
    (
        "National Institute of Standards and Technology. SHA-3 Standard: Permutation-Based Hash and Extendable-Output "
        "Functions[S]. FIPS PUB 202, 2015."
    ),
    "Hotelling H. Relations between two sets of variates[J]. Biometrika, 1936, 28(3/4): 321-377.",
    (
        "Hartley R, Zisserman A. Multiple View Geometry in Computer Vision[M]. 2nd ed. Cambridge: Cambridge "
        "University Press, 2004."
    ),
    (
        "Berger T. Rate Distortion Theory: A Mathematical Basis for Data Compression[M]. Englewood Cliffs: "
        "Prentice-Hall, 1971."
    ),
    (
        "Wu W, Peng H, Yu S. YuNet: A tiny millisecond-level face detector[J]. Machine Intelligence Research, 2023, "
        "20(5): 656-665."
    ),
    (
        "Zhong Y, Deng W, Hu J, et al. SFace: Sigmoid-constrained hypersphere loss for robust face recognition[J]. "
        "IEEE Transactions on Image Processing, 2021, 30: 2587-2598."
    ),
    "Sinnott R W. Virtues of the Haversine[J]. Sky and Telescope, 1984, 68(2): 159.",
    (
        "Sandhu R S, Coyne E J, Feinstein H L, et al. Role-based access control models[J]. Computer, 1996, "
        "29(2): 38-47."
    ),
    "Barth A. HTTP State Management Mechanism[S]. RFC 6265, 2011.",
    (
        "Biryukov A, Dinu D, Khovratovich D. Argon2: New generation of memory-hard functions for password hashing "
        "and other applications[C]//2016 IEEE European Symposium on Security and Privacy. Saarbrücken: IEEE, "
        "2016: 292-302."
    ),
    (
        "Boulkenafet Z, Komulainen J, Hadid A. Face spoofing detection using colour texture analysis[J]. IEEE "
        "Transactions on Information Forensics and Security, 2016, 11(8): 1818-1830."
    ),
    (
        "Fielding R T. Architectural Styles and the Design of Network-based Software Architectures[D]. Irvine: "
        "University of California, Irvine, 2000."
    ),
    (
        "Pressman R S, Maxim B R. Software Engineering: A Practitioner's Approach[M]. 9th ed. New York: "
        "McGraw-Hill Education, 2020."
    ),
    "张海藩, 牟永敏. 软件工程导论[M]. 6版. 北京: 清华大学出版社, 2013.",
    "全国人民代表大会常务委员会. 中华人民共和国个人信息保护法[Z]. 2021-08-20.",
    (
        "ISO/IEC 18004:2015. Information technology — Automatic identification and data capture techniques — "
        "QR Code bar code symbology specification[S]. Geneva: ISO, 2015."
    ),
]


def references(r: Report) -> None:
    """模板的两条示例文献改为前两条，其余按同样的编号列表格式追加。"""
    first, second = REFERENCE_PROTOTYPES
    r.set(para(first), {"text": REFERENCES[0]})
    r.set(para(second), {"text": REFERENCES[1]})
    last = para(second)
    for text in REFERENCES[2:]:
        result = r.send(
            {
                "command": "add",
                "parent": "/body",
                "type": "paragraph",
                "after": last,
                "props": {
                    "text": text,
                    "numId": "2",
                    "numLevel": "0",
                    "indent": "28.35pt",
                    "hangingIndent": "28.35pt",
                    "lineSpacing": "20pt",
                    "lineRule": "exact",
                    "font.latin": "Songti SC",
                    "font.ea": "Songti SC",
                },
            }
        )
        last = result["data"].rsplit(" at ", 1)[1]


def fix_toc(r: Report) -> None:
    """换回模板的目录样式；officecli 按物理页计页码，而正文从第一章起重新编页，需减去封面和目录的页数。"""
    page_runs: dict[str, int] = {}
    for generated, template in TOC_STYLES.items():
        found = r.send(
            {"command": "query", "selector": f"paragraph[style={generated}]"}
        )
        for match in found["data"]["results"]:
            r.set(match["path"], {"style": template})
            entry = r.send({"command": "get", "path": match["path"], "depth": 1})[
                "data"
            ]["results"][0]
            run = next(
                c
                for c in reversed(entry["children"])
                if c["type"] == "run" and c["text"].isdigit()
            )
            page_runs[run["path"]] = int(run["text"])
    offset = min(page_runs.values()) - 1
    for path, page in page_runs.items():
        r.set(path, {"text": str(page - offset)})


def main() -> None:
    shutil.copyfile(TEMPLATE, OUTPUT)
    with officecli.open(OUTPUT) as doc:
        r = Report(doc)
        r.set("/", {"title": f"{COURSE}中期报告：{TOPIC}", "author": MEMBERS[0][1]})
        fill_cover(r)
        restyle(r)
        contents(r)
        r.remove(CH1_PLACEHOLDERS)
        with r.section(CH1_END):
            chapter1(r)
        r.remove(CH2_PLACEHOLDERS)
        with r.section(CH2_END):
            chapter2(r)
        with r.section(CH3_END):
            chapter3(r)
        references(r)
        r.send({"command": "refresh"})
        fix_toc(r)


if __name__ == "__main__":
    main()
