# EntroSign v1：考勤系统完整实现

## Context

`docs/PLAN.md` 描述了一个高校课程考勤系统：FastAPI 后端（SQLite + SQLAlchemy async，单 Opaque Token Session + Cookie + RBAC），SvelteKit SPA 前端（学生端以窄屏为主，教师端以宽屏为主）。教师管理课程、邀请学生、发起课堂（签到 → 任意次续签 → 至多一次签退 → 下课）、投屏 5 秒刷新的二维码、审核申请、随时修改考勤；学生拍二维码上传加入，再做人脸（活体 + 识别）和定位，失败一项可申请、两项都失败即失败；迟到 15 分钟内可只做人脸 + 定位再送迟到审核；请假上传凭据审核。v1 不做抗视频编解码的图像加密算法，直接用原始二维码，服务端校验给窗口期。

仓库现状：只有脚手架。`src/entro_sign/__init__.py` 是 hello-world FastAPI（`/`、`/items/{id}`），`src/routes/+page.svelte` 是空页，`src/lib/api.ts` 是 orval 生成的示例客户端。全部替换。

已定下的选择：

- 人脸：本地 OpenCV（YuNet 检测 + SFace 识别），活体用服务端随机下发的「正脸/左转/右转」动作挑战。
- 地图：Leaflet + OpenStreetMap 瓦片（WGS84，与浏览器 Geolocation 同坐标系，无需转换）。
- 账号：开放注册；注册教师需填服务端配置的教师注册码 `ENTRO_SIGN_TEACHER_CODE`。
- 迟到窗口：从签到开始（`checkin.opened_at`）计 15 分钟；二维码放映结束后、该时间点之前可迟到签到。

工具链约束（AGENTS.md）：用全局 `vp`/`vpx`，不用 pnpm/vite；路径别名用 `package.json#imports`（已有 `#lib/*` → `./src/lib/*.ts`）；UI 设计前读 `skill://design-taste-frontend` 与 `DESIGN.md`，写 UI 文案前读 `skill://humanizer-zh`；不加多余的副标题/说明文字。

---

## Approach

### 第 0 步：依赖与配置

1. Python 依赖（仓库根目录）：
   `uv add aiosqlite "pwdlib[argon2]" "opencv-python-headless>=4.13,<5" zxing-cpp numpy pydantic-settings`
   `uv add --dev pytest`
   （OpenCV 5 已发布但 `FaceDetectorYN`/`FaceRecognizerSF` 的 API 以 4.x 为准，故锁 `<5`。）
2. 前端依赖：`vp add -D leaflet @types/leaflet uqr @fontsource-variable/inter`（现有依赖全在 devDependencies，沿用）。
3. `.gitignore` 追加一行 `data`。
4. `vite.config.ts`：在 `defineConfig` 里加 `server: { proxy: { "/api": "http://127.0.0.1:8000" } }`。
5. 新建 `orval.config.ts`：
   ```ts
   import { defineConfig } from "orval";
   export default defineConfig({
     api: {
       input: "http://localhost:8000/openapi.json",
       output: {
         target: "src/lib/api.ts",
         client: "svelte-query",
         httpClient: "fetch",
         override: { fetch: { includeHttpResponseReturnType: false, forceSuccessResponse: true } },
       },
     },
   });
   ```
   `package.json` 的 `"api"` 脚本改为 `"orval"`。效果：生成函数直接返回数据，非 2xx 抛出 `Error & { status: number; info: unknown }`（已在 `@orval/fetch@8.48.0` 源码中确认 `throwOnError`/`returnData` 行为）。若生成结果仍返回 `{data,status,headers}` 信封，则改用 `override.mutator` 指向 `src/lib/fetcher.ts` 中自写的 `customFetch(url, init)`：`fetch` 后 `!res.ok` 时抛同形状错误、否则返回解析后的 JSON。

### 第 1 步：后端骨架（`src/entro_sign/`）

模块划分（全部新建，删除 `__init__.py` 里的示例路由）：

- `__init__.py`：仅 `from entro_sign.main import app`（保持 `fastapi dev -e entro_sign:app` 可用）。
- `settings.py`：`class Settings(BaseSettings)`，`model_config = SettingsConfigDict(env_prefix="ENTRO_SIGN_")`；字段 `data_dir: Path = Path("data")`、`teacher_code: str = ""`（为空则禁止注册教师）、`timezone: str = "Asia/Shanghai"`、`cookie_secure: bool = False`、`session_ttl_days: int = 30`。`@lru_cache def get_settings() -> Settings`。
- `clock.py`：`def now() -> datetime: return datetime.now(UTC)`。所有业务代码以 `from entro_sign import clock` 后调用 `clock.now()`（禁止 `from entro_sign.clock import now`），测试通过 monkeypatch `entro_sign.clock.now` 控制时间。
- `constants.py`：`QR_PERIOD_S = 5`、`QR_GRACE_S = 10`、`LATE_WINDOW = timedelta(minutes=15)`、`FACTOR_WINDOW = timedelta(minutes=10)`、`MAX_ATTEMPTS = 3`、`LOCATION_ACCURACY_CAP_M = 50`、`FACE_MATCH_THRESHOLD = 0.363`、`FACE_CONSISTENCY_THRESHOLD = 0.3`、`CHALLENGE_TTL = timedelta(seconds=120)`、`MAX_UPLOAD_BYTES = 8 * 1024 * 1024`、`SESSION_COOKIE = "entro_session"`。
- `db.py`：
  - `class Base(DeclarativeBase)`。
  - `class UTCDateTime(TypeDecorator)`：`impl = DateTime`，`cache_ok = True`；写入时转 UTC 后去 tzinfo，读出时补 `tzinfo=UTC`（SQLite 不保存时区）。所有时间列用它。
  - `init_engine(settings)`：`create_async_engine(f"sqlite+aiosqlite:///{settings.data_dir / 'entro_sign.db'}")`，在 `engine.sync_engine` 的 `"connect"` 事件里执行 `PRAGMA foreign_keys=ON`；`async_sessionmaker(engine, expire_on_commit=False)`。
  - `async def get_db() -> AsyncIterator[AsyncSession]` 依赖。
  - `async def create_all()`：`Base.metadata.create_all`（v1 不引入 Alembic）。
- `main.py`：`lifespan` 中创建 `data_dir`、`data_dir/uploads`、`data_dir/models`，`init_engine`，`create_all`，退出时 `engine.dispose()`。`app = FastAPI(title="EntroSign", lifespan=lifespan, generate_unique_id_function=lambda route: route.name)`（让 operationId = 路由函数名，orval 生成 `teacherListCourses`/`createTeacherListCourses` 这类名字；因此所有路由函数名全局唯一，按下文命名）。`include_router(api_router)`（前缀 `/api`）。若 `Path("build/index.html")` 存在，挂载 `SPAStaticFiles(directory="build", html=True)` 于 `/`：子类化 `StaticFiles`，`get_response` 捕获 404 时返回 `index.html`（部署时与 API 同源，Cookie 才能用）。

ORM 模型（`models.py`）：**不定义 relationship**，一律显式 `select`（避免 async 懒加载异常）。所有子表外键 `ondelete="CASCADE"`。枚举用 `StrEnum` + `Enum(..., native_enum=False)`。

| 表                     | 字段                                                                                                                                                                                                                                                                                                                       |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `users`                | `id` pk；`username` unique；`password_hash`；`display_name`；`role: Role(teacher, student)`；`student_no: str \| None`；`created_at`                                                                                                                                                                                       |
| `auth_sessions`        | `token_hash` pk（token 的 sha256 hex）；`user_id` fk；`created_at`；`expires_at`                                                                                                                                                                                                                                           |
| `uploads`              | `id: str` pk（uuid4 hex）；`owner_id` fk；`path`（相对 `data_dir/uploads`）；`content_type`；`created_at`                                                                                                                                                                                                                  |
| `face_profiles`        | `user_id` pk fk；`embedding: LargeBinary`（float32 bytes）；`upload_id` fk（录入时正脸照）；`created_at`                                                                                                                                                                                                                   |
| `face_challenges`      | `id: str` pk（uuid4 hex）；`user_id` fk；`steps: JSON`（list[str]）；`expires_at`；`used: bool`                                                                                                                                                                                                                            |
| `courses`              | `id`；`teacher_id` fk；`name`；`invite_code` unique；`created_at`                                                                                                                                                                                                                                                          |
| `enrollments`          | (`course_id`, `student_id`) 复合 pk；`joined_at`                                                                                                                                                                                                                                                                           |
| `lessons`              | `id`；`course_id` fk；`started_at`；`ended_at \| None`；`lat`；`lng`；`radius_m: int`                                                                                                                                                                                                                                      |
| `checkpoints`          | `id`；`lesson_id` fk；`kind: CheckpointKind(checkin, recheck, checkout)`；`opened_at`；`closes_at`；`secret: LargeBinary`（32 字节随机）                                                                                                                                                                                   |
| `records`              | `id`；`checkpoint_id` fk；`student_id` fk；unique(`checkpoint_id`,`student_id`)；`created_at`；`late: bool`；`face_ok: bool \| None`；`face_attempts: int=0`；`face_upload_id \| None`；`location_ok: bool \| None`；`location_attempts: int=0`；`distance_m: float \| None`                                               |
| `requests`             | `id`；`student_id` fk；`kind: RequestKind(face, location, late, leave)`；`status: RequestStatus(pending, approved, rejected)`；`record_id \| None` fk；`course_id \| None` fk；`date: date \| None`；`reason: str`；`upload_id \| None`；`created_at`；`reviewer_id \| None`；`reviewed_at \| None`；`review_note \| None` |
| `attendance_overrides` | (`lesson_id`, `student_id`) 复合 pk；`status: LessonStatus`（仅 present/late/leave/absent）；`note: str`；`teacher_id`；`updated_at`                                                                                                                                                                                       |

邀请码：8 位，字母表 `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`，`secrets.choice` 生成，unique 冲突重试。

### 第 2 步：鉴权与 RBAC（`auth.py`、`routers/auth.py`）

- 密码：`pwdlib.PasswordHash.recommended()`。
- 登录/注册成功：`token = secrets.token_urlsafe(32)`，存 `sha256(token).hexdigest()`，`expires_at = now + session_ttl_days`；`response.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", secure=settings.cookie_secure, max_age=ttl 秒, path="/")`。
- 依赖：`current_user`（无 Cookie/找不到/过期 → 删除过期行并 401 `"请先登录"`）；`require_teacher`、`require_student`（角色不符 → 403 `"没有权限"`）。教师路由器 `APIRouter(prefix="/teacher", dependencies=[Depends(require_teacher)])`，学生路由器同理 `/student`。
- 资源归属：`get_owned_course(db, course_id, teacher)`、`get_owned_lesson`、`get_owned_checkpoint`、`get_owned_request` — 不属于该教师一律 404（`"课程不存在"`/`"课堂不存在"`/`"申请不存在"`），不泄露存在性。学生侧 `get_own_record` → 404 `"记录不存在"`。
- 路由（`/api/auth`）：
  - `auth_register` POST `/register` body `{username, password, display_name, role, student_no?, teacher_code?}`：`username` 匹配 `^[A-Za-z0-9_]{3,32}$`；`password` 8–128；`display_name` 1–32；`role=student` 时 `student_no` 必填 `^[A-Za-z0-9]{1,32}$`；`role=teacher` 时 `settings.teacher_code` 非空且等于 `teacher_code`，否则 403 `"教师注册码不正确"`；用户名重复 409 `"用户名已被使用"`。成功即登录并返回 `UserOut`。
  - `auth_login` POST `/login` `{username, password}` → 401 `"用户名或密码错误"`；成功返回 `UserOut`。
  - `auth_logout` POST `/logout`：删 session 行、清 Cookie，204。
  - `auth_me` GET `/me` → `UserOut{id, username, display_name, role, student_no, face_enrolled: bool}`。

### 第 3 步：上传与文件（`routers/files.py`）

- `upload_image` POST `/api/uploads`（任意已登录用户，multipart `file`）：`content_type` 不以 `image/` 开头 → 415 `"只能上传图片"`；超过 `MAX_UPLOAD_BYTES` → 413 `"图片太大"`；写入 `data_dir/uploads/{id}.{jpg|png|webp…}`，返回 `{id}`。
- 内部复用函数 `async def save_upload(db, owner_id, data: bytes, content_type) -> Upload`（人脸帧、请假凭据都用它）。
- `get_file` GET `/api/files/{upload_id}`：允许 `owner_id == user.id`，或 user 是教师且 owner 选修了该教师的任一课程；否则 404 `"文件不存在"`。返回 `FileResponse`。

### 第 4 步：二维码（`services/qr.py`）

- 令牌：`slot = floor(unix_ts / QR_PERIOD_S)`；`mac = base64url(HMAC_SHA256(checkpoint.secret, f"{checkpoint_id}.{slot}"))[:16]`（去 `=`）；令牌文本 `f"ES1.{checkpoint_id}.{slot}.{mac}"`。
- `def make_token(cp, now) -> tuple[str, int]`：返回令牌与距本 slot 结束的毫秒数 `refresh_in_ms`。
- `def parse_token(text) -> tuple[int, int, str] | None`。
- `def verify_slot(cp, slot, mac, now) -> bool`：`hmac.compare_digest`；`slot <= current_slot`；`(slot + 1) * QR_PERIOD_S + QR_GRACE_S >= now_ts`；`slot * QR_PERIOD_S >= opened_at_ts - QR_PERIOD_S`。
- `def decode_tokens(image_bytes) -> list[str]`：`cv2.imdecode(np.frombuffer(..., np.uint8), cv2.IMREAD_GRAYSCALE)`，为 `None` → 抛 422 `"图片无法读取"`；`zxingcpp.read_barcodes(img, formats=zxingcpp.BarcodeFormat.QRCode)`，返回以 `ES1.` 开头的 `.text` 列表。
- 解码是同步 CPU 任务，路由里用 `starlette.concurrency.run_in_threadpool` 调用。
- 二维码内容只是令牌字符串（不是 URL），只能在 App 内拍照上传，服务端解码——为将来替换成抗视频编解码的图像算法保留同一入口：`decode_tokens` 是唯一需要换掉的函数。

### 第 5 步：人脸引擎（`services/face.py`）

- 模型下载到 `data_dir/models/`，缺失时用 `httpx` 同步下载（跟随重定向）：
  - `face_detection_yunet_2023mar.onnx` ← `https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx`
  - `face_recognition_sface_2021dec.onnx` ← `https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx`
    （两个 URL 已确认 302 → `media.githubusercontent.com`，返回 200。）下载先写 `.part` 再 rename。
- `class FaceEngine`：构造时 `cv2.FaceDetectorYN.create(det_path, "", (320, 320), 0.8, 0.3, 5000)` 与 `cv2.FaceRecognizerSF.create(rec_path, "")`；内部 `threading.Lock` 串行化推理（OpenCV DNN 对象非线程安全）。
  - `_detect(img) -> np.ndarray`：`setInputSize((w, h))` 后 `detect`，返回 N×15（x,y,w,h, 5 个关键点 x/y, score）。
  - `_yaw(face) -> float`：`eye_mid_x = (f[4] + f[6]) / 2`，`eye_dist = hypot(f[6]-f[4], f[7]-f[5])`，`r = (f[8] - eye_mid_x) / eye_dist`（f[8] 为鼻尖 x）。
  - `_feature(img, face)`：`alignCrop` → `feature`，返回 128 维 float32。
  - `check_liveness(frames: list[bytes], steps: list[str]) -> LivenessResult`：`len(frames) != len(steps)` → 失败；逐帧 imdecode（失败 → `"没有检测到人脸"`）；人脸数 0 → `"没有检测到人脸"`，>1 → `"画面里有多张人脸"`；按步骤判定 yaw：`center` 要求 `|r| <= 0.12`，`left` 要求 `r >= 0.18`，`right` 要求 `r <= -0.18`（帧为未镜像的前置摄像头原始画面；用户向自己左边转头时鼻尖在原始画面中右移，r 为正）。不符 → `"动作不符合提示"`。各转头帧特征与正脸帧特征余弦 `< FACE_CONSISTENCY_THRESHOLD` → `"动作不符合提示"`。通过时返回正脸帧特征与正脸帧原始字节。阈值写成模块常量 `CENTER_MAX_YAW = 0.12`、`TURN_MIN_YAW = 0.18`，步骤到符号的映射放在一个字典 `STEP_SIGN = {"left": 1, "right": -1}`。
  - `match(feature, enrolled: bytes) -> bool`：`recognizer.match(f1, f2, cv2.FaceRecognizerSF_FR_COSINE) >= FACE_MATCH_THRESHOLD`。
  - `LivenessResult` 为 dataclass：`ok: bool`、`message: str | None`、`feature: np.ndarray | None`、`center_frame: bytes | None`。
- 依赖：`def get_face_engine() -> FaceEngine`，模块级单例，首次调用时下载模型并构造（测试用 `app.dependency_overrides[get_face_engine]` 替换为假引擎，不会触发下载）。路由里通过 `run_in_threadpool` 调用引擎方法。
- 挑战：`face_new_challenge` POST `/api/student/face/challenges` → `{id, steps, expires_at}`，`steps = ["center"] + random.sample(["left", "right"], 2)`，有效期 `CHALLENGE_TTL`。消费挑战的通用函数 `consume_challenge(db, challenge_id, user)`：不存在/不属于本人/已用/过期 → 409 `"验证已失效，请重试"`；否则标记 `used=True`。
- 录入：`face_enroll` POST `/api/student/face/enroll` multipart `challenge_id`、`frames: list[UploadFile]`：已有档案 → 409 `"已录入人脸"`；消费挑战；活体失败 → 422，detail 为失败 message；成功保存正脸帧为 Upload、写 `face_profiles`，返回 `UserOut`。
- 重置：教师 `teacher_reset_face` DELETE `/api/teacher/courses/{course_id}/students/{student_id}/face`（学生须在该课程中）删除档案，204。学生无法自行重录（防止他人代录）。

### 第 6 步：课程、邀请、课堂、检查点（教师侧，`routers/teacher.py`）

- 课程：
  - `teacher_list_courses` GET `/courses` → `[CourseOut{id, name, invite_code, student_count, active_lesson_id}]`。
  - `teacher_create_course` POST `/courses` `{name}`（1–64 字符）→ `CourseOut`。
  - `teacher_get_course` GET `/courses/{id}` → `CourseDetail{…CourseOut, students: [CourseStudent{id, display_name, student_no, face_enrolled, stats: StatusCounts}], lessons: [LessonSummary{id, started_at, ended_at, counts: StatusCounts}]}`，`StatusCounts{present, late, leave, absent, pending}`，lessons 按 `started_at` 倒序。
  - `teacher_rename_course` PATCH `/courses/{id}` `{name}`；`teacher_delete_course` DELETE `/courses/{id}`（`delete(Course)` 语句，靠 FK CASCADE 清理）。
  - `teacher_reset_invite` POST `/courses/{id}/invite-code` → 新码。
  - `teacher_remove_student` DELETE `/courses/{id}/students/{student_id}`。
- 课堂：
  - `teacher_start_lesson` POST `/courses/{id}/lessons` `{lat (-90..90), lng (-180..180), radius_m (20..1000), duration_s (30..1800)}`：该课程已有 `ended_at is None` 的课堂 → 409 `"这门课正在上课"`；同一事务创建 lesson 与 `kind=checkin` 的 checkpoint（`opened_at=now`，`closes_at=now+duration`，`secret=os.urandom(32)`）→ `LessonDetail`。
  - `teacher_get_lesson` GET `/lessons/{id}` → `LessonDetail{id, course: {id, name}, started_at, ended_at, lat, lng, radius_m, checkpoints: [CheckpointOut{id, kind, opened_at, closes_at, is_open}], roster: [RosterRow{student: CourseStudent 去掉 stats, status: LessonStatus, override: OverrideOut | None, checkpoints: [CheckpointCell{checkpoint_id, status: CheckpointStatus, record: RecordBrief | None}]}], pending_requests: int}`。`RecordBrief{id, late, face_ok, location_ok, distance_m, face_upload_id}`。roster 为当前选课学生，按 `student_no` 排序。
  - `teacher_open_checkpoint` POST `/lessons/{id}/checkpoints` `{kind: "recheck" | "checkout", duration_s (30..1800)}`：课堂已结束 → 409 `"课堂已结束"`；存在 `closes_at > now` 的检查点 → 409 `"还有正在放映的二维码"`；`kind=checkout` 且已有 checkout → 409 `"已经发起过签退"`；`kind=recheck` 且已有 checkout → 409 `"签退后不能再续签"`。
  - `teacher_close_checkpoint` POST `/checkpoints/{id}/close`：`closes_at = min(closes_at, now)`。
  - `teacher_checkpoint_qr` GET `/checkpoints/{id}/qr` → `{token, refresh_in_ms, closes_at}`；`now > closes_at` → 409 `"放映已结束"`。
  - `teacher_end_lesson` POST `/lessons/{id}/end`：已结束 → 409 `"课堂已结束"`；`ended_at=now`，并把仍开放的检查点 `closes_at` 改为 now。
  - `teacher_set_override` PUT `/lessons/{id}/students/{student_id}/override` `{status: present|late|leave|absent, note}`（upsert）；`teacher_clear_override` DELETE 同路径。随时可改，课中课后都行。

### 第 7 步：学生侧加入、扫码、迟到、人脸、定位（`routers/student.py`）

- `student_join_course` POST `/join` `{invite_code}`（大小写不敏感，先 `upper()`）：无此码 → 404 `"邀请码无效"`；已选则直接返回；→ `StudentCourse`。
- `student_list_courses` GET `/courses` → `[StudentCourse{id, name, teacher_name, active: ActiveLesson | None}]`；`ActiveLesson{lesson_id, started_at, open_checkpoint: CheckpointOut | None, late_checkpoint_id: int | None, late_until: datetime | None, records: [RecordOut]}`。`late_checkpoint_id/late_until` 仅当满足迟到条件（见下）且本人在该签到检查点无记录时给出；`records` 为本人在本课堂的全部记录。
- `student_get_course` GET `/courses/{id}` → `{id, name, teacher_name, lessons: [{lesson_id, started_at, ended_at, status: LessonStatus, checkpoints: [CheckpointCell]}]}`。未选课 → 404 `"课程不存在"`。
- `student_scan` POST `/scan` multipart `image`：
  1. 无人脸档案 → 409 `"请先录入人脸"`。
  2. `decode_tokens` 为空 → 422 `"没有识别到二维码"`。
  3. 逐个 `parse_token` 并取检查点；任何一个通过 `verify_slot` 即用它；全部失败 → 422 `"二维码已过期"`。
  4. 课堂已结束或 `now > closes_at + QR_GRACE_S` → 409 `"本次签到已结束"`。
  5. 未选该课 → 403 `"你不在这门课程中"`。
  6. 已有本人该检查点记录 → 直接返回它（幂等）；否则建 `late=False` 的记录。返回 `RecordOut`。
- `student_late_join` POST `/checkpoints/{id}/late`：要求选课、有人脸档案、`kind == checkin`、课堂未结束、`closes_at < now <= opened_at + LATE_WINDOW`、本人无记录；否则 409 `"现在不能迟到签到"`。建 `late=True` 记录，返回 `RecordOut`。
- `student_get_record` GET `/records/{id}` → `RecordOut{id, checkpoint: CheckpointOut, lesson_id, course_name, created_at, deadline (= created_at + FACTOR_WINDOW), late, face_ok, face_attempts, location_ok, location_attempts, distance_m, status: CheckpointStatus, requests: [RequestBrief{id, kind, status}]}`。
- 因子提交的共同前置（抽成 `ensure_factor_open(record, field)`）：该因子已有结论（非 None）→ 409 `"这一项已经完成"`；`now > record.created_at + FACTOR_WINDOW` → 409 `"已超过完成时限"`。
- `student_verify_face` POST `/records/{id}/face` multipart `challenge_id`、`frames`：消费挑战 → `check_liveness` → 通过则再 `match(feature, profile.embedding)`，不匹配 message `"与录入的人脸不匹配"`。`face_attempts += 1`；通过 → `face_ok=True`；失败且 `face_attempts >= MAX_ATTEMPTS` → `face_ok=False`。有正脸帧时保存为 Upload，写 `face_upload_id`。返回 `AttemptResult{record: RecordOut, ok, message}`（失败也是 200，message 给用户看）。
- `student_verify_location` POST `/records/{id}/location` `{lat, lng, accuracy (>=0)}`：`services/geo.py` 新写 `haversine_m(lat1, lng1, lat2, lng2)`（仓库无现成实现）；`ok = distance <= radius_m + min(accuracy, LOCATION_ACCURACY_CAP_M)`；写 `distance_m`；尝试次数与结论规则同人脸；失败 message `f"不在签到范围内（距离 {round(distance)} 米）"`。
- 两个因子接口在写完结果后都调用 `maybe_create_late_request(db, record)`：`record.late` 且 `face_ok`、`location_ok` 都非 None 且无 late 申请 → 自动建 `Request(kind=late, status=pending, record_id, reason="")`。

### 第 8 步：申请与审核

- `student_appeal` POST `/student/records/{id}/requests` `{kind: "face" | "location", reason (1–500), upload_id?}`：仅当 `record.late` 为假、该因子为 `False` 且另一因子为 `True` 才允许，否则 409 `"当前状态不能申请"`；同记录同 kind 已有申请 → 409 `"已经提交过申请"`；`upload_id` 须属于本人，否则 404 `"文件不存在"`。不设截止时间。
- `student_request_leave` POST `/student/leaves` `{course_id, date, reason (1–500), upload_id}`（凭据必填）：须已选课；同课程同日期已有 pending/approved 请假 → 409 `"这一天已经请过假"`。
- 请假覆盖当天全部签到：同课程、同日期（课堂开始时间按时区换算）存在 pending/approved 请假时，`student_scan` 与 `student_late_join` 返回 409 `"这天已请假，不用签到"`，`ActiveLesson.on_leave = true` 且 `late_checkpoint_id = None`；判断统一用 `attendance.has_leave`。请假被驳回后恢复正常签到。
- `student_list_requests` GET `/student/requests` → `[RequestOut]`，按 `created_at` 倒序。
- `teacher_list_requests` GET `/teacher/requests?status=pending|approved|rejected`（省略=全部）→ 本人课程相关的 `[RequestOut{id, kind, status, reason, upload_id, created_at, reviewed_at, review_note, student: {id, display_name, student_no}, course: {id, name}, date, record: RecordBrief | None, lesson_id | None, checkpoint_kind | None}]`。归属：face/location/late 经 record → checkpoint → lesson → course；leave 经 `course_id`。
- `teacher_review_request` POST `/teacher/requests/{id}/review` `{approve: bool, note?}`：非 pending → 409 `"申请已处理"`；写 status/reviewer/reviewed_at/note。审核不改记录本身，考勤由第 9 步动态计算。

### 第 9 步：考勤计算（`services/attendance.py`）

纯函数 + 一个批量加载函数，教师课堂页、课程统计、学生历史、`RecordOut.status` 都复用它，禁止在别处另写判定。

`checkpoint_status(cp, lesson, record, requests_of_record, now) -> CheckpointStatus`（`success | late | pending | failed`）：

1. 无记录：`now <= cp.closes_at + QR_GRACE_S` → pending；`cp.kind == checkin` 且课堂未结束且 `now <= cp.opened_at + LATE_WINDOW` → pending；否则 failed。
2. `record.late`：late 申请 approved → late；rejected → failed；pending → pending；无申请时 `now <= created_at + FACTOR_WINDOW` → pending，否则 failed。
3. 普通记录：任一因子为 None 时，若 `now <= created_at + FACTOR_WINDOW` → pending，否则把 None 当 False。两者 True → success；两者 False → failed；恰好一个 False → 对应 kind 的申请 approved → success、pending → pending、其余（rejected/无）→ failed。

`lesson_status(...) -> LessonStatus`（`present | late | leave | absent | pending`）：

1. 有 override → override.status。
2. 有 approved 的 leave 申请，`course_id` 相同且 `date == lesson.started_at` 转 `settings.timezone`（`zoneinfo.ZoneInfo`）后的日期（`attendance.lesson_date`）→ leave；同条件下仅有 pending 请假 → pending（审核期间缺签不算缺勤）。
3. 所有检查点状态：任一 failed → absent；否则任一 pending → pending；否则任一 late → late；否则 present。

`async def compute_lesson(db, lesson, student_ids, now) -> dict[int, StudentLessonResult]`：一次性加载该课堂的 checkpoints、records、相关 requests、overrides、该课程当日 leaves，再调用上面两个函数。`StudentLessonResult` 为 dataclass：`status`、`cells: list[tuple[Checkpoint, CheckpointStatus, Record | None]]`、`override`。课程统计按课堂循环调用它（SQLite 规模足够）。

### 第 10 步：后端测试（`tests/`）

`tests/conftest.py`：fixture 设置 `ENTRO_SIGN_DATA_DIR=tmp_path`、`ENTRO_SIGN_TEACHER_CODE=T0`，`get_settings.cache_clear()`；`with TestClient(app) as c`（触发 lifespan）；`app.dependency_overrides[get_face_engine] = lambda: FakeFaceEngine()`，假引擎 `check_liveness` 返回 ok + 固定特征、`match` 返回实例属性 `match_result`（默认 True）。时间用 monkeypatch `entro_sign.clock.now` 返回可变的 `FakeClock` 值。每个角色用独立 `TestClient` 实例以保持各自 Cookie。二维码图片用 `zxingcpp.create_barcode(token, zxingcpp.BarcodeFormat.QRCode).to_image(scale=8)` + `cv2.imencode(".png", ...)` 生成。

用例（每条都是用户可见行为）：

1. `test_qr_window`：当前 slot 令牌通过；slot 结束后 `QR_GRACE_S` 内通过、超过拒绝；篡改 mac 拒绝；未来 slot 拒绝。
2. `test_full_flow_present`：注册教师（`teacher_code=T0`）与学生 → 建课 → 学生用邀请码加入 → 学生录入人脸 → 开课 → 教师取 qr 令牌 → 学生上传二维码图片得到记录 → 人脸、定位（课堂坐标原点）均通过 → 教师课堂页该生 `present`；结束课堂后仍为 `present`。
3. `test_location_appeal`：定位三次都在 5 km 外 → `location_ok=False`、状态 failed → 申请 → 教师批准 → `present`；被驳回则 `absent`。
4. `test_both_fail_no_appeal`：两因子都 False 时申请返回 409，状态 `absent`。
5. `test_late_join`：签到关闭后、开课 10 分钟时迟到签到成功，完成两因子后自动生成 late 申请，批准后课堂状态 `late`；开课 16 分钟时迟到签到 409。
6. `test_checkpoint_rules`：放映中再开续签 409；签退两次 409；签退后续签 409；有一次续签但该生未参加 → `absent`。
7. `test_leave`：请假批准后该日课堂状态 `leave`。
8. `test_override`：教师 override `absent` → `present` 生效，清除后恢复计算值。
9. `test_rbac`：学生访问 `/api/teacher/courses` 403；教师 B 访问教师 A 的课程 404；未登录 401；无注册码注册教师 403。

### 第 11 步：前端基础

- `src/routes/+layout.ts`：`export const ssr = false;`
- `src/app.css`（在根 layout `import "../app.css"`）：把 `DESIGN.md` 的 token 落成 CSS 变量（`--primary #0075de`、`--primary-active #005bab`、`--canvas-soft #f6f5f4`、`--surface #fff`、`--ink`、`--ink-secondary #31302e`、`--ink-muted #615d59`、`--ink-faint #a39e98`、`--hairline #e6e6e6`、圆角 4/5/8/12/16/9999、间距 4/8/12/16/24/28/32、Level-1 阴影）。字体 `"Inter Variable", -apple-system, system-ui, "PingFang SC", "Microsoft YaHei", sans-serif`，在根 layout `import "@fontsource-variable/inter"`。页面底色 `--canvas-soft`，卡片白底 + hairline。状态圆点色：present `#1aae39`、late `#dd5b00`、leave `#2a9d99`、absent `#e03e3e`、pending `#a39e98`（状态点不是结构色，不违反「单一强调色」）。主按钮为蓝色胶囊，输入框 4px 圆角。
- 学生端窄屏优先：内容列 `max-width: 480px` 居中，触控目标 ≥44px。教师端宽屏优先：内容列 `max-width: 1200px`，主区 + 360px 侧栏，花名册与统计用表格，学生详情用右侧抽屉；900px 以下折成单列。
- `src/routes/+layout.svelte`：创建 `QueryClient({ defaultOptions: { queries: { retry: (n, e) => (e as {status?: number}).status! >= 500 && n < 2 } } })`，包 `QueryClientProvider`。
- `src/lib/errors.ts`：`errorMessage(err: unknown): string` —— `info.detail` 为字符串时返回它；422 校验错误返回 `"填写有误"`；其它返回 `"网络异常，请重试"`。
- `src/lib/labels.ts`：状态/类型的中文映射（present 出勤、late 迟到、leave 请假、absent 缺勤、pending 待定；checkin 签到、recheck 续签、checkout 签退；success 通过、failed 未通过；face 人脸、location 定位、late 迟到、leave 请假；pending 待审核、approved 已通过、rejected 已驳回）。文案定稿前按 `skill://humanizer-zh` 过一遍。
- `src/lib/camera.ts`：`openCamera(video: HTMLVideoElement, facing: "user" | "environment", ideal: {width, height})`、`captureJpeg(video, maxSide, quality): Promise<Blob>`（canvas 画原始帧，不镜像）、`stopCamera(stream)`。
- 组件 `src/lib/components/`：
  - `FaceCapture.svelte`：props `onDone(challengeId: string, frames: Blob[])`。调用 `studentFaceNewChallenge`，前置摄像头（预览 CSS `scaleX(-1)` 镜像，抓帧不镜像）；按 steps 依次显示「正对镜头」「向左转头」「向右转头」，每步提示后 1500 ms 抓一帧（最长边 640，质量 0.85）；完成后回调。
  - `MapPicker.svelte`：props `bind:lat`、`bind:lng`、`radius`。`onMount` 中动态 `import("leaflet")` 与 `leaflet/dist/leaflet.css`；OSM 瓦片 `https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png` + 署名；用 `L.circleMarker`（避开默认图标在打包后丢图的问题）+ `L.circle` 表示半径；点击地图移动选点；卸载时 `map.remove()`。
  - `StatusDot.svelte`：props `status`，圆点 + 中文标签。
- 在第 12 步开始前：后端跑起来（`vp run backend`），`vp run api` 生成 `src/lib/api.ts`。

### 第 12 步：前端页面（都用生成的 `create*` 查询/变更 hook）

通用守卫：`/teacher` 与 `/student` 各自的 `+layout.svelte` 用 `createAuthMe`；错误 status 401 → `goto("/login?next=" + encodeURIComponent(page.url.pathname))`；角色不符 → `goto("/")`；确认角色前不渲染子内容。顶部一条细栏：左侧「熵签」，右侧导航与退出。

- `/`：按 `authMe` 跳 `/teacher` 或 `/student`，401 → `/login`。
- `/login`、`/register`：注册页角色切换（学生/教师），学生显示学号，教师显示注册码；成功后 `invalidateQueries` 并跳 `next` 或 `/`。
- `/join/[code]`：未登录 → `/login?next=/join/CODE`；学生 → `studentJoinCourse` 后跳 `/student/courses/{id}`；教师 → 显示错误文案。
- 教师端：
  - `/teacher`：课程列表（正在上课的课程标出并直达课堂），新建课程输入框。
  - `/teacher/courses/[id]`：邀请码与邀请链接（`${location.origin}/join/${code}`，复制、重置）；「开始上课」→ `/teacher/courses/[id]/start`（有进行中课堂则改为「进入课堂」）；学生列表（学号、姓名、是否录入人脸、出勤计数；移除、重置人脸放进行内菜单并二次确认）；历史课堂列表。
  - `/teacher/courses/[id]/start`：`MapPicker`，初始点优先取该课程最近一节课的坐标，其次 `navigator.geolocation`，最后 (39.9042, 116.4074)；半径选择 50/100/200/500 米（默认 100）；签到时长分段选择 1/3/5/10/15 分钟（默认 5）→ `teacherStartLesson` → 跳课堂页。
  - `/teacher/lessons/[id]`：`refetchInterval: 3000`。当前开放的检查点卡片（类型、倒计时、「投屏」新标签打开投屏页、「结束放映」）；无开放检查点且课堂进行中时显示「续签」「签退」（签退已发则隐藏；签退后隐藏续签），时长选择同上（默认 3 分钟）；「下课」二次确认；花名册：每行学生 + `StatusDot` + 各检查点小格；点行展开底部抽屉：各检查点人脸/定位结果、距离、人脸照（`/api/files/{id}`）、override 选择（出勤/迟到/请假/缺勤/按系统判定）与备注。
  - `/teacher/checkpoints/[id]/screen/+page@.svelte`（`@` 重置到根 layout，无顶栏）：全屏白底，`uqr` 的 `renderSVG(token, { ecc: "M", border: 2 })` 渲染，边长 `min(80vh, 80vw)`；课程名 + 类型 + 到 `closes_at` 的倒计时；拿到响应后 `setTimeout(refetch, max(refresh_in_ms, 200))`；409 时显示「已结束」并停止轮询。
  - `/teacher/requests`：分「待审核」「已处理」两个标签；卡片展示学生、课程、类型、理由、凭据图/人脸照、相关因子结果；通过/驳回（可填备注）。顶栏导航显示待审核数量（`teacherListRequests({status: "pending"})` 的长度）。
- 学生端：
  - `/student`：未录入人脸时顶部只给一个「录入人脸」主按钮（扫码入口禁用）；`refetchInterval: 5000`；进行中课堂卡片：有开放检查点 → 「扫码」→ `/student/scan`；有 `late_checkpoint_id` → 「迟到签到」→ `studentLateJoin` 后跳记录页；有未完成记录 → 「继续」→ 记录页；下方课程列表与输入邀请码加入。
  - `/student/face`：`FaceCapture` → `studentFaceEnroll` → 成功回 `/student`；失败显示 detail 并允许重来。
  - `/student/scan`：后置摄像头（`ideal 1920×1080`）取景 + 快门按钮；`captureJpeg(video, 1920, 0.92)` → `studentScan` → 跳 `/student/records/{id}`；错误就地显示 detail，可再拍。
  - `/student/records/[id]`：步骤视图：人脸（`FaceCapture` → `studentVerifyFace`，显示 message 与剩余次数）→ 定位（`navigator.geolocation.getCurrentPosition`，`enableHighAccuracy: true, timeout: 15000` → `studentVerifyLocation`）→ 结果。恰好一项失败且非迟到记录时显示申请表（理由 + 可选图片，图片先 `uploadImage`）；迟到记录显示迟到审核状态；显示完成时限倒计时（`deadline`）。
  - `/student/courses/[id]`：每节课状态与各检查点格子；「请假」→ `/student/leave?course={id}`。
  - `/student/leave`：日期（默认今天）、理由、凭据照片（必填，先上传）→ `studentRequestLeave`。
  - `/student/requests`：我的申请列表。

---

## Critical files & anchors

- `src/entro_sign/services/attendance.py` — 唯一的考勤判定实现；所有展示状态都从这里来。
- `src/entro_sign/services/qr.py` — `decode_tokens` 是将来接入抗编解码图像算法时唯一要替换的函数；`verify_slot` 定义窗口期。
- `src/entro_sign/services/face.py` — `STEP_SIGN`/`CENTER_MAX_YAW`/`TURN_MIN_YAW` 需用真实摄像头校准。
- `src/entro_sign/main.py` — `generate_unique_id_function` 决定 orval 生成的函数名；路由函数名改动会改前端 API 名。
- `orval.config.ts` — `forceSuccessResponse` 决定前端错误处理模型（抛错而非返回信封）。

## Verification

1. 后端测试（仓库根目录）：`uv run pytest -q`，第 10 步 9 个用例全绿。
2. 人脸引擎冒烟（一次性脚本，跑完删除）：下载 `https://raw.githubusercontent.com/opencv/opencv/4.x/samples/data/lena.jpg`，`get_face_engine()` 首次调用应把两个模型下载到 `data/models/`；对该图 `_detect` 恰好 1 张脸，`_yaw` 绝对值 < 0.12；同图特征 `match` 为 True；水平翻转后 `_yaw` 符号相反。
3. 前端静态检查：`vp check` 无错误；`vp build` 产出 `build/index.html`。
4. 端到端（桌面 Chrome，localhost 属于安全上下文，摄像头和定位可用）：
   - 终端 A：`ENTRO_SIGN_TEACHER_CODE=T0 vp run backend`；终端 B：`vp dev`。
   - 用手机测试时终端 B 改为 `vp run dev:lan`（自签名 HTTPS），手机打开 `https://<局域网 IP>:5173` 并信任证书；`http://<局域网 IP>` 不是安全上下文，浏览器不提供摄像头和定位。
   - 窗口 1 注册教师（注册码 T0）→ 建课 → 复制邀请链接 → 开始上课（地图选点为当前位置，半径 500 米）→ 投屏页每 5 秒换一次码，倒计时走动。
   - 无痕窗口 2 打开邀请链接 → 注册学生 → 自动加入课程 → 录入人脸（按提示转头；若「向左/向右」总被判为「动作不符合提示」而动作确实正确，把 `STEP_SIGN` 两个符号对调后重试）→ 用手机拍投屏画面，在 `/student/scan` 用桌面摄像头对准手机屏幕拍照 → 进入记录页 → 人脸通过 → 定位通过。
   - 窗口 1 课堂页 3 秒内该生显示「出勤」；发起续签，学生不参加，等放映结束 + 10 分钟（或下课后），该生变「缺勤」；在抽屉里改成「出勤」立即生效。
   - 生产形态：`vp build` 后只跑 `vp run backend`，访问 `http://localhost:8000/teacher` 能直接打开 SPA（刷新不 404）。

## Assumptions & contingencies

- 时区固定 `Asia/Shanghai`（`ENTRO_SIGN_TIMEZONE` 可改），只用于把课堂开始时间换算成请假日期。
- 因子完成时限：加入检查点后 10 分钟内完成人脸和定位，每项最多 3 次；申请不设截止时间。
- 迟到只适用于签到检查点；续签、签退没有迟到通道。迟到记录不走单项申请，改由自动生成的迟到审核整体裁决。
- 签退后不允许再续签；同一时刻只能有一个开放的检查点；一门课同一时刻只能有一节进行中的课堂。
- 学生不能自行重录人脸，只能由其所在课程的教师重置。
- 如果 `zxingcpp.read_barcodes` 在 3.x 不接受 `formats=` 关键字，去掉该参数并按 `.text` 前缀 `ES1.` 过滤。
- 如果 `cv2.FaceDetectorYN.create` 的位置参数签名与上文不符，改用关键字参数 `model=, config=, input_size=, score_threshold=0.8, nms_threshold=0.3, top_k=5000`。
