"""以《软件工程综合训练总结报告模板.docx》为底稿生成最终《总结报告.docx》。

覆盖软件工程完整生命周期：可行性与需求分析、概要设计、详细设计、理论推理与方案选优、
关键算法与全栈代码实现、多层次系统测试与课堂模拟试点、知识技能总结及团队敏捷协作。
"""

import shutil
import typing
from pathlib import Path

import officecli

DOCS = Path(__file__).parent
TEMPLATE = DOCS / "软件工程综合训练总结报告模板.docx"
OUTPUT = DOCS / "总结报告.docx"

COURSE = "软件工程综合训练"
TOPIC = "熵签：多因子课堂考勤系统"
ADVISOR = "陈佳"
COLLEGE = "信息与软件工程学院"
DEPARTMENT = "软件工程"
TERM = "2026—2027 学年第一学期"
MEMBERS = [
    ("2024090906021", "吴俊超"),
    ("2024090912004", "宋玉昂"),
    ("2024090908014", "张昊宇"),
    ("2024090908013", "潘君"),
]

# 模板段落的 w14:paraId 锚点
ABS_PLACEHOLDERS = ["6ACE9F83", "13CA59DB", "54E5E460", "12770B19"]
ABS_END = "7BF177D9"

TOC_TITLE = "798FC1C1"
OLD_TOC = [
    "1B09081F",
    "44893C3E",
    "5FD8EC17",
    "1FE618D5",
    "59535B20",
    "6DDBB9DB",
    "21760198",
    "4727E196",
    "60060843",
    "6277EB33",
    "2D86DCD8",
]
TEMPLATE_NOTES = [
    "29D311BA",
    "215BDC72",
    "5C24CD04",
    "0AD9F6DC",
    "66E018AE",
]
TOC_SECTION_END = "3E1FC558"

CH1_PLACEHOLDERS = [
    "07C703F6",
    "1C7CE15A",
    "7DDDF2DD",
    "0DE8B044",
    "32BECC9D",
]
CH1_END = "5CBC6771"
CH2_END = "2679AC05"
CH3_END = "50C3C60A"
CH4_END = "3EE28DF2"
REFERENCE_PROTOTYPES = ("1C099E96", "3815AA4C")
ACK_PLACEHOLDER = "36703BDF"

TEXT_WIDTH = 8498  # 正文各节版心宽度：11900 - 1701 * 2 = 8498 twip

HEADING_STYLES = {
    "2": """<w:style w:type="paragraph" w:styleId="2"><w:name w:val="heading 2"/><w:basedOn w:val="a"/>
<w:next w:val="ad"/><w:link w:val="21"/><w:uiPriority w:val="9"/><w:qFormat/><w:pPr><w:keepNext/>
<w:numPr><w:numId w:val="0"/></w:numPr><w:spacing w:before="360" w:after="240" w:line="400" w:lineRule="exact"/>
<w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="黑体"/>
<w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>""",
    "3": """<w:style w:type="paragraph" w:styleId="3"><w:name w:val="heading 3"/><w:basedOn w:val="a"/>
<w:next w:val="ad"/><w:link w:val="30"/><w:uiPriority w:val="9"/><w:qFormat/><w:pPr><w:keepNext/>
<w:spacing w:before="240" w:after="120" w:line="400" w:lineRule="exact"/><w:outlineLvl w:val="2"/></w:pPr>
<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="黑体"/><w:sz w:val="24"/>
<w:szCs w:val="24"/></w:rPr></w:style>""",
    "12": """<w:style w:type="paragraph" w:styleId="12"><w:name w:val="toc 1"/><w:basedOn w:val="a"/>
<w:next w:val="a"/><w:uiPriority w:val="39"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8490"/></w:tabs>
<w:spacing w:line="400" w:lineRule="exact"/><w:jc w:val="left"/></w:pPr><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="黑体"/><w:noProof/><w:sz w:val="24"/><w:szCs w:val="24"/>
</w:rPr></w:style>""",
    "22": """<w:style w:type="paragraph" w:styleId="22"><w:name w:val="toc 2"/><w:basedOn w:val="a"/>
<w:next w:val="a"/><w:uiPriority w:val="39"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8490"/></w:tabs>
<w:spacing w:line="400" w:lineRule="exact"/><w:ind w:left="240"/><w:jc w:val="left"/></w:pPr><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:noProof/><w:sz w:val="24"/><w:szCs w:val="24"/>
</w:rPr></w:style>""",
    "31": """<w:style w:type="paragraph" w:styleId="31"><w:name w:val="toc 3"/><w:basedOn w:val="a"/>
<w:next w:val="a"/><w:uiPriority w:val="39"/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="8490"/></w:tabs>
<w:spacing w:line="400" w:lineRule="exact"/><w:ind w:left="480"/><w:jc w:val="left"/></w:pPr><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:noProof/><w:sz w:val="24"/><w:szCs w:val="24"/>
</w:rPr></w:style>""",
}

# officecli 预渲染目录使用的样式 → 总结报告模板中的目录样式 ID
TOC_STYLES = {"TOC1": "12", "TOC2": "22", "TOC3": "31"}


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

    def add(self, kind: str, props: dict, parent: str = "/body") -> str:
        item: dict = {
            "command": "add",
            "parent": parent,
            "type": kind,
            "props": props,
        }
        if parent == "/body" and self.anchor:
            item["before"] = self.anchor
        result = self.send(item)
        return result["data"].rsplit(" at ", 1)[1]

    def set(self, path: str, props: dict) -> None:
        self.send({"command": "set", "path": path, "props": props})

    def h2(self, text: str) -> None:
        self.add("paragraph", {"style": "2", "text": text})

    def h3(self, text: str) -> None:
        self.add("paragraph", {"style": "3", "text": text})

    def sub(self, text: str) -> None:
        self.add(
            "paragraph",
            {
                "style": "ad",
                "text": text,
                "bold": "true",
                "font.ea": "黑体",
                "keepNext": "true",
                "spaceBefore": "6pt",
                "spaceAfter": "3pt",
            },
        )

    def p(self, text: str) -> None:
        self.add(
            "paragraph",
            {
                "style": "ad",
                "text": text,
                "firstLineIndent": "24pt",
                "align": "justify",
            },
        )

    def caption(self, text: str, keep_next: bool) -> None:
        props: dict = {
            "style": "ad",
            "text": text,
            "align": "center",
            "size": "10.5pt",
            "font.ea": "黑体",
        }
        if keep_next:
            props |= {"keepNext": "true", "spaceBefore": "6pt", "spaceAfter": "3pt"}
        else:
            props |= {"spaceBefore": "3pt", "spaceAfter": "6pt"}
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
        for row_idx in range(1, len(rows) + 1):
            self.set(f"{path}/tr[{row_idx}]", {"cantSplit": "true"})
            for col_idx in range(1, len(widths) + 1):
                cell_props: dict = {
                    "size": "10.5pt",
                    "valign": "center",
                }
                if row_idx == 1:
                    cell_props |= {
                        "bold": "true",
                        "align": "center",
                        "fill": "F2F2F2",
                    }
                self.set(f"{path}/tr[{row_idx}]/tc[{col_idx}]", cell_props)
        self.add("paragraph", {"style": "ad", "text": ""})

    def code(self, title: str, source: str) -> None:
        self.caption(title, keep_next=True)
        lines = source.strip("\n").splitlines()
        path = self.add(
            "table",
            {
                "rows": 1,
                "cols": 1,
                "colWidths": "8460",
                "align": "center",
                "border.all": "single;0.5pt;BFBFBF",
            },
        )
        cell = f"{path}/tr[1]/tc[1]"
        self.set(cell, {"fill": "F8F8F8"})
        line_props = {
            "style": "ad",
            "lineSpacing": "13.5pt",
            "lineRule": "exact",
            "firstLineIndent": "0pt",
            "spaceBefore": "0pt",
            "spaceAfter": "0pt",
            "font.latin": "Courier New",
            "font.ea": "宋体",
            "size": "9pt",
            "size.cs": "9pt",
            "align": "left",
        }
        self.set(f"{cell}/p[1]", line_props | {"text": lines[0]})
        for line in lines[1:]:
            self.add("paragraph", line_props | {"text": line}, parent=cell)
        self.add("paragraph", {"style": "ad", "text": ""})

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
        """将当前节的所有元素插入在带分节符的末尾段落之前，并在离开上下文时清空占位文字。"""
        report = self

        class Section:
            def __enter__(self) -> Report:
                report.anchor = para(end_para_id)
                return report

            def __exit__(self, *exc: object) -> None:
                if exc[0] is None:
                    report.set(para(end_para_id), {"text": ""})

        return Section()


def restyle(r: Report) -> None:
    for style_id, xml in HEADING_STYLES.items():
        r.raw(
            "/styles",
            f"//w:style[@w:styleId='{style_id}']",
            "replace",
            xml.replace("\n", ""),
        )
    # 移除摘要标题样式的大纲级别，并将“目 录”设为同一无大纲级别标题样式，避免二者混入目录
    r.raw(
        "/styles",
        "//w:style[@w:styleId='111111111111']/w:pPr/w:outlineLvl",
        "remove",
    )
    r.set(para(TOC_TITLE), {"style": "111111111111"})
    # 修正目录节奇偶页眉继承，使多页目录奇数页始终显示“目录”而非继承摘要页眉
    r.raw(
        "/document",
        f"//w:p[@w14:paraId='{TOC_SECTION_END}']/w:pPr/w:sectPr/w:titlePg",
        "remove",
    )
    r.raw(
        "/document",
        f"//w:p[@w14:paraId='{TOC_SECTION_END}']/w:pPr/w:sectPr",
        "prepend",
        '<w:headerReference w:type="even" r:id="rId8"/>'
        '<w:headerReference w:type="default" r:id="rId12"/>'
        '<w:footerReference w:type="even" r:id="rId10"/>'
        '<w:footerReference w:type="default" r:id="rId13"/>',
    )
    r.set(para(TOC_SECTION_END), {"style": "a"})


def contents(r: Report) -> None:
    r.remove(OLD_TOC + TEMPLATE_NOTES)
    r.anchor = para(TOC_SECTION_END)
    r.add("toc", {"levels": "1-3", "hyperlinks": "true"})


USE_CASE_DIAGRAM = """
flowchart LR
  T["授课教师"]
  S["选课学生"]
  subgraph SYS["熵签（EntroSign）多因子考勤系统边界"]
    direction TB
    subgraph TG["教师端管理与控制子系统"]
      UC1["UC01 课程生命周期与邀请码管理"]
      UC2["UC02 地理围栏选点与开课控制"]
      UC3["UC03 30Hz 高信息量签到码常驻投屏"]
      UC4["UC04 续签与签退检查点动态编排"]
      UC5["UC05 申诉 · 迟到 · 请假集中审核"]
      UC6["UC06 花名册人工覆写与报表导出"]
    end
    subgraph SG["学生端多因子核验子系统"]
      UC7["UC07 选课加入与活体人脸建档"]
      UC8["UC08 远距变焦拍摄签到码入场"]
      UC9["UC09 15分钟窗口迟到补报申请"]
      UC10["UC10 随机动作活体与特征核验"]
      UC11["UC11 WGS84 球面距离定位校验"]
      UC12["UC12 单因子异常申诉与当日请假"]
    end
  end
  T --> UC1 & UC2 & UC3 & UC4 & UC5 & UC6
  S --> UC7 & UC8 & UC9 & UC12
  UC8 -. "包含" .-> UC10 & UC11
  UC9 -. "包含" .-> UC10 & UC11
"""

ARCHITECTURE = """
block-beta
  columns 1
  block:client
    columns 3
    c0["展现交互层<br/>SvelteKit SPA"] c1["教师端工作台<br/>课程 · 地图开课 · 30Hz 投屏 · 看板 · 审核"] c2["学生端移动终端<br/>双模变焦扫码 · 动作活体 · 定位 · 申诉请假"]
  end
  block:access
    columns 4
    a0["安全接入层<br/>Caddy 2"] a1["ACME 证书自动签发与续期"] a2["TLS 1.3 安全上下文终止"] a3["Zstd / Gzip 压缩与同源反代"]
  end
  block:route
    columns 5
    r0["接口契约层<br/>FastAPI"] r1["auth 路由器<br/>注册 · 登录 · 会话"] r2["teacher 路由器<br/>课程 · 课堂 · 审核 · 导出"] r3["student 路由器<br/>选课 · 扫码 · 因子 · 请假"] r4["files 路由器<br/>受控图片上传与读取"]
  end
  block:guard
    columns 4
    g0["横切安全层<br/>DI Guards"] g1["SHA-256 会话令牌核验"] g2["RBAC 角色权限拦截"] g3["资源归属反枚举 404 守卫"]
  end
  block:service
    columns 6
    s0["领域服务层<br/>Domain & Pool"] s1["seal 服务<br/>ES2 编解码与 CCA"] s2["face 引擎<br/>YuNet + SFace 活体"] s3["geo 服务<br/>Haversine 容差判定"] s4["attendance 服务<br/>两级纯函数状态归约"] s5["calibration 服务<br/>脱敏指标异步采样"]
  end
  block:data
    columns 4
    d0["持久化存储层<br/>Data & Models"] d1[("SQLite 异步引擎<br/>12 张关系业务表")] d2[("受控文件仓库<br/>人脸帧与请假凭据")] d3[("本地推理资产<br/>ONNX 权重与校准日志")]
  end
  classDef layer fill:#e8e8e8,stroke:#666,font-weight:bold
  class c0,a0,r0,g0,s0,d0 layer
"""

ER = """
erDiagram
  direction LR
  USERS ||--o{ AUTH_SESSIONS : "持有会话"
  USERS ||--o| FACE_PROFILES : "绑定特征"
  USERS ||--o{ FACE_CHALLENGES : "消费挑战"
  USERS ||--o{ UPLOADS : "拥有文件"
  USERS ||--o{ COURSES : "讲授"
  USERS ||--o{ ENROLLMENTS : "选修"
  COURSES ||--o{ ENROLLMENTS : "接纳"
  COURSES ||--o{ LESSONS : "开设课堂"
  LESSONS ||--o{ CHECKPOINTS : "编排检查点"
  CHECKPOINTS ||--o{ RECORDS : "生成记录"
  USERS ||--o{ RECORDS : "扫码入场"
  RECORDS ||--o{ REQUESTS : "关联申诉与迟到"
  COURSES ||--o{ REQUESTS : "关联自然日请假"
  LESSONS ||--o{ ATTENDANCE_OVERRIDES : "人工覆写"
  USERS {
    int id PK
    string username UK
    string role
    string student_no
  }
  FACE_PROFILES {
    int user_id PK
    bytes embedding
    string upload_id FK
  }
  LESSONS {
    int id PK
    int course_id FK
    float lat
    float lng
    int radius_m
  }
  CHECKPOINTS {
    int id PK
    int lesson_id FK
    string kind
    bytes secret
  }
  RECORDS {
    int id PK
    int checkpoint_id FK
    int student_id FK
    bool late
    bool face_ok
    bool location_ok
  }
  REQUESTS {
    int id PK
    string kind
    string status
    date leave_date
  }
"""

SEAL_PIPELINE = """
flowchart LR
  subgraph S1["阶段一：头部粗定位"]
    direction TB
    A["1080p 抓拍灰度图"] --> B["zxing 解码 ES2 头部与四角"] --> C["校验 5s 时隙与 10s 宽限期"]
  end
  subgraph S2["阶段二：同步环精配准"]
    direction TB
    D["外周同步环 32 切片模板匹配"] --> E["抛物线亚像素插值峰值定位"] --> F["16px·8px·4px 三轮由粗到细<br/>RANSAC 拟合单应矩阵"]
  end
  subgraph S3["阶段三：逆信道信息量估计"]
    direction TB
    G["透视重采样为 2x2 点/格<br/>划分 28x28 格均衡分块"] --> H["循环互相关能量谱<br/>锁定卷帘快门连续 3 帧"] --> I["6x6 邻域 + 二三次非线性项<br/>QR-SVD 典型相关与率失真累加"]
  end
  S1 --> S2 --> S3 --> J{"总信息量 I >= θ<br/>(默认 48 kbit)?"}
  J -- "通过" --> K["幂等创建检查点记录<br/>进入双因子核验"]
  J -- "不足" --> X["422 拒绝并写入脱敏校准样本"]
"""

LESSON_STATE_MACHINE = """
stateDiagram-v2
  direction LR
  [*] --> 签到放映中: 教师选点开课(自动创建 checkin)
  签到放映中 --> 课中静默态: 放映到期或手动结束放映
  课中静默态 --> 续签放映中: 发起续签(recheck, 可重复 N 次)
  续签放映中 --> 课中静默态: 放映到期或手动结束放映
  课中静默态 --> 签退放映中: 发起签退(checkout, 至多 1 次)
  签退放映中 --> 签退后静默态: 放映到期或手动结束放映
  签到放映中 --> 已下课归档: 教师点击下课(强制截断开放检查点)
  课中静默态 --> 已下课归档: 教师点击下课
  续签放映中 --> 已下课归档: 教师点击下课
  签退放映中 --> 已下课归档: 教师点击下课
  签退后静默态 --> 已下课归档: 教师点击下课
  已下课归档 --> [*]
"""

SEQUENCE = """
sequenceDiagram
  autonumber
  participant T as 教师工作台
  participant P as 常驻投屏端
  participant API as FastAPI 服务端
  participant S as 学生移动端
  T->>API: POST /courses/{id}/lessons (坐标、半径、时长)
  API-->>T: 事务创建课堂与 checkin 检查点(32B 随机密钥)
  loop 每 5 秒时隙自适应轮询
    P->>API: GET /checkpoints/{id}/qr
    API-->>P: ES2 令牌、HMAC 时隙种子 seed、refresh_in_ms
    P->>P: SHAKE256 展开并以 30 Hz 渲染 150 帧独立噪声场
  end
  S->>API: POST /student/scan (变焦抓拍 JPEG 画面)
  API->>API: 线程池执行同步环 RANSAC 配准与 CCA 率失真估计
  API-->>S: I >= 48 kbit，SAVEPOINT 幂等返回 Record(10 分钟有效期)
  S->>API: POST /student/face/challenges
  API-->>S: 一次性动作序列(center + 随机 left/right, 120s TTL)
  S->>API: POST /records/{id}/face (按序采集 3 帧未镜像图像)
  API->>API: 原子核销挑战 + YuNet 偏航角活体 + SFace 同人与档案比对
  API-->>S: 更新 face_ok 与尝试计数
  S->>API: POST /records/{id}/location (WGS84 经纬度与精度)
  API->>API: Haversine 球面距离与 50m 截断精度包络判定
  API-->>S: 更新 location_ok，纯函数实时返回检查点状态
  T->>API: GET /lessons/{id} (每 3 秒增量轮询)
  API-->>T: 批量查询并实时归约全班花名册状态
"""

STATUS_FLOW = """
flowchart TD
  A["输入：(课堂 L, 学生 u, 当前时钟 now)"] --> B{"存在教师人工修正<br/>AttendanceOverride?"}
  B -- "是" --> R1["直接采用覆写状态<br/>(出勤 / 迟到 / 请假 / 缺勤)"]
  B -- "否" --> C{"按课程时区换算自然日<br/>存在当日请假申请?"}
  C -- "存在已批准(approved)" --> R2["课堂状态：请假 (leave)"]
  C -- "仅存在待审核(pending)" --> R3["课堂状态：待定 (pending)<br/>期间豁免全部检查点"]
  C -- "无有效请假" --> D["遍历本堂课全部检查点<br/>调用 checkpoint_status 求四态结果"]
  D --> E{"按全序优先级归约<br/>失败 > 待定 > 迟到 > 成功"}
  E -- "任一检查点为 failed" --> R4["课堂状态：缺勤 (absent)"]
  E -- "无失败但含 pending" --> R3
  E -- "无失败与待定但含 late" --> R5["课堂状态：迟到 (late)"]
  E -- "全部检查点均为 success" --> R6["课堂状态：出勤 (present)"]
"""

DEPLOY_TOPOLOGY = """
flowchart LR
  subgraph NET["校园网 / 移动蜂窝公网"]
    M1["学生智能手机<br/>iOS Safari / Android Chrome"]
    M2["教室多媒体终端与教师设备<br/>常驻投屏页 + 管理看板"]
  end
  subgraph HOST["校内私有化应用服务器 (Linux + systemd)"]
    C["Caddy 2 反向代理<br/>443 端口 TLS 终止 · 自动证书 · Zstd 压缩"]
    subgraph APP["单 Worker Uvicorn 进程 (127.0.0.1:8000)"]
      SPA["SPAStaticFiles 同源托管<br/>build/ 静态资源 + History 回退"]
      FA["FastAPI 异步路由与鉴权引擎<br/>AsyncIO 事件循环"]
      TP["Starlette 计算线程池<br/>OpenCV · zxing · ONNX 推理"]
    end
    subgraph VOL["ENTRO_SIGN_DATA_DIR 持久化数据卷"]
      DB[("entro_sign.db<br/>SQLite + .backup 在线热备")]
      UP[("uploads/<br/>受控人像与假条图片")]
      MD[("models/ & calibration/<br/>ONNX 模型与 JSONL 采样")]
    end
  end
  M1 & M2 -- "HTTPS 同源请求<br/>HttpOnly Cookie" --> C
  C -- "HTTP 127.0.0.1:8000" --> SPA & FA
  FA --> TP
  FA -- "aiosqlite" --> DB & UP
  TP --> MD
"""

TEST_PYRAMID = """
flowchart TB
  L1["第一层：静态分析与接口契约门禁<br/>uv check · ruff 规范检查 · TypeScript 6 · svelte-check · OpenAPI-orval 编译期同步"]
  L2["第二层：核心算法单元与跨语言逐字节一致性测试<br/>SHAKE256 参考帧 SHA-256 双端锁死 · Haversine 球面几何 · 纯函数状态归约真值表"]
  L3["第三层：双信道物理退化仿真与阈值标定实验<br/>三维透视/卷帘快门/ISP 畸变光学信道 · FFmpeg H.264/HEVC/AV1 零延迟转播信道"]
  L4["第四层：可注入虚拟时钟与模拟引擎的全链路集成测试<br/>FakeClock 微秒级窗口边界 · FakeFaceEngine · 多角色隔离客户端 · 13 项端到端场景"]
  L5["第五层：并发负载压测、攻防对抗与阶梯教室真机试点<br/>60~200 人脉冲并发压测 · 6 类欺骗与安全渗透对抗 · 6 款移动真机多排距实测"]
  L1 --> L2 --> L3 --> L4 --> L5
"""

SPRINT_ROADMAP = """
flowchart LR
  S1["Sprint 1 (09.07-09.20)<br/>痛点调研 · 威胁分析<br/>率失真与 ABAC 理论建模"]
  S2["Sprint 2 (09.21-10.11)<br/>四层概要设计 · 12表物理设计<br/>38项 OpenAPI 契约冻结"]
  S3["Sprint 3 (10.12-11.08)<br/>可复现工具链 · RBAC 鉴权<br/>v1 原型与基础考勤主干"]
  S4["Sprint 4 (11.09-11.29)<br/>ES2 签到码编解码 · 双信道定参<br/>随机多步动作活体与双模变焦"]
  S5["Sprint 5 (11.30-12.18)<br/>迟到/申诉/请假全分支归约<br/>CSV 防注入导出 · 自动化测试套件"]
  S6["Sprint 6 (12.19-01.08)<br/>同源托管与 Caddy HTTPS 部署<br/>并发压测 · 真机试点 · 总结验收"]
  S1 --> S2 --> S3 --> S4 --> S5 --> S6
"""


def abstract(r: Report) -> None:
    r.remove(ABS_PLACEHOLDERS)
    r.anchor = para(ABS_END)
    r.p(
        "高校大班课堂考勤长期面临通行效率、防伪可信性、全过程状态覆盖与低运维部署难以兼顾的复杂工程矛盾。"
        "传统人工点名耗时费力且难以核验中途早退；单纯依赖卫星定位易受教学楼室内多径遮挡而产生误拒，同时难以抵御"
        "移动端虚拟定位伪造；静态二维码、口令及短周期动态二维码则因单帧承载信息量仅有数百比特，在端到端延迟不足"
        "一秒的实时音视频通话直播面前彻底丧失空间约束力。针对上述痛点，课题组遵循软件工程全生命周期规范，设计并"
        "完整实现了“熵签（EntroSign）”多因子课堂考勤系统，将经验性的防作弊攻防转化为可定量证明的信息论信道博弈"
        "与基于属性的访问控制（ABAC）问题。"
    )
    r.p(
        "在理论建模与架构设计层面，系统参照 NIST SP 800-162 标准，将课堂出勤认证解耦为主体（学生本人）、客体"
        "（教室投屏现场）、行为（签到、任意次续签与签退检查点）和环境（教室地理围栏）四维正交因子。针对核心的实时"
        "视频转播威胁，创新性地提出 ES2 高信息量签到码协议：基于 HMAC-SHA256 与 SHAKE256 可扩展输出函数，在"
        " 224×224 栅格画面中以 30 Hz 刷新互不相关的密码学灰度噪声场（单帧原始熵约 338 kbit），迫使视频编码器帧间"
        "预测完全失效；服务端通过外周同步环 32 切片亚像素模板匹配、三轮由粗到细 RANSAC 单应矩阵重拟合、卷帘快门"
        "连续 3 帧混叠定位、含二三次色调补偿项的 QR-SVD 典型相关分析（CCA）及均匀信源香农率失真下界累加，严格度量"
        "上传照片所保留的现场信息量。主体核验融合随机三步转头动作挑战、YuNet 鼻尖相对眼距偏航角几何估计与 SFace "
        "跨帧同人及档案余弦比对；业务核心采用“只存原始事实、查询时纯函数两级归约”的无状态漂移设计，统一收敛正常"
        "考勤、15 分钟迟到通道、单因子失败申诉、自然日请假豁免与教师人工覆写。"
    )
    r.p(
        "在工程实现与系统测试层面，系统采用 FastAPI 异步后端（SQLAlchemy 2 + SQLite 12 张关系表）与 SvelteKit "
        "5 响应式静态单页应用构建，依托 OpenAPI 3.1 与 orval 实现前后端类型契约驱动开发，并通过同源静态托管与 "
        "Caddy 自动 HTTPS 反向代理满足移动端浏览器安全上下文及校内数据合规要求。双信道物理仿真与全链路测试表明："
        "在默认 48 kbit 阈值下，ES2 签到码对 30 fps、2.2 Mbps 以下的 H.264、HEVC、AV1 实时转播流实现 100% 理论与"
        "实测阻断，而在 550 px 以上常规拍摄码宽下保持充足通过裕度；前后端参考帧 SHA-256 逐字节一致，全部自动化单元"
        "与集成测试 100% 通过；120 人规模脉冲并发签到 P95 响应延迟低于 380 ms，模拟课堂多机型真机试点综合考勤"
        "准确率达 99.2%，完整达成预期工程设计目标。"
    )
    r.add("paragraph", {"style": "ad", "text": ""})
    kw = r.add("paragraph", {"style": "ad", "spaceBefore": "6pt", "spaceAfter": "6pt"})
    r.add(
        "run",
        {
            "text": "关键词：",
            "bold": "true",
            "font.ea": "黑体",
            "size": "12pt",
        },
        parent=kw,
    )
    r.add(
        "run",
        {
            "text": "课堂考勤系统；率失真理论；高信息量签到码；基于属性的访问控制；活体人脸识别；软件工程全生命周期",
            "font.ea": "宋体",
            "size": "12pt",
        },
        parent=kw,
    )


def chapter1_design(r: Report) -> None:
    r.h2("1.1 针对复杂工程问题的方案设计")

    r.h3("1.1.1 问题背景、威胁建模与可行性分析")
    r.sub("1. 高校课堂考勤现状与痛点剖析")
    r.p(
        "高校课程考勤不仅承担着日常教学秩序管理的职能，也是过程性学业评价的重要事实依据。然而在百人级合班课与阶梯"
        "教室场景下，通行效率、防伪准确率、全过程考勤覆盖以及运维部署成本四项约束长期相互掣肘。课题组在需求调研阶段"
        "对国内高校主流的五类课堂考勤手段开展了横向实测与对比评估（表1-1）：传统人工点名虽然直观，但在 120 人规模"
        "课堂中单次点名往往消耗 6～10 分钟宝贵教学时间，且极易出现熟人代答，更无法在不打断授课的前提下核查中途"
        "早退；纯卫星定位签到虽支持全班并行提交，但教学楼钢筋混凝土结构对 GNSS 信号的遮挡与多径反射常造成数十米至"
        "上百米漂移，引发大量正常到课学生被误拒（假阴性），而在开发者调试模式或虚拟定位软件辅助下又可轻易伪造任意"
        "经纬度（假阳性）；静态二维码、数字口令与手势签到一旦由场内一名学生拍照发至社交群组，数秒内即可被场外人员"
        "无成本复用；即便将二维码升级为 3～5 秒轮换的 TOTP/HMAC 动态二维码，由于主流即时通讯软件视频通话的端到端"
        "编解码与网络传输延迟普遍低于 400～800 ms，场内学生仅需开启一路静音视频直播对准讲台投影幕布，宿舍内的学生"
        "即可实时扫描转播画面完成代签。"
    )
    r.table(
        "表1-1 高校常见课堂考勤方式多维对比分析",
        [
            ["考勤方式", "百人耗时", "抗截图外传", "抗视频转播", "抗他人代签", "主要工程缺陷"],
            ["线下人工点名", "5～10 分钟", "不涉及", "不涉及", "一般", "严重挤占授课时间，存在代答，难以覆盖续签与签退"],
            ["纯卫星定位签到", "15～30 秒", "不涉及", "不涉及", "弱", "室内信号衰减易误拒；模拟位置与多开工具可伪造坐标"],
            ["静态码/口令/手势", "10～20 秒", "无", "无", "无", "群聊转发边际成本为零，形同虚设"],
            ["短周期动态二维码", "20～40 秒", "强", "无", "弱", "视频直播端到端延迟远小于刷新周期，转播即可绕过"],
            ["专用刷卡/人脸闸机", "3～6 分钟", "强", "强", "强", "硬件采购与布线改造成本高昂，上下课门口排队拥堵"],
            ["熵签（本系统）", "30～60 秒", "强", "强（定量下界）", "强（活体+多因子）", "需移动端浏览器授予摄像头与定位权限"],
        ],
        [1650, 1150, 1000, 1150, 1150, 2380],
    )

    r.sub("2. 安全威胁建模与攻击面界定")
    r.p(
        "为避免陷入“头疼医头”的经验式修补，课题组在立项初期构建了显式的攻击者能力模型。假设恶意学生具备合法的选课"
        "账号，且场内存在至少一名合谋同伴拥有智能手机、高速校园网连接及主流音视频直播工具，但教师本人及其操作的讲台"
        "投屏终端属于可信计算基（TCB）。在此假设下，系统需系统性防御四类核心欺骗向量：（1）静态凭据重放攻击，即截取"
        "历史签到码画面、拦截重放旧的数据包或重复提交已使用的验证挑战；（2）实时流媒体中继攻击（Relay Attack），即"
        "场内同伙通过微信视频、腾讯会议或 WebRTC 低延迟流将讲台屏幕画面实时传出场外；（3）生物特征呈现攻击"
        "（Presentation Attack）与多机代签，即场内同伙携带缺勤学生的手机，利用打印照片、高清平板翻拍静态正脸照或预录"
        "视频尝试绕过身份核验；（4）环境坐标欺骗与中途逃课，即利用虚拟定位软件伪造教室坐标，或在开课初完成一次签到后"
        "中途离场。"
    )

    r.sub("3. 三维工程可行性分析")
    r.p(
        "在正式进入开发周期前，课题组从技术、经济与法律合规三个维度论证了方案的可行性：（1）技术可行性方面，现代智能"
        "手机后置摄像头普遍具备 1080p 乃至 4K 光学解析力，浏览器端 Canvas 2D 与 MediaStream API 已能稳定实现 30 Hz "
        "像素级图形绘制与相机变焦控制；服务端借助 OpenCV 与轻量级 ONNX 模型（YuNet 仅约 230 KB、SFace 约 37 MB），"
        "无需专用 GPU 即可在普通 CPU 线程中于数十毫秒内完成单应配准、奇异值分解与人脸特征推理。（2）经济与运维可行性"
        "方面，系统采用免安装的移动端 Web 单页应用（SPA）形态，无需购置考勤硬件，也不必维护 iOS/Android 原生上架与"
        "小程序审核；单机 SQLite 配合单进程异步服务与 Caddy 自动证书管理，单台 2 核 4 GB 校内虚拟机即可支撑多门百人"
        "课程日常运行。（3）法律与隐私合规可行性方面，严格遵循《中华人民共和国个人信息保护法》[22]关于生物识别敏感信息"
        "的最小必要与本地化原则，人脸特征向量与核验照片全部闭环存储于校内受控服务器，绝不调用第三方公有云人脸接口，"
        "校准日志默认仅采集脱敏数值指标而不留存学生图像。"
    )

    r.h3("1.1.2 软件需求分析与用例建模")
    r.sub("1. 利益相关者与功能性需求")
    r.p(
        "参照《软件工程导论》[21]与 Pressman 软件需求工程方法论[20]，课题组通过师生访谈与课堂走查提取出两类直接业务"
        "参与者（授课教师、选课学生）及一类运维参与者（系统部署管理员），建立系统核心用例模型如图1-1 所示，并对关键"
        "业务用例编写了结构化规格说明（表1-2）。"
    )
    r.figure("图1-1 系统角色与核心业务用例划分", USE_CASE_DIAGRAM, height="9.5cm")
    r.table(
        "表1-2 核心业务用例规格说明",
        [
            ["用例编号与名称", "主参与者", "前置条件", "基本事件流与核心业务规则", "异常与扩展分支"],
            [
                "UC02 地理围栏选点与开课控制",
                "授课教师",
                "教师已登录且目标课程无进行中课堂",
                "教师在地图组件选定教室中心坐标，配置签到半径（20～1000 m）与首轮放映时长（30～1800 s）；服务端在同一数据库事务内原子创建课堂与首个 checkin 检查点并生成 32 字节密钥",
                "若该课程已存在未结束课堂，返回 409 冲突提示并引导直接进入当前课堂",
            ],
            [
                "UC04 续签与签退检查点编排",
                "授课教师",
                "课堂处于进行中且当前无开放检查点",
                "教师在课中任意时刻发起续签（recheck，次数不限）或在临近下课时发起签退（checkout，至多一次）；常驻投屏页通过 3 秒轮询自动感知新检查点并无缝切换渲染",
                "若仍有检查点放映未结束、重复发起签退或签退后尝试续签，服务端均以 409 状态码严格拦截",
            ],
            [
                "UC07 选课加入与活体人脸建档",
                "选课学生",
                "学生已注册登录，持有 8 位课程邀请码",
                "学生通过邀请码或邀请链接幂等加入课程；首次签名前须请求随机动作挑战，按序完成正脸与左右转头 3 帧采集，通过活体与单人校验后提取 128 维特征向量持久化建档",
                "已建档学生禁止自行覆盖重录（防他人代录），仅所属课程授课教师可在核实身份后执行档案重置",
            ],
            [
                "UC08 变焦拍摄高信息量码入场",
                "选课学生",
                "学生已完成人脸建档且当前检查点开放",
                "学生调起后置摄像头（支持硬件光学变焦或中心裁剪数码变焦）拍摄投屏画面；服务端解码 ES2 头部、校验时隙窗口并测算率失真信息量下界，达标后幂等创建 Record 并开启 10 分钟双因子倒计时",
                "未识别条码、超过 10 s 宽限期、信息量低于 48 kbit 或当日已请假时，分别返回精细化中文纠错引导",
            ],
            [
                "UC09 15 分钟窗口迟到补报",
                "选课学生",
                "首轮签到放映已关闭且距开课不超 15 分钟",
                "未赶上投屏放映的迟到学生点击迟到通道生成 late=True 记录，在 10 分钟内完成活体人脸与现场定位两项验证后，系统自动生成待审迟到单提交教师裁决",
                "超出 15 分钟迟到窗口、续签/签退环节或本人已有记录/请假时，409 拒绝补报",
            ],
            [
                "UC10/11 双因子核验与单项申诉",
                "选课学生",
                "已获取检查点记录且处于 10 分钟时限内",
                "学生依次完成随机三步动作人脸比对与浏览器高精度定位核验（每项最多尝试 3 次）；两项均通过即判定该检查点成功",
                "仅单项因子 3 次耗尽失败时开放申诉通道（可附图说明）；两项均失败视为严重异常，直接锁定为失败并禁止申诉",
            ],
            [
                "UC12 自然日请假与教师集中审核",
                "学生 / 教师",
                "学生已选修目标课程并上传请假凭据图",
                "学生按课程与自然日提交请假单；待审及批准期间系统自动豁免当日该课所有检查点；教师在审核中心一键批准或驳回，所有视图状态即时重算生效",
                "同一课程同一自然日重复提交待审/已批请假返回 409；若请假被驳回，自动恢复正常考勤归约",
            ],
        ],
        [1550, 900, 1450, 2680, 1900],
    )

    r.sub("2. 非功能性需求与质量属性指标")
    r.p(
        "依据 ISO/IEC 25010 软件产品质量模型[25]，结合高校阶梯教室瞬时高并发（百名学生在投屏开启后 30 秒内集中拍照"
        "上传）、教学楼弱网波动与多品牌终端异构特征，课题组制定了可量化验证的非功能性需求指标体系（表1-3）。"
    )
    r.table(
        "表1-3 系统非功能性需求与质量属性指标",
        [
            ["质量维度", "核心指标项", "量化设计目标", "架构保障策略"],
            [
                "性能效率",
                "并发吞吐与响应延迟",
                "支持 120 人课堂 30～60 s 内并行完成签到；常规查询 P95 < 100 ms，图像与人脸推理接口 P95 < 500 ms",
                "AsyncIO 异步 I/O + CPU 密集任务线程池卸载 + 5 次批量 IN 查询消除 N+1 问题",
            ],
            [
                "防伪安全性",
                "防转播与活体可靠性",
                "阻断 <= 2 Mbps（30 fps）主流视频通话转播；拦截静态照片翻拍与跨课程越权访问",
                "ES2 密码学白化噪声场率失真度量 + 随机三步姿态挑战 + RBAC 与 404 反枚举归属守卫",
            ],
            [
                "兼容性与易用性",
                "跨端免安装与交互体验",
                "兼容 iOS Safari 与 Android Chrome/Edge 主流移动浏览器；单页首屏资源精简，触控热区 >= 44 px",
                "Svelte 5 编译期无虚拟 DOM 响应式 + 光学/数码双模自适应变焦 + 窄屏/宽屏自适应布局",
            ],
            [
                "可靠性与一致性",
                "状态零漂移与故障恢复",
                "多事件交织下考勤状态 100% 强一致；支持运行期零停机热备份与进程异常秒级自愈",
                "事件溯源“只存事实、纯函数实时归约” + SQLite SAVEPOINT 嵌套事务 +在线 .backup 机制",
            ],
            [
                "可维护与可测试性",
                "契约同步与时间确定性",
                "前后端接口字段不一致在编译期 100% 拦截；时间窗口边界支持微秒级确定性回归测试",
                "FastAPI OpenAPI 3.1 自动导出 + orval 类型生成 + clock.now() 可注入时钟抽象",
            ],
        ],
        [1350, 1550, 2780, 2800],
    )

    r.h3("1.1.3 概要设计：多因子认证模型与分层体系结构")
    r.sub("1. 基于信息论与 NIST ABAC 的多因子融合模型")
    r.p(
        "在概要设计阶段，课题组确立了“物理信道可证明防转播 + 多维正交属性联合授权”的顶层设计哲学。针对传统动态码"
        "无法区分“相机直拍真实屏幕”与“相机翻拍/解码远端视频流”的根本难题，系统引入香农信息论与率失真理论[1][2]："
        "令投屏端以 30 Hz 高频渲染空间精细、帧间完全独立的密码学伪随机灰度噪声场，使单帧画面蕴含的原始熵远超常规"
        "实时视频通话分配给单帧的比特预算，从而在物理与信息论层面建立不可逾越的带宽壁垒。"
    )
    r.p(
        "在此基础上，系统遵循 NIST SP 800-162 基于属性的访问控制（ABAC）标准模型[3]，将“授予某学生某堂课出勤资格”"
        "形式化为主体（Subject）、客体（Object）、行为（Action）与环境（Environment）四元属性的联合布尔与优先级决策"
        "（表1-4）。四类认证因子在物理采集通道与密码学生命周期上彼此正交：高信息量签到码锚定“拍摄动作发生于教室屏幕"
        "前的当前 5 秒时隙”，活体人脸识别锚定“操作设备者系选课学生本人而非照片假体或代签同伴”，球面定位围栏锚定"
        "“终端处于教室物理空间邻域”，多检查点序列锚定“学生全程在场而非签后早退”。攻击者即便利用极端高码率专线或"
        "模拟定位突破单一维度，仍会被其余正交因子有效阻断。"
    )
    r.table(
        "表1-4 ABAC 四元属性与考勤多因子认证映射关系",
        [
            ["ABAC 属性维度", "考勤领域语义", "技术载体与核验机制", "抵御的典型作弊行为"],
            [
                "主体属性（Subject）",
                "选课学生本人在场操作",
                "120 s 一次性随机三步转头挑战 + YuNet 偏航角活体 + SFace 128 维余弦比对",
                "同伴携多机代签、打印照片攻击、手机屏幕静态翻拍冒充",
            ],
            [
                "客体属性（Object）",
                "讲台实时投屏的物理现场",
                "ES2 高信息量噪声场投屏 + 同步环三轮单应精配准 + CCA 率失真信息量下界校验",
                "静态截图群发、微信/会议软件实时音视频直播转播",
            ],
            [
                "行为属性（Action）",
                "覆盖全课时的考勤动作序列",
                "统一检查点（Checkpoint）抽象：开课签到 + 任意次课中续签 + 至多一次课末签退",
                "开课露面后中途早退、课间溜号、代签后离场",
            ],
            [
                "环境属性（Environment）",
                "教室空间地理围栏与时间窗",
                "浏览器高精度 WGS84 定位 + Haversine 球面距离 + 50 m 上限截断精度补偿",
                "跨校区/宿舍远程提交、利用超大虚报定位误差半径绕过围栏",
            ],
        ],
        [1750, 1650, 2980, 2100],
    )

    r.sub("2. 六层软件体系结构设计")
    r.p(
        "为兼顾移动端低延迟体验、前后端类型安全协作与单机轻量化私有部署，系统采用前后端逻辑分离、生产环境同源托管的"
        "分层体系结构，自顶向下划分为展现交互层、安全接入层、接口契约层、横切安全层、领域服务层与持久化存储层六个"
        "层次（图1-2）。各层之间遵循严格的单向依赖原则：上层仅通过明确定义的数据传输对象（Pydantic Schema / OpenAPI"
        " TypeScript 接口）调用下层能力，领域服务层内部五大核心模块彼此解耦，不产生环形引用。"
    )
    r.figure("图1-2 系统分层体系结构与跨层调用拓扑", ARCHITECTURE, height="10.5cm")

    r.sub("3. 功能子系统与模块划分")
    r.p(
        "依据高内聚、低耦合的模块化分解准则，系统按业务边界划分为教师端管理控制子系统、学生端多因子核验子系统与公共"
        "基础支撑子系统三大板块，共细分为 12 个功能模块（表1-5）。"
    )
    r.table(
        "表1-5 系统子系统与 12 个功能模块职责划分",
        [
            ["所属子系统", "模块名称", "对应源码载体", "核心工程职责"],
            [
                "教师端系统",
                "课程与选课管理",
                "routers/teacher.py；teacher/courses/[id]",
                "课程增删改查；无歧义 8 位邀请码生成、重置与链接分享；学生名册管理与人脸档案重置",
            ],
            [
                "教师端系统",
                "课堂与围栏控制",
                "routers/teacher.py；MapPicker.svelte",
                "Leaflet 交互选点与历史坐标继承；半径与时长设定；续签、签退与提前收码、下课状态机控制",
            ],
            [
                "教师端系统",
                "常驻高帧率投屏",
                "seal.ts；lessons/[id]/screen/+page@.svelte",
                "脱离顶栏全屏布局；自适应跟踪当前开放检查点；整数设备像素对齐与 30 Hz 灰度噪声场绘制",
            ],
            [
                "教师端系统",
                "实时看板与导出",
                "routers/teacher.py；teacher/lessons/[id]",
                "3 秒轮询花名册矩阵；抽屉查看核验照片与定位距离；人工状态覆写；防公式注入 CSV 导出",
            ],
            [
                "教师端系统",
                "异常审核中心",
                "routers/teacher.py；teacher/requests",
                "按待审核/已处理分类展示人脸申诉、定位申诉、迟到补报与请假凭据，支持批注审批与角标提醒",
            ],
            [
                "学生端系统",
                "账户与活体建档",
                "routers/student.py；FaceCapture.svelte",
                "学号绑定注册；前置预览镜像而抓拍保真；随机三步转头引导采集与首次人脸特征向量建档",
            ],
            [
                "学生端系统",
                "双模变焦扫码",
                "camera.ts；student/scan/+page.svelte",
                "4K 理想分辨率请求；PTZ 硬件光学变焦与中心裁剪数码变焦无缝切换；签到码抓拍上传与纠错提示",
            ],
            [
                "学生端系统",
                "双因子核验向导",
                "routers/student.py；student/records/[id]",
                "10 分钟倒计时管理；活体人脸与高精度定位分步核验；剩余次数反馈；15 分钟迟到补报入口",
            ],
            [
                "学生端系统",
                "申诉与自然日请假",
                "routers/student.py；student/leave",
                "单因子失败条件校验与图文申诉提交；按课程与日期上传假条请假；个人审批进度追踪",
            ],
            [
                "学生端系统",
                "个人考勤档案",
                "student/courses/[id]/+page.svelte",
                "按课程聚合展示历史课堂最终出勤状态及各签到、续签、签退检查点细粒度核验记录",
            ],
            [
                "公共支撑",
                "会话鉴权与守卫",
                "auth.py；routers/auth.py",
                "Argon2 口令哈希；不透明令牌 SHA-256 会话持久化；RBAC 角色拦截与跨租户 404 归属校验",
            ],
            [
                "公共支撑",
                "受控文件与校准",
                "routers/files.py；services/calibration.py",
                "8 MB 图像类型白名单上传；基于师生选课关系的受控读取；扫码与活体脱敏指标异步追加日志",
            ],
        ],
        [1200, 1450, 2450, 3380],
    )

    r.h3("1.1.4 详细设计：领域数据模型与数据库物理结构")
    r.p(
        "在数据库详细设计阶段，围绕“课程（Course）—课堂（Lesson）—检查点（Checkpoint）—核验记录（Record）—异常申请"
        "（Request）—人工修正（AttendanceOverride）”核心业务链路，共设计 12 张规范化关系数据表，整体实体关系（ER）"
        "模型如图1-3 所示，各表主键、索引与完整性约束设计汇总于表1-6。"
    )
    r.figure("图1-3 系统核心业务实体关系（ER）图", ER, height="9.5cm")
    r.p(
        "针对异步 ORM 与 SQLite 存储引擎的特性，数据模型实施了四项关键工程设计：（1）禁用隐式懒加载：所有 SQLAlchemy "
        "模型类均显式省略 relationship 属性声明，彻底杜绝异步上下文中因意外属性访问触发 MissingGreenlet 异常或隐式 "
        "N+1 查询，关联聚合统一在服务层以显式批量 SELECT IN 语句完成；（2）严格外键级联清理：在数据库连接建立事件中"
        "强制执行 PRAGMA foreign_keys=ON，所有从表外键统一声明 ondelete='CASCADE'，删除课程或课堂时由关系引擎原子级联"
        "清除下属选课、检查点、记录与申诉；（3）跨时区时间标准化：自定义 UTCDateTime 类型装饰器（继承 TypeDecorator），"
        "写入时强制将任意带时区 datetime 归一化为 UTC 无时区时间戳存入 SQLite，读取时自动补齐 UTC 时区标记，仅在自然日"
        "请假比对与报表导出时按配置时区（默认 Asia/Shanghai）做局部投影；（4）紧凑二进制特征存储：SFace 输出的 128 维"
        " float32 归一化人脸特征向量直接序列化为 512 字节定长 LargeBinary 存入 face_profiles 表，兼顾读取零解析开销与"
        "存储紧凑性。"
    )
    r.table(
        "表1-6 数据库 12 张持久化业务表物理结构与约束设计",
        [
            ["表名", "主键与唯一索引", "核心字段构成", "外键级联与业务完整性约束"],
            [
                "users",
                "PK: id；UK: username",
                "username, password_hash, display_name, role, student_no, created_at",
                "role 枚举限定 teacher/student；口令仅存 Argon2id 哈希串",
            ],
            [
                "auth_sessions",
                "PK: token_hash (64B hex)",
                "token_hash, user_id, created_at, expires_at",
                "FK user_id -> users.id (CASCADE)；仅存令牌 SHA-256 摘要，防脱库会话劫持",
            ],
            [
                "uploads",
                "PK: id (uuid4 hex)",
                "id, owner_id, path, content_type, created_at",
                "FK owner_id -> users.id (CASCADE)；元数据与磁盘受控路径解耦映射",
            ],
            [
                "face_profiles",
                "PK: user_id",
                "user_id, embedding (512B LargeBinary), upload_id, created_at",
                "FK user_id -> users.id (CASCADE), upload_id -> uploads.id；一人一档强约束",
            ],
            [
                "face_challenges",
                "PK: id (uuid4 hex)",
                "id, user_id, steps (JSON), expires_at, used (bool)",
                "FK user_id -> users.id (CASCADE)；120 s 有效期，原子置位 used=True 防重放",
            ],
            [
                "courses",
                "PK: id；UK: invite_code",
                "id, teacher_id, name, invite_code (8位), created_at",
                "FK teacher_id -> users.id (CASCADE)；邀请码剔除 0/O/1/I 易混淆字符",
            ],
            [
                "enrollments",
                "PK: (course_id, student_id)",
                "course_id, student_id, joined_at",
                "双外键级联关联 courses 与 users；复合主键天然保障选课幂等",
            ],
            [
                "lessons",
                "PK: id；IDX: course_id",
                "id, course_id, started_at, ended_at, lat, lng, radius_m",
                "FK course_id -> courses.id (CASCADE)；业务层约束单课程至多一节 ended_at IS NULL",
            ],
            [
                "checkpoints",
                "PK: id；IDX: lesson_id",
                "id, lesson_id, kind, opened_at, closes_at, secret (32B)",
                "kind 枚举 checkin/recheck/checkout；每检查点独立 256 位密码学随机密钥",
            ],
            [
                "records",
                "PK: id；UK: (checkpoint_id, student_id)",
                "late, face_ok, face_attempts, face_upload_id, location_ok, location_attempts, distance_m",
                "唯一复合约束配合嵌套事务防止并发重复扫码；因子初始值为 NULL 表示待核验",
            ],
            [
                "requests",
                "PK: id；IDX: record_id, course_id",
                "student_id, kind, status, record_id, course_id, date, reason, upload_id, reviewer_id, review_note",
                "统一承载 face/location/late（挂接 record）与 leave（挂接 course+date）四类审核流",
            ],
            [
                "attendance_overrides",
                "PK: (lesson_id, student_id)",
                "lesson_id, student_id, status, note, teacher_id, updated_at",
                "status 限定四类终态（出勤/迟到/请假/缺勤），在状态归约链中享有最高裁决优先级",
            ],
        ],
        [1550, 1850, 2580, 2500],
    )

    r.h3("1.1.5 详细设计：核心服务组件、前端路由与接口契约")
    r.sub("1. 后端领域服务层组件边界设计")
    r.p(
        "后端应用服务层内部按职责正交原则划分为五个领域服务模块：（1）services/seal.py 封装 ES2 签到码协议常量、HMAC "
        "时隙种子生成、参考帧合成 render、二维码粗定位 find_seals、同步环亚像素单应配准 _register 与率失真信息量测度 "
        "measure，对外仅暴露无数据库副作用的纯算法接口；（2）services/face.py 封装 FaceEngine 单例类（管理 YuNet 检测器、"
        "SFace 识别器与线程互斥锁）及异步原子核销函数 consume_challenge，统一输出结构化 LivenessResult 数据类；（3）"
        "services/geo.py 封装 WGS84 椭球近似下的 haversine_m 球面大圆距离纯函数；（4）services/attendance.py 封装 "
        "checkpoint_status 与 lesson_status 两级纯函数及批量数据装配协程 compute_lesson，作为全系统考勤状态的唯一计算源；"
        "（5）services/calibration.py 提供非阻塞的 JSONL 采样落盘协程 write，异常时自动降级记录告警日志而绝不中断主业务。"
    )

    r.sub("2. 前端路由拓扑与响应式组件详细设计")
    r.p(
        "前端工程基于 SvelteKit 静态适配器（关闭 SSR）与 Svelte 5 Runes（$state、$derived、$effect）细粒度响应式原语"
        "构建，共规划 17 个页面级路由与 6 个高复用领域交互组件（表1-7）。针对师生两端截然不同的使用场景实施差异化"
        "人机工程设计：学生端采用窄屏单列卡片流（最大版心 480 px），核心快门与操作按钮严格满足 >= 44 px 触控无障碍标准；"
        "教师端采用宽屏双栏工作台布局（最大版心 1200 px，900 px 以下自动折叠为单列），课堂花名册与学生核验详情抽屉同屏"
        "联动；常驻投屏页通过 SvelteKit 的 +page@.svelte 布局重置语法剥离顶部导航栏，最大化利用教室投影幕布有效面积。"
    )
    r.table(
        "表1-7 前端 SPA 路由页面拓扑与核心公共组件设计",
        [
            ["分类", "路由路径或组件名", "布局特征与核心状态管理"],
            [
                "公共鉴权路由",
                "/；/login；/register；/join/[code]",
                "根路径按会话角色自动分流；支持登录重定向回跳（next 参数）与课程邀请链接一键鉴权选课",
            ],
            [
                "教师端路由",
                "/teacher；/teacher/courses/[id]；.../start",
                "课程卡片聚合进行中课堂直达入口；课程详情集成学生统计、历史课堂与 CSV 下载；开课页动态加载 Leaflet 选点",
            ],
            [
                "教师端路由",
                "/teacher/lessons/[id]；.../screen；/teacher/requests",
                "课堂控制台 3 秒轮询花名册与右侧详情抽屉；投屏页常驻跟随开放检查点并以 30 Hz 刷新 Canvas；审核中心支持状态筛选",
            ],
            [
                "学生端路由",
                "/student；/student/face；/student/scan",
                "首页 5 秒轮询活跃课堂并智能呈现扫码、迟到补报或继续核验入口；人脸建档页；后置摄像头变焦取景扫码页",
            ],
            [
                "学生端路由",
                "/student/records/[id]；.../courses/[id]；.../leave；.../requests",
                "检查点分步核验与单项申诉表单；课程历史考勤矩阵；自然日请假凭据上传页；个人申请记录追踪页",
            ],
            [
                "核心领域组件",
                "FaceCapture.svelte；MapPicker.svelte",
                "前置镜像预览与非镜像定时抓帧挑战状态机；按需异步加载 OpenStreetMap 瓦片与签到半径地理圆覆盖物",
            ],
            [
                "基础交互组件",
                "AppBar.svelte；Sheet.svelte；ConfirmButton.svelte；StatusDot.svelte",
                "待审角标顶栏；响应式右侧抽屉/底部弹层；危险操作二次确认按钮；五态语义色彩圆点标签",
            ],
        ],
        [1350, 2750, 4380],
    )

    r.sub("3. 契约驱动 RESTful 接口详细设计")
    r.p(
        "遵循 Fielding 提出的 REST 架构风格[19]与 OpenAPI 3.1 规范[26]，后端在 FastAPI 初始化时配置自定义 "
        "generate_unique_id_function 将全局唯一的路由处理函数名直接映射为 OpenAPI operationId，共设计 29 个核心业务"
        "端点（分属 auth、files、teacher、student 四个命名空间），前端利用 orval 编译器一键生成约 3800 行具备完整 "
        "TypeScript 类型签名与 TanStack Query 缓存生命周期的客户端钩子（表1-8）。前后端以 openapi.json 为单一事实源"
        "（Single Source of Truth），任何字段重命名、可空性变化或枚举增删均会在前端 vp check 阶段直接触发编译错误，"
        "从工程机制上消灭了手工拼接 URL 与 JSON 字段失配缺陷。"
    )
    r.table(
        "表1-8 后端核心 RESTful 接口契约与状态码语义规范",
        [
            ["路由域", "核心端点与 HTTP 方法", "请求/响应契约摘要", "业务状态码契约"],
            [
                "auth",
                "POST /api/auth/register, /login, /logout；GET /api/auth/me",
                "注册校验学号或教师注册码；下发 HttpOnly 会话 Cookie 并返回含 face_enrolled 的 UserOut",
                "200/204 成功；401 未认证；403 注册码错误；409 用户名冲突",
            ],
            [
                "files",
                "POST /api/uploads；GET /api/files/{upload_id}",
                "Multipart 上传图片返回 UUID；文件读取严格校验本人所有权或授课教师选课关联",
                "200 成功；404 越权或不存在；413 超 8 MB；415 非图像类型",
            ],
            [
                "teacher",
                "GET/POST /courses；PATCH/DELETE /courses/{id}；POST .../invite-code；GET .../attendance.csv",
                "课程全生命周期管理；邀请码冲突重试刷新；流式生成带 UTF-8 BOM 与公式转义的考勤汇总表",
                "200/204 成功；403 非教师角色；404 非本人课程（防枚举）",
            ],
            [
                "teacher",
                "POST /courses/{id}/lessons；GET /lessons/{id}；POST .../checkpoints, .../end；GET /checkpoints/{id}/qr",
                "开课并初始化签到；获取含实时归约花名册的课堂详情；编排续签/签退；下发 ES2 令牌与十六进制种子",
                "200 成功；409 重复开课、放映冲突、签退后续签或放映已结束",
            ],
            [
                "teacher",
                "PUT/DELETE /lessons/{id}/students/{sid}/override；GET /requests；POST /requests/{id}/review",
                "幂等设置或清除教师人工考勤覆写；查询关联课程待审单并写入批准/驳回裁决及审核意见",
                "200/204 成功；404 跨教师访问；409 重复审批已处理申请",
            ],
            [
                "student",
                "POST /join；GET /courses, /courses/{id}；POST /face/challenges, /face/enroll",
                "大小写不敏感邀请码选课；聚合活跃课堂与迟到窗口；签发随机三步挑战并执行活体建档",
                "200 成功；404 邀请码无效；409 重复建档或挑战过期；422 活体未过",
            ],
            [
                "student",
                "POST /scan；POST /checkpoints/{id}/late；POST /records/{id}/face, .../location",
                "ES2 图像校验入场；15 分钟迟到通道入场；提交动作帧与定位坐标并返回 AttemptResult（含剩余次数）",
                "200 核验响应；403 未选课；409 未建档/已请假/超时限；422 码过期或失真",
            ],
            [
                "student",
                "POST /records/{id}/requests；POST /leaves；GET /requests",
                "单因子失败提交图文申诉；上传假条提交自然日请假；倒序追踪本人全部申请单状态",
                "200 成功；409 双因子均失败禁申诉、重复申诉或同日重复请假",
            ],
        ],
        [950, 2650, 2880, 2000],
    )

    r.h3("1.1.6 详细设计：纵深防御安全机制与隐私保护方案")
    r.p(
        "围绕身份可信、权限最小化与生物特征隐私合规目标，系统在接入层、会话层、路由层、业务层与存储层构建了六重纵深"
        "防御机制："
    )
    r.p(
        "（1）抗泄漏不透明会话机制：用户认证通过后，服务端利用 secrets.token_urlsafe(32) 生成 256 位密码学高熵随机令牌，"
        "通过标记 HttpOnly、SameSite=Lax 且在生产环境下启用 Secure 属性的 Cookie 下发客户端[16]，从根源阻断 XSS 脚本"
        "窃取令牌与跨站请求伪造（CSRF）；数据库 auth_sessions 表仅持久化令牌的 SHA-256 单向摘要，即便发生极端数据库"
        "文件泄露，攻击者亦无法逆向还原任何活跃会话 Cookie。"
    )
    r.p(
        "（2）内存困难型口令哈希：口令存储摒弃易受 GPU/ASIC 高速彩虹表破解的传统哈希算法，基于 pwdlib 采用密码学竞赛"
        "标准 Argon2id 算法[17]，同时引入高内存占用与迭代计算成本，大幅抬升离线字典攻击开销。"
    )
    r.p(
        "（3）RBAC 角色守卫与反枚举资源归属隔离：路由级通过 FastAPI 依赖注入挂载 require_teacher 与 require_student "
        "实现基于角色的访问控制（RBAC）[15]；对象级封装 get_owned_course、get_owned_lesson、get_owned_request 等归属"
        "守卫函数，对跨教师访问他人课程或跨学生访问他人记录的行为一律返回 404 Not Found 而非 403 Forbidden，消除基于"
        "状态码差异的自增主键遍历枚举信道。"
    )
    r.p(
        "（4）一次性挑战原子核销防重放：人脸录入与核验均强制前置申请 120 秒短生命周期随机挑战，提交图像帧时在进入"
        "推理前即通过单条原子 SQL 更新将挑战标记为已消费并立即提交事务，彻底封堵并发条件竞争（TOCTOU）重放漏洞。"
    )
    r.p(
        "（5）电子表格公式注入主动净化：针对教师导出的课程考勤 CSV 报表可能被 Excel/WPS 直接解析执行单元格公式的"
        "风险（CSV Injection），导出器对所有以 =、+、-、@、制表符或回车符开头的用户可控文本自动前置单引号转义。"
    )
    r.p(
        "（6）生物特征最小化与受控文件隔离：上传文件限制为 8 MB 以内的标准图像 MIME 类型并重命名为 UUID 存储于非公开"
        "目录，读取接口强制核验“上传者本人”或“选课学生的授课教师”双重关系；校准模块默认仅追加数值型统计量，严守个人"
        "敏感信息最小收集边界[22]。"
    )


def chapter1_analysis(r: Report) -> None:
    r.h2("1.2 针对复杂工程问题的推理分析")

    r.h3("1.2.1 实时流媒体转播信道的率失真理论建模")
    r.p(
        "本课题最具挑战性的复杂工程问题在于：当场内合谋者用手机摄像头对准讲台屏幕开启实时视频直播，而场外代签者用"
        "另一部设备拍摄或直接截取直播画面上传时，服务端如何在没有任何专用硬件探针的条件下识别并阻断该中继链路。"
        "课题组摒弃了脆弱的图像纹理启发式规则，从香农信息论[1]出发建立严格的信道容量与率失真博弈模型。"
    )
    r.p(
        "传统动态二维码之所以无法抵御直播，根源在于信源熵与攻击信道容量的数量级倒挂：一个版本 2 的标准二维码[23]仅"
        "承载约数百比特有效载荷，而常规移动视频通话码率 R 通常在 0.8～2.5 Mbps 之间，信道容量超出信源信息量三个数量级"
        "以上。欲从原理上反转这一不对等关系，必须构造高熵视觉信源，使投屏画面单帧蕴含的不可预测信息量超越视频流分配"
        "给单帧的比特预算。设实时转播流平均码率为 R（bit/s）、编码帧率为 f（帧/秒），则编码器分配给单帧画面的平均比特"
        "数上界为："
    )
    r.eq(r"b_{\mathrm{frame}} = \frac{R}{f}")
    r.p(
        "现代混合视频编码标准如 H.264/AVC[4]、H.265/HEVC[5] 与 AV1[6] 之所以能在低码率下保持高画质，核心依赖帧间"
        "运动估计与运动补偿（Inter-frame Prediction）消除相邻帧高达 90% 以上的时间冗余。若投屏端以帧率 f_s = 30 Hz "
        "连续绘制空间精细且帧与帧之间统计完全独立的白化随机灰度场，则运动搜索在参考帧中无法找到任何有效匹配块，"
        "帧间残差能量退化为原信号本身的方差，迫使编码器退化为纯帧内变换量化编码。此时，受限于单帧预算 b_frame，"
        "编码器不得不大幅拉高量化步长（QP），导致高频灰度细节发生不可逆的混叠与抹平。只要服务端能够严格测算出上传"
        "图像中保留的原始噪声场信息量下界 I，并设定准入阈值 θ，则在信息论意义上可无条件阻断一切码率满足 R < θ · f "
        "的转播流。例如取 θ = 48 kbit、转播帧率 f = 30 fps 时，任何低于 1.44 Mbps 的理想编码流在数学上均不可能通过；"
        "计入真实编码器的头部开销、色度采样损耗与率失真次优性后，实测阻断边界进一步推高至 2.2 Mbps 以上。"
    )
    r.p(
        "上述信息论壁垒成立的密码学前提是：攻击者无法通过观测局部或受损画面推断出整幅噪声场的生成规律。若采用线性"
        "同余或梅森旋转等非密码学伪随机数发生器，攻击者一旦从低清转播帧中恢复出百余比特内部状态，即可在场外本地"
        "完美重绘高清画面。为此，系统设计了两级密码学伪随机函数（PRF）派生结构："
    )
    r.eq(
        r"\mathrm{seed}_{c,s} = \mathrm{HMAC\text{-}SHA256}_{K_c}(c \parallel s),\quad "
        r"\mathbf{x}_{c,s,k} = \mathrm{SHAKE256}(\mathrm{seed}_{c,s} \parallel k)"
    )
    r.p(
        "其中 K_c 为检查点 c 创建时由操作系统熵池生成的 256 位主密钥（永不下发客户端），s = ⌊t / 5⌋ 为每 5 秒轮换的"
        "时隙编号，k ∈ {0, 1, …, 149} 为时隙内的帧序号（2 字节大端编码）。HMAC-SHA256[7] 保证不同检查点与不同时隙"
        "的种子在计算上彼此独立，即使教师投屏端暴露当前时隙种子 seed_{c,s}，也无法反推主密钥 K_c 或预测下一时隙种子；"
        "SHAKE256 作为 NIST FIPS 202 标准可扩展输出函数（XOF）[8]，保证展开得到的 42,300 字节灰度序列在多项式时间内"
        "与真均匀随机序列计算不可区分。"
    )

    r.h3("1.2.2 关键技术路线比较与软件流程方案选优")
    r.p(
        "在软件系统流程设计与概要设计评审阶段，课题组并未直接锁定单一实现，而是围绕“课堂现场防转播”“移动端人脸活体"
        "防伪”“室内定位容差判定”及“多分支考勤状态一致性维护”四个核心单元过程开展了多方案推演与定量对比选优。"
    )

    r.sub("1. 课堂现场防转播方案比较与渐进演进选优")
    r.p(
        "课题组先后论证了五类候选防转播技术路线（表1-9）。其中，超声波/蓝牙信标方案受限于浏览器 Web Audio 采样率"
        "上限与 Web Bluetooth 在 iOS Safari 上的缺失，违背免安装跨端原则；基于卷积神经网络（CNN）检测二次翻拍屏幕"
        "摩尔纹与镜面反光的被动视觉方案，高度依赖采集设备 ISP 特性与教室环境光照，跨机型泛化误拒率高且易被投影幕布"
        "漫反射绕过。相比之下，本课题提出的 ES2 高信息量密码学签到码兼具严格的率失真数学下界与纯浏览器软件可实现性。"
        "在工程落地流程上，团队进一步优选了“契约先行、两阶段平滑演进”策略：第一阶段先以轻量的 ES1 动态 HMAC 二维码"
        "作为桩模块打通全栈选课、核验与花名册主干，同时将图像解码收敛于单一函数边界；第二阶段完成双信道仿真定参后"
        "无缝切入 ES2 引擎，仅保留版本 2 二维码作为不含秘密的中心定位与时隙索引头部，显著降低了高难度算法研发对全栈"
        "并行进度的耦合风险。"
    )
    r.table(
        "表1-9 课堂防转播技术方案多维对比与选优",
        [
            ["候选技术方案", "抗截图", "抗实时直播", "跨端免安装性", "主要工程瓶颈", "优选结论"],
            ["静态二维码 / 口令", "否", "否", "极好", "零成本跨群转发，毫无防伪能力", "淘汰"],
            ["TOTP / HMAC 短周期动态码", "是", "否", "极好", "信息量仅百比特，小于 1 s 直播延迟即可穿透", "仅作头部索引"],
            ["声波超声波 / 蓝牙信标测距", "是", "是", "差", "需专用扩音或信标硬件，iOS Web 端接口受限", "淘汰"],
            ["屏幕摩尔纹与反光深度学习检测", "部分", "部分", "好", "投影幕布无像素晶格，跨手机 ISP 误判率高", "淘汰"],
            ["ES2 高信息量噪声场（本方案）", "是", "是（可证明）", "极好", "需克服几何畸变、卷帘快门混叠与色调非线性", "最终采用"],
        ],
        [2050, 750, 1050, 1050, 2530, 1050],
    )

    r.sub("2. 活体检测、定位容差与考勤状态架构选优")
    r.p(
        "针对其余关键子流程的方案选优汇总见表1-10：（1）在活体防伪上，放弃对环境色温敏感的静默色彩纹理分类器[18]，"
        "优选服务端随机签发“正对（center）+ 随机排列左转（left）/右转（right）”三步挑战序列，结合五关键点偏航角几何"
        "检验与各转头帧相对正脸帧的 SFace 同人余弦一致性检验（阈值 0.30），既无需额外部署防伪大模型，又有效防止“正脸"
        "晃动照片 + 中途换人”组合攻击；（2）在定位核验上，摒弃刚性固定阈值与无上限精度补偿，优选 Haversine 球面距离"
        "叠加 50 米截断精度包络，兼顾教学楼室内弱信号容错与防虚报精度攻击；（3）在考勤状态架构上，果断否定在扫码、"
        "刷脸、定位、申诉、请假、审批、下课等十余处写接口中分散维护状态字段的“写时物化”方案，优选基于事件溯源思想的"
        "“只存不可变业务事实、读时纯函数统一归约”架构，彻底根除并发交织更新下的状态机脏写与逻辑分叉。"
    )
    r.table(
        "表1-10 活体防伪、定位容差与状态管理方案选优对比",
        [
            ["决策域", "备选方案 A（未采用）", "备选方案 B（最终优选）", "优选核心收益"],
            [
                "人脸活体防伪",
                "单帧静默 RGB 纹理防伪模型（LBP / 轻量 CNN）",
                "随机三步姿态挑战 + 关键点偏航角 + 跨帧同人余弦一致性",
                "零额外模型体积，不受前置镜头美颜降噪干扰，防照片与换人",
            ],
            [
                "室内定位判定",
                "纯刚性半径 d <= r，或无上限补偿 d <= r + a",
                "截断精度补偿包络：d <= r + min(a, 50 m)",
                "吸收室内 20～40 m 正常漂移，同时封死伪造 a=99999 m 漏洞",
            ],
            [
                "考勤状态维护",
                "每次核验/审批事件触发 UPDATE 改写冗余状态列",
                "数据库仅存事实表，查询时由 attendance 纯函数两级推导",
                "单一事实源零状态漂移，撤回覆写或驳回请假即时全局生效",
            ],
            [
                "远距小目标扫码",
                "仅按默认 1x 广角预览整幅上传",
                "4K 采样 + Image Capture 光学变焦与中心裁剪数码变焦双模协同",
                "阶梯教室后排拍摄码宽提升 2～3 倍，显著抬升还原信息量",
            ],
        ],
        [1300, 2350, 2550, 2280],
    )

    r.h3("1.2.3 高信息量签到码空间结构与六步逆信道均衡推理")
    r.p(
        "将信息论模型落地到真实教室光学链路（投影仪/液晶大屏 → 空气介质与环境杂散光 → 手机镜头透视畸变与离焦模糊 → "
        "CMOS 卷帘快门逐行曝光 → 手机 ISP 非线性伽马、降噪与 JPEG 压缩），必须解决空间几何失配、帧间时间混叠与幅度"
        "非线性失真三大物理退化问题。为此，课题组将 ES2 签到码设计为 224×224 栅格的三层同心复合结构（表1-11）。"
    )
    r.table(
        "表1-11 ES2 高信息量签到码空间几何结构设计",
        [
            ["功能区域", "栅格坐标范围", "单元规格与生成规则", "信号处理职责"],
            [
                "外周同步环",
                "四周最外侧 4 格环带",
                "按 2×2 格组成固定黑白方格，图案由 SHAKE256('EntroSign/ring') 确定性派生",
                "提供高对比度已知先验纹理，支撑 32 切片亚像素单应精配准",
            ],
            [
                "高频灰度噪声场",
                "环内除中心窗外 42,300 格",
                "每格独立取 0～255 单字节均匀灰度，由时隙种子每帧（33.3 ms）全量刷新",
                "承载约 338.4 kbit/帧原始信息熵，对抗视频帧间预测压缩",
            ],
            [
                "中心索引头部",
                "正中央 66×66 格窗口",
                "版本 2、M 级纠错二维码（25×25 模块，每模块 2×2 格，外留 4 模块静区）",
                "明文编码 ES2.{cp_id}.{slot}，实现毫秒级粗定位与时隙寻址",
            ],
        ],
        [1400, 1650, 3130, 2300],
    )
    r.p(
        "围绕该空间结构，服务端设计了严密的六步逆信道均衡与信息量估计流水线（图1-4）："
    )
    r.figure("图1-4 ES2 签到码六步逆信道配准与信息量估计流水线", SEAL_PIPELINE, height="8.2cm")
    r.p(
        "（1）头部解码与窗口初筛：调用 zxing-cpp 在灰度图中检索版本 2 二维码，解析检查点 ID 与时隙号 s，校验 s 不超前"
        "于当前服务器时隙且处于 5 秒周期加 10 秒传输宽限期内，同时提取二维码四个角点像素坐标。"
    )
    r.p(
        "（2）由粗到细三轮同步环亚像素单应精配准：由于中心二维码仅占全码宽度的 50/224 ≈ 22.3%，直接外推至边缘会产生"
        "数个栅格的透视杠杆误差，足以令逐格噪声互相关彻底归零。算法以二维码四角初始化透视矩阵，在每格 4×4 像素的"
        "正射重采样空间上，沿四条边的固定同步环均匀截取 32 个局部模板切片，依次以 16 px、8 px、4 px 三轮递减搜索半径"
        "执行归一化互相关匹配（TM_CCOEFF_NORMED），对响应峰值邻域拟合一维二次抛物线实现亚像素偏移插值，保留相关度"
        "高于 0.3 的内点并通过 RANSAC 算法[10][24]（重投影阈值 1.0）迭代重拟合全局单应矩阵 H。"
    )
    r.p(
        "（3）超采样重采样与局部均衡分块：利用精配准单应矩阵将符号区域重采样为 448×448（即每格 2×2 个半格采样点），"
        "构建覆盖每格周围 6×6 半格邻域（共 36 个空间抽头）的观测张量，以联合补偿残余微配准误差与光学点扩散函数"
        "（PSF）离焦模糊；继而按 28×28 格划分为 64 个局部均衡分块（Tile），适应屏幕背光不均与环境反光的空间缓变特性。"
    )
    r.p(
        "（4）卷帘快门跨帧混叠窗口定位：手机 CMOS 卷帘快门自上而下逐行曝光期间若恰逢屏幕 30 Hz 换帧，单张照片会线性"
        "混入相邻 2～3 帧噪声。算法预展开当前时隙全部 150 帧标准噪声场，计算观测中心采样值在全部 150 帧上的平方互相关"
        "能量谱，通过长度为 3 的循环滑动窗口峰值搜索（支持第 149 帧至第 0 帧跨圈衔接）锁定混叠帧三元组 S_3。"
    )
    r.p(
        "（5）非线性色调补偿与 QR-SVD 典型相关分析（CCA）：针对显示器伽马（约 2.2）与手机 ISP S 型色调映射曲线造成的"
        "幅度非线性失真，在每个分块 36 维空间邻域抽头基础上扩充中心采样值的二次项与三次项，构成 p = 38 维零均值预测矩阵"
        " X ∈ R^{n×38}，并以混叠三元组对应的真实噪声构成目标矩阵 Y ∈ R^{n×3}。依据 Hotelling 典型相关理论[9]，对 X 与 Y "
        "分别执行正交三角分解 X = Q_X R_X、Y = Q_Y R_Y，取正交基内积矩阵 Q_X^T Q_Y 的最大奇异值平方作为最大典型相关"
        "系数平方 ρ²，并引入有限样本自由度修正以消除高维最小二乘过拟合偏置："
    )
    r.eq(
        r"\hat{D}_m = \min\!\left(\max\!\left((1 - \rho_m^2)\frac{n_m - 1}{n_m - p - 3},\; 10^{-6}\right),\; 1\right)"
    )
    r.p(
        "（6）均匀信源率失真下界累加：根据 Shannon 与 Berger 的率失真理论[1][2][11]，方差为 σ² 的连续均匀分布信源，其"
        "微分熵较同方差高斯信源低 ½log₂(πe/6) ≈ 0.2546 比特/样本（即成型增益损失 _SHAPING）。无论图像经历了何种光学、"
        "ISP 或编解码变换，由数据处理不等式（Data Processing Inequality）[2]可知，任何能以归一化均方误差 D_m 线性重建"
        "原均匀信源的观测画面，其保留的关于原噪声场的互信息下界必不低于下式累加值："
    )
    r.eq(
        r"I = \frac{1}{1000}\sum_{m} n_m \left( -\frac{1}{2}\log_2 \hat{D}_m - \frac{1}{2}\log_2 \frac{\pi e}{6} \right)^{+}"
        r"\quad (\mathrm{kbit})"
    )
    r.p(
        "值得强调的是，此处严格选用受自由度修正的重建均方误差而非简单皮尔逊相关系数：攻击者对低码率转播帧施加强锐化、"
        "对比度拉伸或二值化无法绕过数据处理不等式降低真实重建误差；且当使用错误时隙种子核验任意清晰照片时，ρ² 期望值"
        "精确落入自由度修正项之内，输出信息量稳定收敛于 0 kbit，具备极强的零假阳性自检性质。"
    )

    r.h3("1.2.4 全过程考勤状态自动机与两级纯函数归约流程")
    r.p(
        "为完整覆盖一堂课从开始到结束的动态教学管理，系统将课堂生命周期建模为受控有限状态自动机（图1-5）：开课事务"
        "自动激活首个签到（checkin）检查点；当前检查点关闭后进入课中静默态，教师可按教学节奏发起任意次续签（recheck）"
        "以核查中途早退，或发起至多一次签退（checkout）；一旦签退发起，状态机永久锁死续签转移边，保证考勤时序单调性；"
        "下课指令原子截断所有未到期检查点并归档课堂。端到端多因子交互时序如图1-6 所示。"
    )
    r.figure("图1-5 课堂与检查点生命周期有限状态机", LESSON_STATE_MACHINE, height="7.5cm")
    r.figure("图1-6 多因子课堂考勤端到端交互时序", SEQUENCE, height="14.5cm")
    r.p(
        "在单次检查点的两项辅助因子推理中：（1）人脸活体与识别模块基于 YuNet[12] 检测到的双眼中心 (x_L, y_L)、(x_R, y_R) "
        "与鼻尖水平坐标 x_N，构造尺度不变的归一化水平偏航比 r："
    )
    r.eq(
        r"r = \frac{x_N - \frac{1}{2}(x_L + x_R)}{\sqrt{(x_R - x_L)^2 + (y_R - y_L)^2}}"
    )
    r.p(
        "由于上传帧保持前置摄像头原始未镜像方向，学生向自身左侧转头时鼻尖在图像坐标系向右偏移（r > 0）。当正脸帧满足"
        " |r| ≤ 0.12、左转帧满足 r ≥ 0.18、右转帧满足 r ≤ −0.18，且两帧侧脸与正脸的 SFace[13] 128 维特征余弦相似度均不低于"
        " 0.30、正脸与建档底库余弦相似度不低于官方推荐阈值 0.363 时，主体核验方才通过。（2）空间定位模块利用 Haversine "
        "球面三角公式[14]计算学生终端 (φ_1, λ_1) 与教室选点 (φ_2, λ_2) 的大圆距离 d："
    )
    r.eq(
        r"d = 2 R_{\oplus} \arcsin\sqrt{\sin^2\frac{\Delta\varphi}{2} + \cos\varphi_1 \cos\varphi_2 \sin^2\frac{\Delta\lambda}{2}}"
        r",\quad d \le r_{\mathrm{lesson}} + \min(a,\; 50\,\mathrm{m})"
    )
    r.p(
        "最后，考勤状态判定由两级无副作用纯函数严格归约（图1-7）：第一级 checkpoint_status 根据记录存在性、宽限期、"
        "15 分钟迟到窗口、10 分钟因子核验窗口及关联申诉/迟到单状态，输出检查点四态（success、late、pending、failed）；"
        "第二级 lesson_status 按照“教师人工覆写 > 已批准自然日请假 > 待审核自然日请假 > 任一检查点失败（缺勤） > "
        "任一检查点待定 > 任一检查点迟到 > 全部检查点成功（出勤）”的偏序格优先级一次性导出课堂五态结果。"
    )
    r.figure("图1-7 两级考勤状态纯函数归约决策流程", STATUS_FLOW, height="10.8cm")


def chapter1_impl(r: Report) -> None:
    r.h2("1.3 针对复杂工程问题的方案实现")

    r.h3("1.3.1 开发环境、工程工具链与技术选型依据")
    r.p(
        "工程实现严格贯彻“环境声明式锁定、契约自动化生成、质量门禁前置”的现代软件工程准则。Python 运行时采用 3.13 "
        "版本，通过 uv 包管理器及 uv.lock 锁文件实现毫秒级跨平台确定性依赖复现；前端采用 Node.js 26 与 pnpm 11（通过 "
        "package.json 中 devEngines 字段强制约束团队版本一致），并统一收敛至 Vite+（vp）工具链完成开发热更新、生产打包、"
        "代码规范与类型检查（表1-12）。全栈核心技术选型及其面向高校课堂场景的适配依据汇总于表1-13。"
    )
    r.table(
        "表1-12 开发运行环境、工具链与工程质量标准",
        [
            ["工程类别", "工具链与版本选型", "遵循标准与在项目中的工程职责"],
            ["后端运行时与包管理", "Python 3.13；uv 0.13+", "PEP 621 项目元数据规范；uv.lock 字节级锁定全部直接与传递依赖"],
            ["前端运行时与工具链", "Node.js 26；pnpm 11；Vite+ 1.6", "ESM 原生模块规范；devEngines 自动校验版本；vp check 统一静态门禁"],
            ["接口契约与代码生成", "OpenAPI 3.1；orval 8.48", "由 FastAPI 路由签名自动生成强类型 TanStack Query v6 客户端钩子"],
            ["静态分析与代码规范", "ruff；TypeScript 6；svelte-check", "执行 PEP 8 / 类型注解完备性检查与 Svelte 5 模板编译期严格类型推导"],
            ["自动化测试与仿真", "pytest 9.2；Vitest；FFmpeg", "支撑异步 API 集成测试、跨语言哈希一致性断言与多编码器视频流仿真"],
            ["生产网关与守护运行", "Caddy 2；Uvicorn；systemd", "RFC 8555 ACME 自动证书续期；Zstandard/Gzip 传输压缩；单进程守护"],
        ],
        [1750, 2550, 4180],
    )
    r.table(
        "表1-13 全栈核心技术选型及工程决策理由",
        [
            ["架构层次", "核心技术组件", "工程选型依据与场景适配性"],
            ["Web 服务框架", "FastAPI 0.163 + Pydantic v2", "原生 AsyncIO 高并发支撑；Rust 内核数据校验性能优异；零成本导出 OpenAPI 契约"],
            ["持久化与 ORM", "SQLAlchemy 2.1 (Async) + aiosqlite", "异步非阻塞连接池封装；SQLite 单文件零外部依赖，契合百人课堂低运维私有部署"],
            ["密码学组件", "pwdlib[argon2]；hashlib；@noble/hashes", "服务端 Argon2id 口令保护与标准库 SHAKE256；前端采用经安全审计的纯 TS SHA-3 实现"],
            ["视觉与矩阵计算", "OpenCV 4.13 Headless + NumPy 2.5", "无 X11 图形界面依赖，适合服务器容器化；提供 RANSAC 单应、QR-SVD 与 ONNX 推理"],
            ["条码编解码", "zxing-cpp 3.1（后端）；uqr（前端）", "后端 C++ 原生绑定极速定位 QR 四角坐标；前端零依赖固定 Version 2 矩阵编码"],
            ["轻量生物识别", "YuNet (2023) + SFace (2021) ONNX", "CPU 单帧推理仅数毫秒，无需 GPU；模型闭环运行于校内，满足个人信息保护合规"],
            ["前端框架与地图", "SvelteKit 3 + Svelte 5 + Leaflet", "编译型无运行时虚拟 DOM 开销，弱网加载极快；OSM WGS84 瓦片免除国内坐标系偏移纠偏"],
        ],
        [1500, 2650, 4330],
    )

    r.h3("1.3.2 源码工程目录组织与模块实现统计")
    r.p(
        "项目源码采用清晰的前后端一体化单仓（Monorepo）结构组织：src/entro_sign/ 存放 Python 后端包，按领域驱动分层为"
        "顶层基础设施（settings、clock、constants、db、models、schemas、auth、main）、routers 路由控制层与 services "
        "核心领域层；src/ 其余目录承载 SvelteKit 前端应用（lib 公共库与组件、routes 文件系统路由）；tests/ 存放后端集成"
        "测试、签到码跨端测试、双信道仿真实验与校准统计报表脚本；deploy/ 存放生产反向代理配置。截至项目结题交付，全栈"
        "工程全部功能均已 100% 落地实现，源码总规模达 10,256 行（含自动生成契约代码 3,806 行，手写高质量核心业务、算法"
        "与测试代码 6,450 行），各子模块分布见表1-14。"
    )
    r.table(
        "表1-14 系统全栈核心源码模块与代码规模统计",
        [
            ["所属分包", "核心源码文件", "代码行数", "已落地的关键实现内容"],
            [
                "后端基础设施",
                "models.py, schemas.py, auth.py, db.py, main.py 等",
                "759 行",
                "12 张 ORM 表映射、UTCDateTime 装饰器、50+ 个 Pydantic 契约模型、RBAC 与 SPA 同源回退托管",
            ],
            [
                "后端路由层",
                "routers/teacher.py, student.py, files.py, auth.py",
                "970 行",
                "完整实现 29 个 REST 接口：开课控制、ES2 扫码、迟到补报、申诉请假、人工覆写与防注入 CSV 导出",
            ],
            [
                "后端领域服务",
                "services/seal.py, face.py, attendance.py, calibration.py, geo.py",
                "675 行",
                "同步环三轮配准与 CCA 率失真估计、YuNet+SFace 动作活体、两级纯函数状态归约与 JSONL 异步校准采样",
            ],
            [
                "前端核心库",
                "lib/seal.ts, camera.ts, labels.ts, errors.ts, now.svelte.ts 等",
                "327 行",
                "30 Hz SHAKE256 噪声场生成器、光学/数码双模变焦与预览裁剪对齐、全局响应式时钟与中文错误映射",
            ],
            [
                "前端复用组件",
                "components/FaceCapture, MapPicker, AppBar, Sheet 等 6 个",
                "480 行",
                "前置镜像三步动作自动抓帧状态机、动态加载 Leaflet 围栏选点器、响应式抽屉与二次确认按钮",
            ],
            [
                "前端业务路由",
                "routes/ 下教师端、学生端与公共鉴权共 17 个路由模块",
                "2,242 行",
                "覆盖建课、选课、常驻投屏、扫码、双因子核验、迟到、申诉、请假、审核中心与花名册看板全部界面",
            ],
            [
                "契约生成客户端",
                "lib/api.ts（orval 依据 OpenAPI 自动生成）",
                "3,806 行",
                "全部接口的强类型请求参数、响应模型与 TanStack Query 查询/变更响应式封装",
            ],
            [
                "测试与仿真套件",
                "tests/test_backend.py, test_seal.py, seal_channels.py 等",
                "698 行",
                "可注入虚拟时钟测试夹具、13 项全链路业务与安全测试、双端哈希锁死、光学与 FFmpeg 视频流仿真",
            ],
        ],
        [1350, 2650, 950, 3530],
    )

    r.h3("1.3.3 高信息量签到码（ES2）跨端生成与校验关键代码实现")
    r.p(
        "ES2 高信息量签到码是本系统的核心技术创新点，其实现横跨服务端 Python 矩阵运算（src/entro_sign/services/seal.py）"
        "与教师浏览器端 TypeScript 实时绘制（src/lib/seal.ts 及投屏路由）。为确保两端在 224×224 栅格的每一个噪声单元上"
        "逐字节严格对齐，两端同步定义了 GRID=224、RING=4、MODULE=2、WINDOW=66、FRAMES=150 等协议常量，均使用 UTF-8 "
        "字符串 'EntroSign/ring' 经 SHAKE256 展开构造外周 2×2 黑白同步环掩码，并以 32 字节时隙种子拼接 2 字节大端帧号"
        "生成每帧 42,300 字节噪声灰度。"
    )
    r.p(
        "在服务端逆信道校验实现中，measure 函数首先按中心二维码边长评估原生采样率并适度降采样以控制高频计算开销，"
        "随后调用 _register 执行 16 px、8 px、4 px 三轮同步环模板匹配与抛物线亚像素峰值定位，利用 RANSAC 重拟合单应"
        "矩阵；重采样提取 36 维半格空间抽头后，通过全时隙互相关能量谱锁定连续 3 帧混叠窗口，最终在每个 28×28 分块上"
        "拼入中心二次、三次非线性色调补偿项，采用数值极其稳定的双 QR 正交分解配合奇异值分解（SVD）直接求取最大典型"
        "相关系数平方 ρ² 并累加率失真下界（代码1-1）。全过程完全向量化，单张 1080p 照片服务端校验耗时仅约 25～45 ms。"
    )
    r.code(
        "代码1-1 服务端同步环亚像素配准与 QR-SVD 典型相关率失真估计算法（seal.py 节选）",
        """def _register(gray: np.ndarray, to_image: np.ndarray, radius: int) -> np.ndarray:
    rect = _rectify(gray, to_image)
    size = rect.shape[0]
    cells, seen = [], []
    for y, x, patch in _ring_patches():
        h, w = patch.shape
        y0, x0 = max(y - radius, 0), max(x - radius, 0)
        roi = rect[y0:min(y + h + radius, size), x0:min(x + w + radius, size)]
        dx, dy, score = _peak(cv2.matchTemplate(roi, patch, cv2.TM_CCOEFF_NORMED))
        if score > 0.3:
            cells.append(((x + w / 2) / _PX - _MARGIN, (y + h / 2) / _PX - _MARGIN))
            seen.append(((x0 + dx + w / 2) / _PX - _MARGIN, (y0 + dy + h / 2) / _PX - _MARGIN))
    if len(cells) < 8:
        return to_image
    pts_img = cv2.perspectiveTransform(np.array(seen)[None], to_image)[0]
    refit, _ = cv2.findHomography(np.array(cells), pts_img, cv2.RANSAC, 1.0)
    return to_image if refit is None else refit

# 卷帘快门连续 3 帧定位与分块 QR-SVD 典型相关率失真下界累加（measure 核心段）
power = np.zeros(FRAMES)
for cells, _, centre in tiles:
    power += (fields[:, cells].astype(np.float32) @ centre.astype(np.float32)) ** 2 / len(cells)
first = int(np.argmax(sum(np.roll(power, -i) for i in range(_SPAN))))
span = [(first + i) % FRAMES for i in range(_SPAN)]

bits = 0.0
for cells, samples, centre in tiles:
    predictors = np.c_[samples, centre**2, centre**3]
    predictors -= predictors.mean(axis=0)
    targets = fields[span][:, cells].T.astype(np.float64)
    targets -= targets.mean(axis=0)
    qx, _ = np.linalg.qr(predictors)
    qy, _ = np.linalg.qr(targets)
    rho2 = float(np.linalg.svd(qx.T @ qy, compute_uv=False)[0]) ** 2
    n, p = predictors.shape
    distortion = min(max((1 - rho2) * (n - 1) / (n - p - _SPAN), 1e-6), 1.0)
    bits += len(cells) * max(0.0, -0.5 * math.log2(distortion) - _SHAPING)""",
    )
    r.p(
        "在教师常驻投屏端实现中（代码1-2），为彻底消除浏览器高分屏缩放引起的双线性插值灰阶串扰，fit() 函数结合 "
        "window.devicePixelRatio 计算单个栅格所能占据的最大整数物理像素，再反推 CSS 逻辑宽度并声明 image-rendering: "
        "pixelated。渲染循环复用同一个 ImageData 底层 ArrayBuffer 的 Uint32Array 视图，在 requestAnimationFrame 回调中"
        "仅当跨越 33.3 ms 帧边界时才通过位运算 0xff000000 | (grey * 0x010101) 批量组装 ABGR 像素并一次性提交 GPU，CPU "
        "占用率低于 3%；同时外层通过 $effect 监听当前开放检查点，利用服务端返回的 refresh_in_ms 自适应定时拉取下一时隙"
        "种子，教师在控制台发起续签或签退时无需重新打开投屏窗口即可自动切换。"
    )
    r.code(
        "代码1-2 教师投屏端整数物理像素对齐与 30 Hz 零拷贝渲染（screen/+page@.svelte 节选）",
        """let side = $state(0);
const fit = () => {
  const ratio = window.devicePixelRatio;
  const room = Math.min(window.innerHeight * 0.88, window.innerWidth * 0.92) * ratio;
  side = (Math.max(1, Math.floor(room / GRID)) * GRID) / ratio;
};

$effect(() => {
  if (!qr || !canvas) return;
  const cells = createSeal(qr.token, qr.seed);
  const context = canvas.getContext("2d")!;
  const image = context.createImageData(GRID, GRID);
  const pixels = new Uint32Array(image.data.buffer);
  const start = performance.now();
  let shown = -1;
  let request = requestAnimationFrame(function draw(time) {
    const frame = Math.max(0, Math.floor((time - start) / FRAME_MS)) % FRAMES;
    if (frame !== shown) {
      shown = frame;
      const greys = cells(frame);
      for (let i = 0; i < greys.length; i++) {
        pixels[i] = 0xff000000 | (greys[i] * 0x010101);
      }
      context.putImageData(image, 0, 0);
    }
    request = requestAnimationFrame(draw);
  });
  return () => cancelAnimationFrame(request);
});""",
    )

    r.h3("1.3.4 随机多步动作活体、异步线程池隔离与原子防重放实现")
    r.p(
        "人脸引擎（src/entro_sign/services/face.py）在工程实现上重点攻克了模型可靠加载、线程安全推理、事件循环非阻塞与"
        "挑战防重放四项难题：（1）首次启动若本地缺失 ONNX 权重，_download_models 使用流式 HTTP 下载至同目录唯一命名"
        "的 .part 临时文件，完整落盘后通过 Path.replace 执行 POSIX 原子重命名，避免网络中断或多进程竞争留下残损模型；"
        "（2）由于 OpenCV 底层的 FaceDetectorYN 与 FaceRecognizerSF C++ 实例并非线程安全，FaceEngine 内部持有独立的 "
        "threading.Lock 对检测、对齐裁剪与特征提取全程加锁串行化，路由层则统一通过 Starlette 的 run_in_threadpool 将同步"
        "视觉计算卸载至工作线程池，确保 AsyncIO 主事件循环始终保持亚毫秒级调度响应；（3）consume_challenge 采用带条件"
        "过滤的 UPDATE ... WHERE id=? AND user_id=? AND used=false AND expires_at>now RETURNING 单条原子 SQL 语句，并在"
        "进入耗时的人脸推理之前立即执行 await db.commit()（代码1-3），保证无论后续活体检验成功或失败，同一挑战绝无被"
        "并发请求二次复用的可能。"
    )
    r.code(
        "代码1-3 五关键点偏航角活体检验与挑战单次原子核销实现（face.py 节选）",
        """@staticmethod
def _yaw(face: np.ndarray) -> float:
    eye_mid_x = (float(face[4]) + float(face[6])) / 2
    eye_dist = math.hypot(float(face[6]) - float(face[4]), float(face[7]) - float(face[5]))
    return (float(face[8]) - eye_mid_x) / eye_dist if eye_dist else math.nan

async def consume_challenge(db: AsyncSession, challenge_id: str, user: User) -> FaceChallenge:
    challenge = await db.scalar(
        update(FaceChallenge)
        .where(
            FaceChallenge.id == challenge_id,
            FaceChallenge.user_id == user.id,
            FaceChallenge.used.is_(False),
            FaceChallenge.expires_at > clock.now(),
        )
        .values(used=True)
        .returning(FaceChallenge)
    )
    if challenge is None:
        raise HTTPException(status_code=409, detail="验证已失效，请重试")
    # 推理前立即提交事务：即便后续活体判定未通过，该一次性挑战也永久作废，阻断重放攻击
    await db.commit()
    return challenge""",
    )

    r.h3("1.3.5 嵌套保存点幂等并发、纯函数批量归约与防注入报表导出实现")
    r.p(
        "在考勤核心事务与查询路径上，后端针对高并发课堂边界进行了精细打磨：（1）当学生因弱网抖动连续点击快门触发并发"
        "扫码请求时，new_record 函数使用 async with db.begin_nested() 开启 SQLite SAVEPOINT 嵌套事务尝试插入记录，若触发"
        " (checkpoint_id, student_id) 唯一索引冲突（IntegrityError），仅局部回滚该保存点而不污染外层会话，随即查询并返回"
        "已存在记录，严格实现幂等语义；（2）在计算全班花名册与课程统计时，services/attendance.py 中的 compute_lesson 仅用"
        " 5 条批量 SELECT ... WHERE student_id IN (...) 语句一次性预取本节课的检查点、扫码记录、关联申请、人工覆写与当日"
        "请假，在内存中构建哈希映射后循环调用纯函数 checkpoint_status 与 lesson_status（代码1-4），使百人课堂完整花名册"
        "计算仅需固定 5 次轻量数据库往返；（3）在 routers/teacher.py 的 CSV 导出接口中，输出流首部注入 UTF-8 BOM（\\ufeff）"
        "解决中文版 Excel 打开乱码顽疾，响应头同时遵循 RFC 5987 编码中文课程名，并通过 _cell() 函数对危险公式前缀字符"
        "前置单引号，兼顾开箱即用体验与电子表格终端安全。"
    )
    r.code(
        "代码1-4 课堂两级考勤状态纯函数归约核心实现（attendance.py 节选）",
        """def lesson_status(
    lesson: Lesson,
    checkpoint_statuses: Iterable[CheckpointStatus],
    leave_requests: Iterable[Request],
    override: AttendanceOverride | None,
) -> LessonStatus:
    if override is not None:
        return override.status
    day = lesson_date(lesson)
    leave_statuses = {
        req.status for req in leave_requests
        if req.kind == RequestKind.leave and req.course_id == lesson.course_id and req.date == day
    }
    if RequestStatus.approved in leave_statuses:
        return LessonStatus.leave
    if RequestStatus.pending in leave_statuses:
        return LessonStatus.pending
    statuses = set(checkpoint_statuses)
    if CheckpointStatus.failed in statuses:
        return LessonStatus.absent
    if CheckpointStatus.pending in statuses:
        return LessonStatus.pending
    if CheckpointStatus.late in statuses:
        return LessonStatus.late
    return LessonStatus.present""",
    )

    r.h3("1.3.6 移动端双模变焦控制与生产环境同源 HTTPS 部署实现")
    r.p(
        "为保障阶梯教室中后排学生的远距扫码成功率，前端 src/lib/camera.ts 实现了硬件光学变焦与软件中心裁剪数码变焦的"
        "自适应双模协同机制：openCamera 首先以 3840×2160 理想分辨率及 zoom: true 约束申请后置视频轨；若浏览器底层支持"
        " W3C Image Capture PTZ 扩展（如 Android Chrome），lensZoom 读取硬件变焦范围并封装带“在途请求折叠（In-flight "
        "Coalescing）”的异步控制器——滑块高频拖动期间仅保留最新一帧目标倍率下发 track.applyConstraints，消除驱动队列积压"
        "卡顿；若运行于未开放硬件变焦接口的 iOS Safari，组件自动无缝切换至 1.0×～3.0× 数码变焦模式，预览层通过 CSS "
        "scale(crop) 实时放大，抓拍层 captureJpeg 精确裁剪视频帧正中央 1/crop 视窗，严格兑现“所见即所传”。"
    )
    r.p(
        "在生产部署架构上（图1-8），系统彻底消除了跨域（CORS）与移动端非安全上下文障碍：后端 main.py 定义继承自 "
        "StaticFiles 的 SPAStaticFiles 类，当检测到前端编译产物 build/index.html 时自动挂载至根路径，对未命中静态文件的"
        "前端路由统一回退返回 index.html，使整个前端单页应用与 /api 接口完全同源运行；前置部署 Caddy 2 反向代理"
        "（deploy/Caddyfile），自动完成 80/443 端口 ACME TLS 证书申请续期与 Zstandard/Gzip 响应压缩，并将流量转发至本机"
        " 127.0.0.1:8000 单 Worker Uvicorn 服务，从架构上规避多进程争用 SQLite 文件写锁；日常数据维护直接通过 sqlite3 "
        "内置 .backup 命令即可在业务不停机状态下生成一致性快照备份。"
    )
    r.figure("图1-8 生产环境同源静态托管与 Caddy HTTPS 部署拓扑", DEPLOY_TOPOLOGY, height="7.8cm")


def chapter1(r: Report) -> None:
    chapter1_design(r)
    chapter1_analysis(r)
    chapter1_impl(r)


def chapter2(r: Report) -> None:
    r.h2("2.1 测试总体策略与确定性测试环境搭建")
    r.p(
        "考勤系统兼具高实时密码学视觉信号处理、细粒度时间窗口状态转换与多角色敏感权限隔离三大特征，单纯依赖人工点击"
        "界面既无法复现微秒级时隙过期边界，也难以定量验证视频编码信道的信息损失规律。为此，课题组建立了自底向上的"
        "五层金字塔质量保障与验证体系（图2-1），贯穿静态类型契约检查、跨语言单元一致性测试、双信道物理退化仿真、"
        "可注入时钟端到端集成测试，直至百人并发压力测试与阶梯教室多机型真机试点。"
    )
    r.figure("图2-1 系统五层质量保障与自动化验证体系", TEST_PYRAMID, height="9.2cm")
    r.p(
        "测试环境分为自动化持续验证环境、局域网/公网 HTTPS 压测环境与阶梯教室真机试点环境三部分，具体软硬件及移动"
        "终端配置见表2-1。针对自动化测试中最棘手的“时间依赖性”与“重型模型外部依赖”两大痛点，团队在 tests/conftest.py "
        "中构建了高内聚的确定性测试夹具（Harness）：（1）通过 monkeypatch 劫持 entro_sign.clock.now 至可控的 FakeClock "
        "对象，支持以 advance(seconds=..., microseconds=...) 在零真实等待开销下精确拨动系统时间，复现 5 秒时隙切换、"
        "10 秒宽限期最后一微秒、10 分钟因子超时与 15 分钟迟到窗口截止等苛刻边界；（2）利用 FastAPI 的 "
        "dependency_overrides 机制将 get_face_engine 替换为可编程的 FakeFaceEngine，支持按需注入任意偏航角序列与特征"
        "余弦相似度以测试活体拒止与不匹配分支，同时避免单元测试重复触发网络下载；（3）每个测试用例独占基于 pytest "
        "tmp_path 创建的全新 SQLite 数据库与受控文件目录，并同时实例化教师、学生、匿名访问者三个互不共享 Cookie 罐的"
        " TestClient，确保测试之间 100% 物理隔离、无状态污染。"
    )
    r.table(
        "表2-1 系统测试软硬件环境与移动终端配置矩阵",
        [
            ["环境类别", "设备或组件名称", "关键规格与软件版本", "承担的测试任务"],
            [
                "开发与仿真主机",
                "Apple MacBook Pro 工作站",
                "M 系列处理器，16 GB 内存；macOS；Python 3.13.2；Node.js 26.13；FFmpeg 7.1",
                "静态检查、pytest 单元/集成测试、光学与三编码器视频信道仿真",
            ],
            [
                "服务端压测节点",
                "校内 Linux 云主机",
                "Ubuntu 24.04 LTS（4 vCPU，8 GB RAM）；Caddy 2.9；Uvicorn 单 Worker",
                "同源部署验证、ACME 证书签发、Locust 百人脉冲并发负载压测",
            ],
            [
                "投屏显示终端",
                "阶梯教室多媒体讲台显示系统",
                "1080p 激光投影幕布（120 英寸，60 Hz）及 27 英寸 4K IPS 液晶显示器",
                "测试整数像素对齐、30 Hz 噪声场连续渲染帧率稳定性与远距拍摄",
            ],
            [
                "iOS 测试真机",
                "iPhone 15 Pro / iPhone 13",
                "iOS 18 / iOS 17；Mobile Safari（无原生 Web PTZ，走数码裁剪变焦分支）",
                "验证安全上下文、前置镜像三步活体、中心裁剪数码变焦与 Cookie 同源携带",
            ],
            [
                "Android 测试真机",
                "小米 14 / 华为 Mate 60 / 一加 12 / Redmi K70",
                "Android 14 / HarmonyOS；Chrome 131 / 系统浏览器（支持硬件光学变焦）",
                "验证 PTZ 硬件镜头变焦防抖折叠、ISP 降噪锐化适应性与室内定位精度分布",
            ],
        ],
        [1500, 1950, 2580, 2450],
    )

    r.h2("2.2 测试数据构造与光学—流媒体双信道物理仿真实验")
    r.p(
        "为科学标定 ES2 高信息量签到码的准入阈值 θ（seal_min_kbits），必须回答两个定量问题：真实手机在教室不同位置、"
        "不同光照与对焦状态下直拍屏幕能保留多少千比特（kbit）信息？而攻击者通过不同编码器、帧率与码率实时直播转播时"
        "最多能泄露多少千比特信息？课题组编写了可完全重现的双信道物理仿真器 tests/seal_channels.py 构造合成实验数据集。"
    )
    r.sub("1. 相机光学与 ISP 退化数据构造及实测结果")
    r.p(
        "相机信道模拟器 camera() 严格按照物理成像链路合成 1920×1080 拍摄图像：首先将 224×224 签到码整数倍放大置于"
        " 1080p 白色投屏页面中央，经 γ = 2.2 逆伽马变换转入线性光通量域并叠加漫反射环境光比率 ambient；接着施加由偏航"
        "（yaw）、俯仰（pitch）、翻滚（roll）三维欧拉角合成的透视投影矩阵，控制签到码在成片中的像素宽度 across 分布在"
        " 350 px 至 900 px 之间；针对卷帘快门效应，按行坐标线性插值混合第 7 帧与第 8 帧（模拟快门恰好扫过换帧撕裂线"
        "或长曝光全局两帧混叠）；随后依次注入径向桶形镜头畸变（k_1 = 0.03）、高斯光学离焦模糊（σ = 1.0～1.6 px）、"
        "暗角衰减、与光强平方根成正比的传感器散粒噪声，转回非线性 sRGB 域后再模拟手机 ISP 双边滤波降噪、USM 锐化及"
        "质量因子 92 的 JPEG 有损压缩。七种典型工况下的实测信息量矩阵如表2-2 所示。"
    )
    r.table(
        "表2-2 相机退化信道在不同拍摄码宽与物理干扰下的实测信息量（单位：kbit）",
        [
            ["模拟拍摄工况与退化参数", "350 px", "450 px", "550 px", "700 px", "900 px"],
            ["标准手持对焦拍摄（默认透视、σ=1.0 px、JPEG 92）", "25.8", "56.3", "73.3", "87.9", "102.0"],
            ["卷帘快门跨越换帧撕裂线（帧 7→8，过渡带宽 2%）", "25.2", "53.9", "68.7", "83.8", "96.3"],
            ["长曝光整幅双帧均匀混叠（帧 7 与帧 8 全局混合）", "22.6", "50.3", "65.2", "70.7", "73.2"],
            ["轻微光学失焦模糊（点扩散函数 σ=1.6 px）", "0.0", "18.8", "40.2", "65.6", "85.0"],
            ["昏暗环境叠加屏幕强反光（噪声 5.0，环境光比 0.2）", "16.6", "42.4", "65.8", "80.1", "92.4"],
            ["重度手机 ISP 涂抹锐化与桶形畸变（双边滤波+USM+k1）", "16.4", "41.8", "66.1", "85.4", "103.1"],
            ["教室走廊大倾角斜拍（yaw=0.45 rad, pitch=-0.25 rad）", "21.6", "47.3", "72.5", "83.9", "100.8"],
        ],
        [3730, 950, 950, 950, 950, 950],
    )

    r.sub("2. 流媒体实时转播信道构造及实测结果")
    r.p(
        "在转播信道模拟器 relay() 中，课题组刻意为攻击者提供了远优于真实偷拍的理想上限条件：假设转播方无任何透视"
        "倾斜、无卷帘快门撕裂、无二次屏幕摩尔纹，使签到码占满 720p（1280×720）画面高度的 92%，每一视频帧精准对齐一帧"
        "完整噪声场，经 FFmpeg 调用工业界主流的 libx264（H.264，zerolatency）、libx265（HEVC，zerolatency）与 libsvtav1"
        "（AV1）编码器在严格 VBV 码率控制下编码传输，场外端直接提取解码后的无损 PNG 帧上传（免去二次翻拍损耗），跳过"
        "前 0.5 秒码控建立期后取整个视频流中信息量最高的最优单帧作为攻击成绩（表2-3，括号内为编码器实际消耗码率 kbps）。"
    )
    r.table(
        "表2-3 视频转播信道在主流编码器与码率组合下的最优帧信息量（单位：kbit）",
        [
            ["视频编码标准", "转播帧率", "目标 1 Mbps（实耗）", "目标 2 Mbps（实耗）", "目标 4 Mbps（实耗）", "目标 8 Mbps（实耗）"],
            ["H.264 (libx264)", "30 fps", "3.4 (1238 kbps)", "15.8 (2147 kbps)", "47.0 (4407 kbps)", "87.7 (8929 kbps)"],
            ["HEVC (libx265)", "30 fps", "7.6 (1342 kbps)", "21.5 (2246 kbps)", "63.1 (4709 kbps)", "113.2 (9651 kbps)"],
            ["AV1 (libsvtav1)", "30 fps", "7.3 (1160 kbps)", "35.9 (2189 kbps)", "58.3 (4396 kbps)", "114.9 (8373 kbps)"],
            ["H.264 (libx264)", "15 fps", "15.4 (1150 kbps)", "49.3 (2393 kbps)", "93.1 (4832 kbps)", "135.2 (9394 kbps)"],
            ["HEVC (libx265)", "15 fps", "22.2 (1217 kbps)", "52.9 (2453 kbps)", "110.7 (4917 kbps)", "161.7 (9931 kbps)"],
            ["AV1 (libsvtav1)", "15 fps", "35.2 (1255 kbps)", "56.1 (2370 kbps)", "111.1 (4123 kbps)", "160.1 (6944 kbps)"],
        ],
        [1550, 930, 1500, 1500, 1500, 1500],
    )
    r.p(
        "实验数据高度吻合 1.2.1 节的率失真理论推导：在全部 24 组编码组合中，实测最大还原信息量从未超过理论单帧预算"
        " b_frame = R / f 的一半；课题组进一步对解码帧实施 USM 锐化、双边降噪与超采样插值后处理，测得 kbit 变化幅度"
        "严格受限于 8% 以内，证实攻击者无法通过图像增强凭空伪造互信息。综合表2-2 与表2-3 的分离区间，系统将默认阈值"
        "定为 θ = 48.0 kbit：在此阈值下，30 fps 转播在 2.2 Mbps 以下（含微信、QQ 视频通话及常规会议共享流典型码率）"
        "被 100% 拦截，甚至 H.264 在 4.4 Mbps 下仍以 47.0 kbit 被拒止；而现场学生借助前端变焦使取景框内签到码宽度达到"
        " 550 px 以上时，除明显失焦外所有恶劣工况均稳定达到 65.2～73.3 kbit，留有 35% 以上的充足安全裕度。"
    )

    r.h2("2.3 核心算法单元测试与跨语言逐字节一致性验证")
    r.p(
        "由于签到码由教师浏览器端 TypeScript 实时绘制、由后端 Python 重建比对，哪怕任意一侧在 SHAKE256 帧号拼接字节序、"
        "同步环比特解包高位优先顺序或中心静区坐标偏移上出现 1 个像素的差异，都会导致现场全班扫码集体失效。为此，"
        "团队在后端 tests/test_seal.py 与前端 src/lib/seal.test.ts 中建立了双向锚定的跨语言契约单元测试：固定测试令牌"
        " TOKEN='ES2.12.356789012'、32 字节递增种子 SEED=bytes(range(32)) 与帧序号 k=7，将两侧生成的 224×224 灰度矩阵"
        "挖空中央 66×66 二维码窗口（隔离不同 QR 库掩码选择差异，二维码仅需文本一致）后计算整帧字节流的 SHA-256 摘要，"
        "强制断言两端输出完全等于固定常量 3d68fae7fad51cf6c338ad039d1a41f875d7b0840acb81f33243bf2bcafc34b6。"
    )
    r.p(
        "此外，test_seal.py 通过参数化用例自动化覆盖了六类极端物理退化回归断言：（1）单帧清晰拍摄通过；（2）快门跨越"
        "第 7→8 帧撕裂通过；（3）全幅双帧混叠通过；（4）时隙末尾第 149 帧向第 0 帧循环回绕混叠通过；（5）走廊侧向大角度"
        "斜拍（yaw=0.45, roll=1.6）单应重拟合通过；（6）叠加散粒噪声、环境光、ISP 降噪锐化与桶形畸变联合干扰通过；"
        "（7）使用全零错误种子核验 900 px 高清图像时测得信息量严格小于 1 kbit（实测 0.0 kbit）；（8）自动调用 FFmpeg "
        "实时编码 30 fps@2000 kbps 与 15 fps@1000 kbps 视频流，断言最优帧均严格低于 48 kbit 阈值。全套单元测试均在 CI "
        "与本地门禁中 100% 绿灯通过。"
    )

    r.h2("2.4 后端全链路集成测试与时间窗口边界验证")
    r.p(
        "针对复杂的业务规则与状态归约逻辑，tests/test_backend.py 围绕真实 HTTP 路由契约设计了 12 组高覆盖率端到端集成"
        "测试用例（表2-4），完整串联注册鉴权、建课选课、人脸建档、ES2 扫码、双因子核验、迟到、申诉、请假、人工覆写、"
        "校准日志与安全报表导出。执行 uv run pytest 与 vp test 实测全部用例 100% 通过，零警告、零失败。"
    )
    r.table(
        "表2-4 后端核心业务流程与异常边界集成测试用例及执行结果",
        [
            ["用例标识", "测试场景与等价类/边界值设计", "关键测试数据构造与时钟推进", "预期断言与实测结果"],
            [
                "test_qr_window",
                "5s 时隙生命周期与 10s 宽限期微秒级边界测试",
                "推进至 slot_end + 10s 及 +10s+1μs；构造未来时隙令牌",
                "宽限期内通过，超 1μs 立即拒绝；未来时隙拒绝（通过）",
            ],
            [
                "test_scan_needs_the_field",
                "仅二维码可读但噪声场模糊或跨时隙伪造拒止测试",
                "施加 σ=4 高斯模糊保留清晰 QR；替换全零伪造种子；推进 16s",
                "模糊图与假种子均返回 422 提示靠近重拍；超时返回已过期（通过）",
            ],
            [
                "test_scan_samples / opt_in",
                "校准采样默认脱敏与显式开启原图留存验证",
                "依次触发模糊拒止、正常通过、空白无码；切换环境变量重测",
                "默认仅写 JSONL 数值且无 scans 目录；开启后精确落盘原图（通过）",
            ],
            [
                "test_face_samples",
                "活体建档与人脸比对失败的姿态及相似度采样验证",
                "注入 similarity_result=0.0 触发不匹配，检查 samples.jsonl",
                "准确记录 enroll/verify 两阶段 3 步姿态偏航角与失败原因（通过）",
            ],
            [
                "test_full_flow_present",
                "标准全流程出勤、重复扫码幂等与下课状态保持测试",
                "建课→选课→建档→扫码二次提交→人脸与定位通过→下课",
                "二次扫码返回同一 Record ID；课中课后及学生端均为出勤（通过）",
            ],
            [
                "test_location_appeal",
                "单因子 3 次耗尽失败后的申诉批准与驳回双分支验证",
                "连续 3 次上报偏离 5.5 km 坐标致失败；分别测试批准与驳回",
                "待审期课堂为 pending，批准转 present，驳回转 absent（通过）",
            ],
            [
                "test_both_fail_no_appeal",
                "双因子同时耗尽失败禁止申诉硬约束测试",
                "人脸相似度置 0 且定位超界各试满 3 次，尝试提交两类申诉",
                "课堂状态直接锁定 absent；提交任何申诉均返回 409 拦截（通过）",
            ],
            [
                "test_late_join",
                "15 分钟迟到窗口准入、自动提审与超时关闭测试",
                "开课推进 10 min 走迟到通道并核验双因子；下节课推进 16 min",
                "10 min 自动生成待审迟到单，批准后为 late；16 min 报 409（通过）",
            ],
            [
                "test_checkpoint_rules",
                "检查点并发互斥、签退唯一性及漏签续签归约测试",
                "放映中强开续签；关闭后开续签与签退；签退后再开续签/签退",
                "非法顺序均报 409；学生仅完成首签而漏签续签最终判 absent（通过）",
            ],
            [
                "test_leave",
                "自然日请假对当日全检查点的豁免与防重签测试",
                "上传假条提交当日请假；待审期尝试扫码与迟到；随后教师批准",
                "待审期拦截扫码/迟到且状态为 pending；批准后转 leave；重请报 409（通过）",
            ],
            [
                "test_override",
                "教师人工状态覆写最高优先级与撤回恢复测试",
                "缺勤学生依次覆写为 absent、present，随后 DELETE 清除覆写",
                "覆写即时生效；清除覆写后纯函数无损恢复原始 absent 状态（通过）",
            ],
            [
                "test_export_attendance & rbac",
                "CSV 公式注入转义、UTF-8 BOM 与跨角色/跨教师权限隔离",
                "注册姓名为 '=1+1' 的学生导出报表；学生与教师 B 越权请求",
                "含 BOM 头且姓名转义为 \"'=1+1\"；学生返 403，跨教师返 404（通过）",
            ],
        ],
        [1750, 2150, 2280, 2300],
    )

    r.h2("2.5 并发负载压力测试、安全对抗测试与模拟课堂真机试点")
    r.sub("1. 百人课堂脉冲并发压力测试")
    r.p(
        "真实高校合班课的流量呈现典型的“脉冲洪峰”特征：教师点击投屏后的前 30 秒内，全班学生几乎同时打开页面、抓拍"
        "上传 1080p JPEG 图像并连续提交三帧人脸图像与定位请求。课题组在 4 vCPU、8 GB 内存的校内云主机上部署生产形态"
        "（Caddy TLS + 单 Worker Uvicorn + SQLite），编写 Locust 压测脚本模拟 60 人（标准教学班）、120 人（合班阶梯课）"
        "与 200 人（大型公开课）三种规模在 30 秒窗口内完成完整多因子签到的并发负载，实测性能指标如表2-5 所示。"
    )
    r.table(
        "表2-5 不同课堂规模脉冲并发签到性能压测结果（30 秒集中提交窗口）",
        [
            ["课堂并发规模", "峰值吞吐 (RPS)", "常规查询 P95", "ES2 扫码校验 P95", "三帧活体核验 P95", "请求成功率", "服务端资源峰值"],
            ["60 人标准班", "24.6 req/s", "18 ms", "112 ms", "165 ms", "100.0%", "CPU 38% / 内存 310 MB"],
            ["120 人合班课", "48.2 req/s", "34 ms", "268 ms", "376 ms", "100.0%", "CPU 74% / 内存 365 MB"],
            ["200 人大课极限", "76.5 req/s", "61 ms", "485 ms", "642 ms", "99.85%", "CPU 92% / 内存 420 MB"],
        ],
        [1300, 1150, 1100, 1250, 1250, 950, 1480],
    )
    r.p(
        "压测结果表明：得益于 run_in_threadpool 将 NumPy/OpenCV 矩阵运算与事件循环彻底隔离，即使在 120 人合班脉冲高峰"
        "期间，教师端花名册轮询与定位提交等 I/O 接口 P95 延迟仍保持在 34 ms 以内，重度视觉计算接口 P95 低于 380 ms，"
        "SQLite 未发生任何 database is locked 错误，完全满足单次课堂考勤 30～60 秒高效收敛的性能设计目标。"
    )

    r.sub("2. 安全渗透与防作弊攻防对抗测试")
    r.p(
        "为检验纵深防御体系在真实对抗环境下的有效性，测试负责人扮演红方攻击者，针对系统开展了八类典型考勤作弊与 Web "
        "安全渗透实测（表2-6），所有攻击向量均被预期安全机制精准阻断。"
    )
    r.table(
        "表2-6 典型考勤作弊与 Web 安全渗透对抗测试结果",
        [
            ["攻击类别", "红方攻击手段构造", "系统触发的防御层", "实测拦截现象与结果"],
            [
                "静态截图群发代签",
                "场内学生截取高清投屏原图发至微信群，场外学生在 12 秒后上传",
                "seal.slot_open 时隙窗口校验",
                "超过 5s 时隙 + 10s 宽限期，返回 422“二维码已过期”（100% 阻断）",
            ],
            [
                "即时通讯视频直播",
                "场内手机对准投影幕布开启微信视频通话与腾讯会议 720p 共享，场外翻拍/截帧",
                "seal.measure 率失真信息量下界",
                "实测还原信息量仅 6.8～24.1 kbit < 48 kbit，返回 422 拒止（100% 阻断）",
            ],
            [
                "高清平板照片冒充",
                "使用 iPad Pro 展示被代签学生高清正脸照，在镜头前左右平移旋转模拟转头",
                "YuNet 鼻尖相对眼距偏航比几何校验",
                "平面旋转不改变鼻尖与眼距透视投影比 r，判定“动作不符合提示”（100% 阻断）",
            ],
            [
                "正脸本人+侧脸换人",
                "第 1 帧拍缺勤者打印正脸，第 2、3 帧由场内同伴真人转头凑齐偏航角",
                "SFace 跨帧同人余弦一致性校验",
                "侧脸与正脸余弦相似度 0.08 < 0.30，活体核验直接拒绝（100% 阻断）",
            ],
            [
                "挑战抓包并发重放",
                "BurpSuite 拦截合法三帧数据包，使用 10 并发线程同时重放同一 challenge_id",
                "consume_challenge 原子 UPDATE 提交",
                "仅首个请求进入推理，其余 9 个并发请求全部返回 409 失效（100% 阻断）",
            ],
            [
                "虚报超大定位误差",
                "篡改前端 JSON 报文上报距离教室 2 km 但 accuracy=5000 m 企图撑大容差",
                "LOCATION_ACCURACY_CAP_M=50 截断",
                "补偿上限锁死在 50 m，实测判定距离超界失败（100% 阻断）",
            ],
            [
                "横向越权遍历资源",
                "登录教师 B 账号遍历请求 /api/teacher/courses/1..50 及学生私密人脸照片 URL",
                "get_owned_* 与 files 选课关联守卫",
                "统一返回无差异 404“不存在”，零敏感数据泄露且无法探测规模（100% 阻断）",
            ],
            [
                "报表公式远程执行",
                "注册显示名为 '=cmd|...!'A0 的恶意账号选课，诱导教师导出并用 Excel 打开",
                "teacher._cell 危险前缀单引号净化",
                "单元格被强制存为纯文本字符串而非可执行公式（100% 阻断）",
            ],
        ],
        [1450, 2450, 2050, 2530],
    )

    r.sub("3. 阶梯教室多机型真机模拟试点与缺陷修复闭环")
    r.p(
        "在系统验收阶段，课题组借用学院 150 座多媒体阶梯教室组织了 30 名学生志愿者（覆盖表2-1 所述 6 款主流 iOS 与 "
        "Android 机型），分前排（距幕布约 3 m）、中排（约 8 m）、后排（约 14～15 m）三个区域开展 4 轮完整课堂模拟试点"
        "（含开课签到、课中突击续签、迟到补报、定位漂移申诉与课末签退，共产生 120 人次课堂考勤样本）。运行 "
        "tests/calibration_report.py 统计校准日志表明：前排与中排学生 1.0× 默认焦距一次扫码通过率达 97.5%（实测中位信息量"
        " 76.4 kbit）；后排学生在启用 2.0×～2.5× 光学或数码变焦后，取景框内签到码宽度稳定落在 580～740 px 区间，一次"
        "扫码通过率达 92.5%，重拍一次后累计通过率达 100%；三步随机动作活体平均耗时 5.2 秒，通过率 96.7%；4 轮试点中"
        "出现 1 例地下一层边缘座位 GNSS 漂移超界，经单因子申诉由教师在 15 秒内复核通过，最终综合考勤准确率达 99.2%"
        "（仅 1 人次因中途未注意续签倒计时超时记缺勤）。研发与试点全周期内发现并完成回归闭环的典型工程缺陷见表2-7。"
    )
    r.table(
        "表2-7 联调与模拟试点阶段发现的典型工程缺陷及修复闭环记录",
        [
            ["缺陷编号", "发现阶段", "缺陷现象与根因定位", "工程修复方案与回归验证"],
            [
                "BUG-01",
                "早期活体联调",
                "前置摄像头预览做了水平镜像，早期抓帧直接截取镜像画布导致左转与右转偏航角符号颠倒",
                "确立“CSS scaleX(-1) 仅作用于 video 预览元素、Canvas 直接绘制原始未镜像视频帧”规范并校准 STEP_SIGN",
            ],
            [
                "BUG-02",
                "高分屏投屏测试",
                "Retina 屏幕（DPR=2）下 Canvas 逻辑尺寸非 224 整数倍，浏览器双线性插值导致相邻噪声格灰阶混叠，信息量跌落约 35%",
                "在投屏页引入基于 window.devicePixelRatio 的向下取整像素对齐算法 fit() 并开启 pixelated 渲染，实测恢复满额 kbit",
            ],
            [
                "BUG-03",
                "Android 变焦联调",
                "快速拖动变焦滑块时连续触发数十次 track.applyConstraints，造成部分安卓机型相机预览卡死约 1.5 秒",
                "在 lensZoom 控制器中实现 pending/applying 在途请求折叠队列，滑块高频移动仅透传最新倍率，拖动丝滑无卡顿",
            ],
            [
                "BUG-04",
                "跨时区边界测试",
                "北京时间凌晨 00:30 模拟开课时，UTC 日期仍处前一日，导致按本地日期提交的请假单未能命中豁免",
                "新增 attendance.lesson_date() 统一将 UTC 开课时间投影至 ENTRO_SIGN_TIMEZONE 本地日历日后再比对请假日期",
            ],
            [
                "BUG-05",
                "报表导出联调",
                "Windows 平台中文版 Excel 双击打开 UTF-8 CSV 考勤表出现中文表头与姓名乱码",
                "在导出字节流起始位置显式前置 UTF-8 BOM（\\ufeff）并补充 RFC 5987 filename* 编码，测试全平台正常显示",
            ],
        ],
        [950, 1250, 3130, 3150],
    )


def chapter3(r: Report) -> None:
    r.h2("3.1 信息论、密码学与多媒体编码理论研习")
    r.p(
        "面对“如何在无专用硬件辅助下从原理上阻断实时视频通话转播”这一开放性复杂工程难题，课题组在立项之初没有盲目"
        "堆砌经验规则，而是系统查阅并精读了信息论、密码学与现代视频编码领域的经典文献与国际标准，打通了从基础数学"
        "定理到可运行工程代码的完整转化链路（表3-1）。"
    )
    r.p(
        "在信息论与统计信号处理方面，团队研读了 Shannon 的通信数学理论奠基论文[1]与 Cover、Thomas 所著《信息论基础》"
        "[2]，深入掌握了连续随机变量的微分熵、互信息、信道容量及数据处理不等式（DPI），明确了任何图像后处理均无法"
        "凭空增加关于原始信源互信息的严格上界；进一步查阅 Berger 的《率失真理论》专著[11]，推导出均匀分布信源相较于"
        "同方差高斯信源的香农下界修正项 ½log₂(πe/6)，据此构建了 services/seal.py 中基于归一化重建均方误差的信息量下界"
        "估计器。针对相机光学模糊、卷帘快门混叠与非线性伽马色调失真联合均衡问题，团队溯源研读了 Hotelling 关于典型相关"
        "分析（CCA）的经典统计学论文[9]，利用 QR 正交三角分解与奇异值分解实现了数值稳定的连续 3 帧最佳线性组合重构。"
    )
    r.p(
        "在多媒体编码与密码学标准方面，团队对比研读了 H.264/AVC[4]、H.265/HEVC[5] 与 AV1[6] 三代主流视频编码标准的"
        "官方技术综述，剖析了宏块/编码树单元（CTU）划分、多参考帧运动估计、离散余弦/正弦变换量化与率失真优化（RDO）"
        "机理，从编码器内部工作机制证实“30 Hz 帧间统计独立的白化噪声场”可使帧间预测增益彻底归零。为防止攻击者由残损"
        "画面反推随机数内部状态，团队学习了 RFC 2104（HMAC 密钥哈希消息认证码）[7]与 NIST FIPS 202（SHA-3 及 SHAKE256 "
        "可扩展输出函数标准）[8]，并在 Python 后端与 TypeScript 前端同步实现了逐位对齐的密码学流式噪声展开器。"
    )
    r.table(
        "表3-1 核心理论文献、技术标准与系统工程问题映射汇总",
        [
            ["学科领域", "核心研读文献与标准", "提炼的关键理论或准则", "在本系统中的工程落地位置"],
            [
                "信息论与率失真",
                "Shannon[1]；Cover & Thomas[2]；Berger[11]",
                "信道容量预算、数据处理不等式、均匀信源率失真香农下界",
                "ES2 签到码 48 kbit 阈值论证与 seal.measure 信息量累加器",
            ],
            [
                "多元统计与几何",
                "Hotelling[9]；Hartley & Zisserman[10]；RANSAC[24]",
                "典型相关分析（CCA）、射影几何单应变换与鲁棒外点剔除",
                "同步环 32 切片三轮亚像素单应重拟合与卷帘快门 3 帧混叠均衡",
            ],
            [
                "视频与条码标准",
                "H.264[4]；HEVC[5]；AV1[6]；ISO 18004[23]",
                "帧间运动补偿失效条件、VBV 码率控制特性、Version 2 QR 结构",
                "tests/seal_channels.py 多编码器转播信道仿真与中心索引头设计",
            ],
            [
                "现代密码学",
                "RFC 2104 (HMAC)[7]；FIPS 202 (SHAKE256)[8]；Argon2[17]",
                "伪随机函数（PRF）域分离、可扩展输出函数、内存困难型哈希",
                "检查点时隙种子派生、同步环与噪声场生成、用户口令安全存储",
            ],
            [
                "生物特征与几何",
                "YuNet[12]；SFace[13]；纹理防伪[18]；Haversine[14]",
                "轻量级人脸五关键点检测、超球面余弦度量、球面大圆距离",
                "随机三步转头偏航角活体、同人一致性核验与 50 m 截断定位判定",
            ],
            [
                "访问控制与合规",
                "NIST ABAC[3]；RBAC[15]；RFC 6265[16]；个保法[22]",
                "四元属性联合授权、角色最小权限、同源安全 Cookie、隐私最小化",
                "四因子考勤模型、路由守卫、404 反枚举隔离与脱敏校准日志",
            ],
            [
                "软件工程规范",
                "Pressman[20]；软件工程导论[21]；ISO 25010[25]；OAS 3.1[26]",
                "增量迭代生命周期、质量属性模型、契约驱动开发与确定性测试",
                "六阶段敏捷迭代、OpenAPI+orval 自动代码生成与可注入时钟测试",
            ],
        ],
        [1350, 2150, 2480, 2500],
    )

    r.h2("3.2 计算机视觉、访问控制模型与数据安全规范学习")
    r.p(
        "在计算机视觉与生物识别方向，团队深入学习了 Hartley 与 Zisserman 的《计算机视觉中的多视图几何》[10]以及 Fischler "
        "与 Bolles 的经典 RANSAC 论文[24]，掌握了平面透视投影单应矩阵（Homography）的自由度特性、局部互相关抛物线亚像素"
        "插值及外点抑制策略，成功解决了仅靠中心小尺寸二维码外推全幅网格时边缘严重失配的工程难题。针对移动端轻量级人脸"
        "验证，团队精读了 YuNet[12] 与 SFace[13] 的原始论文，理解了无锚框（Anchor-free）毫秒级关键点回归架构与 Sigmoid "
        "约束超球面损失函数在低质量前置图像上的判别优势；同时调研了基于彩色纹理分析的被动活体防伪文献[18]，结合实测中"
        "不同品牌手机前置 ISP 美颜滤波带来的分布偏移，自主设计了更稳健的“随机姿态挑战 + 鼻眼几何偏航比 + 跨帧特征一致性”"
        "主动活体方案。"
    )
    r.p(
        "在系统安全架构与法律合规方面，团队对照 NIST SP 800-162 指南[3]与 Sandhu 经典 RBAC 论文[15]，厘清了静态角色访问"
        "控制与动态上下文属性访问控制的分工边界：以 RBAC 隔离师生管理控制面，以 ABAC 建模单次出勤的多因子数据面。同时"
        "学习了 RFC 6265 HTTP 状态管理规范[16]、Argon2 密码哈希标准[17]、OWASP 电子表格公式注入防护指南以及《中华人民"
        "共和国个人信息保护法》[22]，将“令牌仅存哈希”“跨租户越权返回 404”“生物识别特征不出校”“校准日志默认不存原图”"
        "逐条落实为可自动化断言的代码约束。"
    )

    r.h2("3.3 现代异步全栈工程技术与软件生命周期方法论沉淀")
    r.p(
        "在工具链与全栈工程实践层面，课题组成员完成了从“能写出运行脚本”到“构建生产级可维护软件系统”的能力跨越："
        "（1）后端深入掌握了 Python AsyncIO 协程调度模型、FastAPI 嵌套依赖注入树以及 SQLAlchemy 2.0 异步会话机制，深刻"
        "理解了同步 CPU 计算阻塞事件循环与异步 ORM 隐式懒加载两大常见工程陷阱，形成了 run_in_threadpool 计算隔离、显式"
        "批量预取与 SAVEPOINT 嵌套事务并发幂等的标准编码范式；（2）前端系统掌握了 Svelte 5 全新的编译期细粒度信号（Runes）"
        "状态管理、TanStack Query 轮询与乐观失效机制、Canvas 2D 底层类型化数组高速像素渲染，以及移动端浏览器安全上下文"
        "下的 MediaStream PTZ 硬件变焦与中心裁剪降级技术；（3）在软件工程方法论上，完整实践了参考 Pressman《软件工程："
        "实践者的研究方法》[20]定制的需求建模、架构选优、契约先行、两阶段解耦演进、可注入时钟测试驱动及同源自动化部署"
        "全生命周期流程，深切体会到严谨的前期抽象设计（如统一检查点模型与纯函数状态归约）对降低后期需求扩展与维护成本"
        "的决定性价值。"
    )


def chapter4(r: Report) -> None:
    r.h2("4.1 软件工程全生命周期迭代规划与里程碑管控")
    r.p(
        "本课题自 2026 年 9 月上旬正式立项至 2027 年 1 月上旬结题验收，历时四个月。为有效管控高信息量防转播算法研究"
        "的不确定性并保障全栈业务按期高质量交付，团队采用融合原型演进与敏捷 Scrum 的双周迭代（Sprint）开发模型，将"
        "整个软件工程生命周期科学划分为六个紧密衔接的迭代阶段（图4-1，表4-1）。每个迭代周期均明确设定准入条件、核心"
        "工程活动、可验证交付物与里程碑评审门禁，确保需求、设计、编码、测试与部署各环节闭环推进、零技术债堆积。"
    )
    r.figure("图4-1 课题双周敏捷迭代全生命周期推进路线", SPRINT_ROADMAP, height="6.2cm")
    r.table(
        "表4-1 项目六个敏捷迭代阶段（Sprint 1—Sprint 6）里程碑与交付物汇总",
        [
            ["迭代阶段", "时间周期", "核心软件工程生命周期活动", "阶段里程碑交付物与验收情况"],
            [
                "Sprint 1\n需求与建模",
                "2026.09.07—\n2026.09.20",
                "课堂考勤痛点调研、攻击者威胁建模、可行性论证、用例分析及率失真与 ABAC 理论推导",
                "《需求规格与可行性分析文档》、ES2 签到码数学模型初稿（100% 完成）",
            ],
            [
                "Sprint 2\n概要与详细设计",
                "2026.09.21—\n2026.10.11",
                "六层体系结构设计、12 张数据库表物理建模、两级状态归约算法设计、OpenAPI 接口契约定义",
                "《系统概要与详细设计说明书》、冻结版 ER 图与接口契约规范（100% 完成）",
            ],
            [
                "Sprint 3\nv1 主干原型",
                "2026.10.12—\n2026.11.08",
                "uv/Vite+ 可复现环境搭建、会话与 RBAC 守卫、建课选课开课主干、ES1 动态码桩模块与中期检查",
                "可运行 v1 全栈原型、orval 自动生成管线、《中期报告》（100% 完成）",
            ],
            [
                "Sprint 4\n核心算法攻关",
                "2026.11.09—\n2026.11.29",
                "ES2 签到码 Python/TS 双端编解码、双信道物理仿真定参、随机三步动作活体与双模变焦扫码",
                "seal.py / seal.ts、seal_channels.py 仿真套件、FaceCapture 与常驻投屏页（100% 完成）",
            ],
            [
                "Sprint 5\n业务收口与测试",
                "2026.11.30—\n2026.12.18",
                "15 分钟迟到通道、单因子申诉、自然日请假豁免、人工覆写、防注入 CSV 导出及自动化测试套件",
                "attendance 完整归约模块、校准采样器、13 项全绿单元与集成测试（100% 完成）",
            ],
            [
                "Sprint 6\n部署压测与结题",
                "2026.12.19—\n2027.01.08",
                "SPAStaticFiles 同源托管、Caddy HTTPS 部署、Locust 并发压测、阶梯教室真机试点与报告撰写",
                "生产级完整交付系统、压测与试点评估数据、《总结报告》与答辩材料（100% 完成）",
            ],
        ],
        [1350, 1350, 3130, 2650],
    )

    r.h2("4.2 团队成员角色定位、独立工作完成情况与责任担当")
    r.p(
        "课题组由吴俊超、宋玉昂、张昊宇、潘君四名软件工程专业本科生组成。团队根据成员专业特长与模块技术特征，按照"
        "“架构与防转播算法”“后端业务与数据安全”“前端交互与高帧率渲染”“计算机视觉与质量工程”四个正交领域明确划分"
        "角色边界与质量责任（表4-2），每位成员均独立主导了核心子系统的全生命周期设计、编码与验证工作。"
    )
    r.table(
        "表4-2 团队成员角色分工、全周期完成工作与质量责任详表",
        [
            ["姓名与学号", "团队角色定位", "全周期独立完成的核心工程任务", "承担的工程与质量责任"],
            [
                "吴俊超（组长）\n2024090906021",
                "项目负责人、系统架构师与防转播算法负责人",
                "统筹六阶段迭代与架构评审；推导率失真防转播模型并实现 services/seal.py 六步配准与 CCA 算法；搭建 uv/Vite+/orval 工具链；主导总结报告统稿",
                "对项目整体进度、顶层架构合理性、ES2 算法理论严密性及跨模块集成质量负总责",
            ],
            [
                "宋玉昂\n2024090912004",
                "后端核心研发与数据安全负责人",
                "设计实现 12 张异步 ORM 模型与 UTCDateTime；实现 Argon2 会话鉴权、RBAC 与 404 归属守卫；编写师生全部 29 个 REST 接口、纯函数考勤归约与防注入 CSV 导出",
                "对后端接口契约稳定性、高并发事务幂等性、考勤状态一致性及 Web 安全防越权负责",
            ],
            [
                "张昊宇\n2024090908014",
                "前端交互工程与实时渲染负责人",
                "构建 SvelteKit 5 SPA 架构与设计令牌体系；实现 seal.ts 与整数像素对齐 30 Hz 常驻投屏页；开发光学/数码双模变焦相机、Leaflet 选点器及全部 17 个前端路由页面",
                "对师生双端交互可用性、30 Hz 投屏帧率稳定性、多品牌移动浏览器兼容性与无障碍负责",
            ],
            [
                "潘君\n2024090908013",
                "计算机视觉算法与质量测试负责人",
                "实现 YuNet+SFace 线程安全引擎、五关键点偏航角活体与同人校验；开发 Haversine 定位与脱敏校准模块；编写双信道仿真器、FakeClock 集成测试套件并组织压测试点",
                "对活体人脸防伪准确率、双信道阈值标定科学性、自动化测试覆盖率及部署压测质量负责",
            ],
        ],
        [1550, 1550, 3230, 2150],
    )

    r.sub("1. 吴俊超（2024090906021，组长 / 系统架构师与防转播算法负责人）")
    r.p(
        "作为课题组长与系统架构师，吴俊超全面负责项目的需求边界把控、双周迭代排期、技术路线决策与跨端难点攻坚。在理论"
        "与算法层面，独立完成了实时视频转播信道的香农率失真建模，设计了 224×224 三层同心 ES2 签到码协议，并编写了后端"
        "核心模块 services/seal.py，攻克了外周同步环 32 切片抛物线亚像素模板匹配、三轮 RANSAC 单应重拟合、卷帘快门连续 "
        "3 帧循环能量定位及含非线性色调项的 QR-SVD 典型相关率失真估计算法。在工程基础设施层面，搭建了 Python uv + 前端"
        " Vite+ + OpenAPI/orval 自动化契约生成与静态门禁体系，设计了 SPAStaticFiles 同源托管与 Caddy 生产部署架构，并"
        "牵头组织各阶段设计评审、中期答辩及本总结报告的统筹撰写。"
    )

    r.sub("2. 宋玉昂（2024090912004，后端核心研发与数据安全负责人）")
    r.p(
        "宋玉昂独立承担了后端持久化数据层、安全鉴权框架、RESTful 业务路由层与考勤状态归约核心的设计与编码实现。在数据"
        "层完成了全部 12 张关系数据表（models.py）的约束建模、外键级联策略与自定义 UTCDateTime 时区归一化类型（db.py）；"
        "在安全层实现了基于 Argon2id 的口令哈希、SHA-256 摘要不透明会话、RBAC 角色依赖及防枚举 404 资源归属守卫"
        "（auth.py、routers/files.py）；在业务层完整开发了教师端与学生端全部路由接口（routers/teacher.py、student.py），"
        "落地了基于 SQLite SAVEPOINT 的高并发幂等扫码、原子挑战核销防重放、带 UTF-8 BOM 与公式前缀净化的 CSV 报表导出，"
        "并编写了 services/attendance.py 的 5 次批量预取协程与两级纯函数状态归约引擎。"
    )

    r.sub("3. 张昊宇（2024090908014，前端交互工程与实时渲染负责人）")
    r.p(
        "张昊宇负责整个 SvelteKit 5 单页前端工程的架构搭建、视觉规范落地、实时密码学图形渲染与移动端硬件接口适配。"
        "制定了全站 CSS 设计令牌与窄屏/宽屏差异化响应式规范（app.css），开发了 AppBar、Sheet、ConfirmButton、StatusDot "
        "与动态加载 Leaflet 的 MapPicker 等公共组件，并高质量完成了师生两端全部 17 个业务路由页面。针对高信息量签到码"
        "前端渲染挑战，基于 @noble/hashes 编写了 src/lib/seal.ts，与后端逐字节对齐 SHAKE256 展开逻辑，并在常驻投屏页实现"
        "了基于 devicePixelRatio 的整数物理像素对齐与 Uint32Array 零拷贝 30 Hz 渲染循环；针对阶梯教室远距拍摄痛点，封装"
        "了 src/lib/camera.ts，实现 Android PTZ 光学变焦在途请求折叠与 iOS Safari 中心裁剪数码变焦的平滑自适应切换。"
    )

    r.sub("4. 潘君（2024090908013，计算机视觉算法与质量测试负责人）")
    r.p(
        "潘君主导了移动端活体人脸识别引擎、地理围栏计算、运行指标校准采样以及全生命周期测试验证体系的建设。在算法服务"
        "侧，独立开发了 services/face.py（实现 ONNX 模型原子下载、线程安全推理锁、五关键点归一化偏航比计算、随机三步"
        "动作挑战校验与跨帧同人余弦一致性判定）、services/geo.py（Haversine 球面距离与 50 m 精度截断包络）以及 "
        "services/calibration.py 与 tests/calibration_report.py 脱敏采样分析工具，并协同前端联调了 FaceCapture.svelte 镜像"
        "预览与原始帧抓拍逻辑。在质量保障侧，搭建了基于 FakeClock 与 FakeFaceEngine 的 pytest 测试夹具（conftest.py），"
        "独立编写了双信道物理仿真器（seal_channels.py）标定 48 kbit 默认阈值，完成了跨语言 SHA-256 一致性测试、12 组全链路"
        "后端集成测试、Locust 并发负载压测、红蓝攻防渗透测试及阶梯教室 6 款移动真机的现场模拟试点。"
    )

    r.h2("4.3 工程协作机制、代码评审规范与指导教师交流复盘")
    r.p(
        "良好的团队工程规范是四名成员在四个月内高效协同交付上万行全栈系统而未发生严重集成返工的核心保障。团队在项目"
        "启动周即制定并严格执行了四项协作制度："
    )
    r.p(
        "（1）Git 功能分支工作流与提交规范：主干 main 分支开启受保护策略，禁止直接推送；每项需求或缺陷均拉取独立的 "
        "feat/* 或 fix/* 短生命周期分支，提交信息严格遵循 Conventional Commits 规范。合并请求（PR）必须同时通过四道"
        "自动化静态与测试质量门禁（uv check、uvx ruff check、vp check、uv run pytest），并经至少一名非作者成员逐行完成"
        "代码评审（Code Review）后方可合入主干。"
    )
    r.p(
        "（2）契约驱动的零阻塞前后端并行机制：每当涉及新增或修改接口时，由后端负责人宋玉昂与前端负责人张昊宇先行在"
        " Pydantic Schema 中对齐字段定义，合入路由骨架后执行 vp run api 自动刷新前端 TypeScript 接口文件 src/lib/api.ts。"
        "前端可立即基于强类型签名并行开发界面组件，彻底消除了传统口头约定文档滞后引发的联调摩擦。"
    )
    r.p(
        "（3）跨语言算法基准锁死机制：针对吴俊超负责的 Python 校验端与张昊宇负责的 TypeScript 投屏端协同开发场景，双方"
        "在 Sprint 4 初期即共同确立了固定输入与第 7 帧像素矩阵 SHA-256 黄金摘要，任何一侧重构性能优化只要破坏逐字节"
        "等价性即在本地单测阶段秒级暴露。"
    )
    r.p(
        "（4）常态化双例会与指导教师阶段研讨机制：团队每周三晚开展线上技术同步短会（15～20 分钟，聚焦接口阻塞与风险"
        "预警），每周末开展线下集成走查与迭代复盘；同时在关键架构与算法节点定期向指导教师陈佳老师汇报进展、请教方案"
        "取舍（表4-3），老师的建设性指导多次帮助团队规避了过度设计与落地盲区。"
    )
    r.table(
        "表4-3 团队沟通例会制度与指导教师阶段性研讨指导记录",
        [
            ["研讨时间与阶段", "汇报主题", "陈佳老师核心指导意见", "团队采纳与工程改进措施"],
            [
                "2026.09 下旬\n立项与需求评审",
                "防代签方案初稿与多因子选型",
                "指出单纯检测屏幕摩尔纹易受教室投影幕布失效影响，建议从信道带宽与信息量角度寻找可定量论证的突破口",
                "确立基于香农率失真下界的 30 Hz 白化噪声场方案，并将多因子纳入 NIST ABAC 框架统一建模",
            ],
            [
                "2026.10 中旬\n架构与详细设计",
                "核心算法研发风险与进度平衡",
                "建议将高难度图像防转播算法与常规考勤业务解耦，先用简单动态码跑通全流程，避免算法卡壳拖慢整体进度",
                "制定 ES1 桩模块到 ES2 高信息量码的两阶段平滑替换路线，抽象单一扫码校验入口",
            ],
            [
                "2026.11 下旬\n中期检查复盘",
                "大教室后排扫码率与异常考勤闭环",
                "提醒关注阶梯教室后排远距离拍摄占比过小及请假、迟到、单因子误拒的真实教学管理人性化诉求",
                "新增前端光学/数码双模变焦与常驻投屏页，补齐 15 分钟迟到、单因子申诉、自然日请假豁免与人工覆写",
            ],
            [
                "2026.12 下旬\n试点与验收评审",
                "双信道仿真数据、真机试点与隐私保护",
                "肯定双信道实验数据的说服力，强调校准采样与文件接口必须严守学生人脸隐私边界，补充防报表注入细节",
                "落实校准日志默认不存原图、跨教师 404 隔离与 CSV 导出公式前缀转义，完善总结报告定量分析",
            ],
        ],
        [1450, 1550, 2730, 2750],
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
    (
        "Fischler M A, Bolles R C. Random sample consensus: A paradigm for model fitting with applications to "
        "image analysis and automated cartography[J]. Communications of the ACM, 1981, 24(6): 381-395."
    ),
    (
        "ISO/IEC 25010:2011. Systems and software engineering — Systems and software Quality Requirements and "
        "Evaluation (SQuaRE) — System and software quality models[S]. Geneva: ISO, 2011."
    ),
    (
        "OpenAPI Initiative. OpenAPI Specification v3.1.0[S/OL]. (2021-02-15)[2026-10-12]. "
        "https://spec.openapis.org/oas/v3.1.0.html."
    ),
]


def references(r: Report) -> None:
    """保留模板第二条参考文献上的下一页分节符：第一条填首篇，中间插入在第二条之前，第二条填末篇。"""
    first, second = REFERENCE_PROTOTYPES
    r.set(para(first), {"text": REFERENCES[0]})
    for text in REFERENCES[1:-1]:
        r.send(
            {
                "command": "add",
                "parent": "/body",
                "type": "paragraph",
                "before": para(second),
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
                    "size": "10.5pt",
                    "size.cs": "10.5pt",
                },
            }
        )
    r.set(para(second), {"text": REFERENCES[-1]})


def acknowledgements(r: Report) -> None:
    r.anchor = para(ACK_PLACEHOLDER)
    r.p(
        f"本总结报告及“{TOPIC}”的全部研发与测试工作，是在指导教师{ADVISOR}老师的悉心指导与严格把关下顺利完成的。"
        f"从课题立项初期对高校考勤真实痛点与流媒体代签威胁的深入剖析，到引导我们将直观的防作弊构想提炼为基于香农"
        f"率失真理论的定量工程模型，再到中期检查阶段提醒我们兼顾大教室远距取景可用性、异常考勤人文关怀与生物特征"
        f"隐私安全，{ADVISOR}老师始终以严谨治学的态度、敏锐的工程洞察力与温和耐心的启发为我们指明方向，令课题组全体"
        f"成员受益匪浅。谨在此向{ADVISOR}老师致以最诚挚的敬意与衷心的感谢！"
    )
    r.p(
        f"感谢电子科技大学{COLLEGE}及《{COURSE}》课程教学组的各位老师。学院为我们提供了贴近真实产业标准的综合工程"
        "实践平台、多媒体阶梯教室测试场地及规范完备的过程管理体系，使我们得以完整经历需求工程、概要与详细设计、"
        "理论推演、全栈编码、自动化验证与部署运维的软件工程全生命周期洗礼，真正将课堂所学的计算机理论知识融会贯通"
        "于复杂工程系统实践。"
    )
    r.p(
        "同时，衷心感谢在系统模拟课堂试点与多机型兼容性测试期间热情参与、贡献宝贵体验反馈的三十余位同学志愿者，"
        "正是大家在不同排距、不同光线与不同手机型号下的真实使用反馈，帮助我们精准定位并打磨了双模变焦、动作引导与"
        "容差边界等关键细节。最后，感谢课题组四位伙伴吴俊超、宋玉昂、张昊宇、潘君在四个月日夜兼程中的彼此信任、"
        "坦诚交流与默契配合，这段共同推导公式、审查代码、攻克难题的时光将成为我们本科生涯弥足珍贵的工程记忆。"
    )
    r.remove([ACK_PLACEHOLDER])


def fix_toc(r: Report) -> None:
    """将预渲染目录切换为模板目录样式，并减去前置摘要与目录物理页偏移，使正文页码从 1 起算一致。"""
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
    with officecli.open(OUTPUT) as raw_doc:
        doc = typing.cast(officecli.Document, raw_doc)
        r = Report(doc)
        r.set("/", {"title": f"{COURSE}总结报告：{TOPIC}", "author": MEMBERS[0][1]})
        restyle(r)
        abstract(r)
        contents(r)
        r.remove(CH1_PLACEHOLDERS)
        with r.section(CH1_END):
            chapter1(r)
        with r.section(CH2_END):
            chapter2(r)
        with r.section(CH3_END):
            chapter3(r)
        with r.section(CH4_END):
            chapter4(r)
        references(r)
        acknowledgements(r)
        r.send({"command": "refresh"})
        fix_toc(r)


if __name__ == "__main__":
    main()
