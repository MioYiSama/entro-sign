# 熵签 (EntroSign)

基于信息论和 ABAC 理念的高校课程考勤系统。

## 项目背景

传统的高校课程考勤方法长期处于难以兼顾「效率」和「准确率」的困境。例如：

1. 线下点名：「准确率」较高，但存在「代签」现象；「效率」低，耗时较长。
2. 定位签到：「效率」较高，但是准确率一般。既存在「假阴性」的问题（学生手机的定位信号不好），也存在「假阳性」的问题（安卓系统可伪造定位）。
3. 二维码/手势/口令签到：「效率」高，但极易被传播，准确率极低。
4. 动态二维码签到：给二维码设置极短的TTL（如5秒）并高频刷新二维码。但无法防御流媒体实时传输二维码画面。

除此之外，传统方法也难以解决「辨别早退」、「迟到界限模糊」（难以辨别迟到15分钟以内或以上）、「多机代签」等问题。

## 项目理念

### 关于「效率」的解决方案

我们提议全面线上化考勤，所有人可以并行签到，只花半分钟到一分钟即可完成签到。

### 关于「准确率」的解决方案

基于「信息论」，我们提议发明一种二维码图像加解密算法，被加密过的图像经过一般的视频编解码算法（如H.264，HEVC、AV1等）后会出现不可逆的信息损失，使得二维码无法被流媒体传播。

基于「ABAC理念」，我们提议为考勤引入多种认证因素：

1. Subject（主体）：引入「人脸活体检测」与「人脸识别」
2. Object（客体）：引入「二维码签到」
3. Action（行为）：对「签到」、「续签」、「签退」进行建模
4. Environment（环境）：引入「卫星定位」

### 关于「早退」、「迟到」、「请假」的解决方案

1. 对于「早退」：由于效率的极大提高，因此可以在课间或课后发起「续签」和「签退」请求。
2. 对于「迟到」：允许在窗口期内只收集部分认证因素，稍后在课间找教师审核。
3. 对于「请假」：允许学生在系统上发起申请并提供请假条凭据，由教师审核。

## 运行与部署

### 开发

安装依赖：

```sh
uv sync
vp install
```

在一个终端启动后端，在另一个终端启动前端：

```sh
ENTRO_SIGN_TEACHER_CODE=<自定> vp run backend
```

```sh
vp dev
```

手机调试时，改用 `vp run dev:lan` 启动前端，打开 `https://<局域网 IP>:5173` 并信任自签名证书。

### 部署

1. 在仓库根目录构建前端：

   ```sh
   vp build
   ```

   产物位于 `build/`，由后端提供。启动后端时也必须位于仓库根目录。

2. 提前下载人脸模型，使用与运行服务时相同的 `ENTRO_SIGN_DATA_DIR`：

   ```sh
   uv run python -c "from entro_sign.services.face import FaceEngine; FaceEngine()"
   ```

   如果服务器无法访问 GitHub，在其他机器下载以下文件，复制到 `$ENTRO_SIGN_DATA_DIR/models/`：

   - [face_detection_yunet_2023mar.onnx](https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx)
   - [face_recognition_sface_2021dec.onnx](https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx)

3. 设置下表中的环境变量，然后运行 `vp run serve`。服务只监听本机，使用单个 worker，避免 SQLite 写入争用。可用 systemd 等进程管理器保持服务运行。

4. 在前面运行 Caddy：

   ```sh
   ENTRO_SIGN_SITE=<域名> caddy run --config deploy/Caddyfile
   ```

   域名解析到服务器且 80、443 端口可访问时，Caddy 会自动获取证书。仅在局域网使用且没有域名时，可在站点配置块中加入 `tls internal`，但每部手机都必须安装并信任 Caddy 的本地根证书；对整个班级这样做并不实际，建议使用域名。

### 环境变量

| 变量                          | 默认值          | 含义                                                      |
| ----------------------------- | --------------- | --------------------------------------------------------- |
| `ENTRO_SIGN_DATA_DIR`         | `data`          | 数据目录                                                  |
| `ENTRO_SIGN_TEACHER_CODE`     | 空              | 教师注册码；为空时禁止教师注册                            |
| `ENTRO_SIGN_TIMEZONE`         | `Asia/Shanghai` | 时区                                                      |
| `ENTRO_SIGN_COOKIE_SECURE`    | `false`         | 部署在 HTTPS 后面时设为 `true`                            |
| `ENTRO_SIGN_SESSION_TTL_DAYS` | `30`            | 会话有效天数                                              |
| `ENTRO_SIGN_SEAL_MIN_KBITS`   | `48.0`          | 扫码时须测得的签到码信息量下限（kbit），见 `docs/SEAL.md` |

### 备份

数据库、上传的照片和模型都保存在 `ENTRO_SIGN_DATA_DIR` 中。可以停止服务后复制整个目录；也可以在运行期间使用 `sqlite3 <data_dir>/entro_sign.db ".backup <dest>"` 备份数据库，并复制 `uploads/` 目录。
