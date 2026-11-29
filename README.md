# Gunpla Lab · 高达模型比较

[打开模型比较网站](https://hq-z.github.io/GunplaProductComparison/)

## 工作分工

- 网页：搜索、比较、详情、上传/裁剪图片、认证后同步图片。
- ChatGPT / Agent：直接读取并维护 GitHub 的 `data/catalog.json`，新增模型、更新报价、核实官方价格、评测与再版资料。
- GitHub main：唯一公共主数据库；Pages 从 main 根目录部署。提交历史用于版本追溯。
- IndexedDB：当前设备图片编辑区与缓存，不是公共数据库。旧图片包仅供迁移。不要清除浏览器数据来解决同步提示。

## 数据结构与维护规则（供 Agent 使用）

先读取最新 main 的 catalog 和本说明，不要依赖旧聊天记录覆盖最新文件。目录为 JSON 数组，每条记录的 `id` 永久稳定。新增前按 identity 的 productLine、scale、modelCode、edition、JAN 等核对，不能仅凭机体编号判断同款。不同版本、比例、限定版分别记录；禁止改旧 ID 或覆盖无关字段。

- identity：中英日全名、机体编号、系列、比例、版本、系列号、JAN。janCandidate 不是已核实条码；未知字段留空，区分整理与官方核实。
- prices：追加用户报价，保留历史，记录平台、币种、金额、日期及其精度、来源；未知不得猜测。
- officialJPY / officialTax / officialSource / referencePricing：最近已生效且有证据的再版含税价优先，否则最近可取得的官方标价。计划与实际发售区分；不要以检索日期冒充生效日期。同步更新这些字段，避免四算基准不一致。
- officialPriceHistory / reissues / designRevisions：保留历史记录及来源；未找到再版不等于从未再版。
- provenance：字段级真实来源 URL、查询日期、证据性质与状态。不要凭空生成网页、条码、日期或声称完成核实。
- reviewDigest / reviews：具体实拼优缺点、购买建议（注明编辑推论）、评测原文链接、查询日期；个人体验不代表普遍质量。不可把通用描述当实测或将外部不同评分尺度混用。
- publicImage：已发布图片路径、SHA-256 内容指纹、发布时间与原始来源；实际 WebP 位于 assets/models/。保留原有图片字段与本地 ID 关联。pendingImageReview 标记版本冲突，未经核实不得作为普通版默认图。

四算 = 日本含税参考价 × 0.04；溢价 = (CNY报价 / 四算 - 1) × 100%；价格指数 = 四算 / CNY报价 × 100。结构评分独立。

## Agent 提交检查

1. 获取最新 catalog、文件 SHA，精确定位记录。
2. 对用户要求的全部型号完成检索，写入实际支持的信息；未完成逐项列原因。
3. 最小字段合并，保留其他模型、图片与历史；检查唯一 ID、重复身份、数据类型、价格和来源。
4. 使用当前文件 SHA 提交，遇冲突重新读取，禁止强制覆盖。
5. 报告实际提交 SHA、更新数量、失败项目和未核实信息。网页代码修改先做语法和相关逻辑测试，不把语法测试当浏览器实测。

## 图片发布

网页同步使用仅限此仓库 Contents 读写的 fine-grained GitHub token，仅保留于当前页面内存。不得把 token 写入文件或聊天。图片和目录同一非强制 Git 提交；公开仓库只发布有权公开使用的图。跨域下载失败或版本冲突时保留本地编辑，不发布错误图片。手机刷新读取 Pages 发布版本，可能有部署延迟。

旧版遗留非图片修改会保留并提示具体模型，须先由 Agent 核对，不自动提交或删除。

## 永久样本编号

`catalogNumber` 为独立的永久正整数，显示为 GP-001 等，不随筛选、排序、数组位置改变。新增时使用历史已分配最大编号加一；删除编号不回收，现有编号禁止重排或覆盖。搜索 GP-048 或 #48 精确定位。每次提交检查编号唯一性与旧记录编号不变。

## 用户截图录入标准流程（ChatGPT / Agent）

- 用户上传截图即按本流程处理全部图片；人民币报价仅使用用户提供的金额，不搜索替代售价。保留日期、券后/补贴性质及文件名；最新日期同日取最低价，历史记录不删。
- 先按包装、系列、比例、版本与稳定 ID 匹配；新款分配永久编号。核实日本含税参考价并写入真实来源、查询日期；未来再版单列，不提前替换当前价。不得用未经验证的网页、价格或实测评价填充。
- 直接读取真实上传文件，裁剪模型包装或成品区域，排除买家头像、订单与其他个人信息；保持比例，优先最长边512px WebP，若工具传输限制需降低分辨率，明确报告。保留现有优质默认主图，新图另存；新款设置 publicImage。实际文件存 assets/models/<grade>/<id>/public-<SHA256前16位>.webp。
- 从实际裁剪字节计算 SHA-256 和 Git blob SHA（SHA-1 of blob header + bytes）；使用 create_blob(base64) 上传并与本地 blob SHA 比较，禁止猜测或手工伪造字节。创建基于最新 main tree 的新 tree，将图片、catalog.json 及必要说明同一次 commit 发布；非强制更新 main，遇冲突重新读取。
- 提交后重新读取 main 的 catalog 与每个新增图片文件，以远端 blob SHA 与本地预计算值比对；核实路径关联、编号唯一性及报价规则。仅创建 blob 不算发布成功。报告成功数、提交链接及任何未完成原因；不将仓库验证等同于 Pages 浏览器实测。

## 世界观与作品系列

每条模型记录维护 `universeCode`、`universe`、`series` 与 `classificationStatus`。按具体模型版本所属作品分类，不按原型机强行归类（例如 Build Fighters 的 X Maoh 不属于 AW）。平行 UC 单列；非高达作品独立分类。新增模型时同步填写；不确定时标记待核实。网页支持世界观、作品系列与等级组合筛选，以及分类排序、搜索、详情和并排比较。现有分类为基于目录身份的编辑整理，非逐条官方来源核验。

## 社区报价投稿 v0.22（Supabase）

- 公共端点：`https://hmambzewodzejdbxarjv.supabase.co`，前端只使用 publishable key；绝不放入 service_role/secret key。正式主数据库仍为 GitHub `data/catalog.json`。
- `public.price_submissions`：匿名用户只能 INSERT，且状态固定为 pending；SELECT/UPDATE/DELETE 不开放给匿名或普通认证用户。服务端启用 RLS、检查约束；管理员经 Supabase 授权后台审核。
- 投稿包含 `model_id`、`catalog_number`、`username`、`platform`、`amount`、`condition`、`source_url`、`note`。链接、用户名、说明可选；只有人民币平台报价；二手、预售、券后价需区分，不能当普通售价。
- **人工审核，Agent 只整理、不自主采纳**：读取所有待审核投稿，给管理员汇总 GP 型号/版本、原始投稿用户名、价格、平台、价格类型、投稿服务器时间、提交的原始商品链接（仅后台审核展示），以及链接可访问性和重复/异常提示；链接可为空。由管理员人工决定 approve/reject/needs_evidence。除非管理员明确批准该条记录，Agent 不得据此更新正式 prices。管理员明确批准后，即使外部价格页面无法访问，也可按人工采纳记录（不得声称外部核验）。
- 正式采纳时：保留 Supabase 原始投稿与审核记录，向对应 GitHub catalog.json prices 追加一条记录，保留 date、精确 submittedAt ISO 时间、platform、amount、condition、contributor（将全角用户名 NFKC 规范化以供展示）、submissionId 和人工审批来源；没有审核到的字段不得猜测。防重复通过 submissionId 判断，不删除历史报价。发布后复读 GitHub 校验，再同步 Supabase status=approved 和 reviewed_at/review_note；如果 GitHub 提交失败不得标记通过。如果 Supabase 更新失败，明确报告并安排补偿同步。
- 网站公开显示：模型平台报价历史中展示金额、平台、价格类型、贡献用户名、原始投稿时间（网页按 Europe/Stockholm 格式化）、采纳性质；**不要向公开 GitHub 数据或网页输出商品直链**。具体商品链接只留在私有 Supabase 投稿行，供管理员按需人工检查。
- **费用约束**：本项目不得调用 TinyFish 或其他需要额外付费的自动浏览、Agent 搜索、验证、订阅服务；不要发起充值或订阅。外部来源无法免费验证时注明未核验，交由人工决定；用户同意的数据可直接人工采纳，不强迫增加商品截图或付费查询。
- 用户提交后只显示感谢消息，不公开未审核报价。公开网页使用小于等于 60 秒本地节流及蜜罐字段作为基本防误触措施；**这些不是可靠服务端反滥用防护**，在公开推广之前须增加服务器端速率限制、Captcha/Turnstile 或更严格防滥用策略。
- `public.health_probe()` 是只读健康检查 RPC，不产生虚构模型和价格。GitHub Actions 可按计划请求该 API 检查连接；Supabase Free 暂停策略不保证能靠定时请求永久规避。

### 人工采纳记录 · 2026-11-29

- 投稿 UUID `23112b37-e6bd-4dfc-88ca-b6629e0393d1`，GP-055 `hg-calibarn`；淘宝 ¥71.00 普通售价；贡献者 `leo`（原投稿全角 `ｌｅｏ`），服务器投稿时间 `2026-11-29T22:11:21.038425Z`。
- 已由管理员在会话中明确 approve；淘宝页面登录墙导致**未经外部价格核实**，属于人工采纳。商品 URL 仅在 Supabase 后台留存，公开数据库引用 UUID 不公开原始商品 URL。

## 畅所欲言 · 独立论坛 v0.24
- `forum.html` 是独立讨论页面；`index.html` 只保留顶部「畅所欲言」入口，模型比较仍是主功能。
- Supabase Auth 邮箱密码注册，必须完成邮箱验证，才允许创建论坛 ID 和发言。昵称只能为 3–20 位以英文字母开头的字母/数字/下划线，忽略大小写唯一，保留 Admin/administrator/moderator/system/support/gunplalab/root/staff/official 等 ID。
- **管理员尚未绑定**：禁止根据用户名自称 Admin 就获得管理员身份；管理员只能通过已验证账号 UUID 在可信数据库后台设为 is_admin=true，并使用保留昵称 Admin，不公开邮箱。首次管理员绑定必须由项目所有者明确指定自己的认证账号；网站和前端不能有“自设管理员”功能。
- 话题由用户自由创建，支持公开或仅作者+管理员可见（包括标题正文及回复），其他用户不可访问私密话题。回复在话题之下。管理员可隐藏/恢复/锁定/置顶/隐藏回复；操作写入不可公开的审核日志。等级调整和封禁通过受保护的管理员 RPC。
- 用户 Lv.1 5、Lv.2 20、Lv.3 100 条/UTC 日（主题+回复共用额度），每日发主题上限依次为 2/5/10，发言间隔 30 秒；防刷逻辑在 Postgres 插入触发器内校验，不能由浏览器自行绕过。等级仅管理员可调整。
- 邮箱确认设置及 SMTP 发送限额需在 Supabase Dashboard 复核；论坛的 RLS/grants/触发器需要真实注册用户的浏览器端端到端测试后再对公众推广。论坛为纯文字，无付费外部验证。禁止 TinyFish 和任何额外收费的浏览服务/订阅。

## 邮箱验证及 Admin 首次绑定修复（2026-11-29）

- Supabase Auth → URL Configuration 的 Site URL 应设置为 `https://hq-z.github.io/GunplaProductComparison/forum.html`；Additional Redirect URLs 中添加完全一致的 URL。不得使用 localhost:3000 作为生产邮箱验证回调地址。
- `forum.html` 注册接口明确附带 `redirect_to` 正式论坛页面；浏览器接收 Supabase 返回的邮箱确认登录 token 时保存会话并清理地址栏的 hash，错误回调展示可理解的提示；回调仍需要 Supabase 配置允许该地址。
- 2026-11-29 数据库仅有一个已确认邮箱的 Auth 账号且没有 forum_profiles，故执行受条件限制的一次性初始化，将该现存账号绑定为预留 `Admin`（Lv.3 / is_admin）。普通注册仍禁止占用 Admin 名称或给自己赋予管理员权限。管理员关联的邮箱不写入公开仓库，也不在社区展示。
- 如果出现 localhost 链接失效，首先检查是否已经成功确认邮箱（已确认账号可直接登录），不要反复点击过期的旧邮件。首次实际端到端邮件回调仍需要用户在 Supabase 仪表板修正 Site URL 后验证。

## 论坛发言最低字数及主站入口（2026-11-29）
- 主页标题：`Gunpla Lab · HZ的高达模型数据库`；`畅所欲言` 位于标题同一行最右侧，按钮下方小字提示“点击进入论坛，自由交流”。移动端允许自动换行，不遮挡标题。
- 论坛“想说的话”：普通会员至少 10 字；话题回复：普通会员至少 5 字。管理员不受最低字数限制，但内容不得为空。统计去掉首尾空白后 Unicode 字符数，浏览器动态提示已输入与尚缺字数，未达要求不提交。
- **同时**在 Supabase `forum_internal.guard_post()` 数据库插入触发器内核查相同阈值；防止绕过前端直接调用 API。既有话题标题最少 3 字等规则继续保留。其他发言配额规则不变。
- 本次未调用 TinyFish 或任何额外付费服务。

## 邀请注册、游客标题与论坛人数（2026-11-29）

- Supabase `forum_internal.invite_codes` 只存 **bcrypt 哈希**，初始邀请码由站点所有者指定为 `shenlong`（不得在前端代码内硬编码、公开显示或用前端比较）；发布表属于非暴露的 forum_internal schema。邀请码属于共享口令，传播后无法限制具体人数；需要限制实际人数时还应设置邀请使用次数、停止注册或给每人发独立邀请码。
- 邮箱注册仍使用 Supabase Auth；注册表单要求填写邀请码作提示，但 **真正的服务端邀请码验证发生于完成邮箱验证后创建论坛 ID 时**，由 `public.forum_join(username, invite)` 原子验证用户名唯一、已确认邮箱、邀请码及尝试限流。未经邀请码不能获得论坛会员资格、不能阅读全文与回复。普通用户不能直接 INSERT forum_profiles。
- 游客只可调用 `forum_public_titles()` 列出非隐藏公开主题的标题/分类/创建时间/置顶；公开内容正文及回复只对已验证邮箱且已加入的会员开放。仅管理员可见的主题对游客完全不可见。
- `public.forum_member_count()` 返回非封禁论坛资料数量，在论坛页展示。游客可查看三级等级规则：Lv.1 总发言5/主题2；Lv.2 总发言20/主题5；Lv.3 总发言100/主题10；每日 UTC 重置。姓名、邮箱、私密内容不会经人数接口暴露。
- 安全策略：论坛内容表对 anon 无 SELECT 授权；authenticated 的 SELECT RLS 仅允许 forum_internal.is_member()，并保留私密主题按作者或管理员授权。管理员实名绑定与功能既有逻辑保留。无 TinyFish 或额外收费服务。

## 管理员会员管理面板（2026-11-30）

- 删去论坛首页的“管理员身份与普通等级独立，等级由管理员调整”提示；普通会员界面不显示会员管理面板。
- 仅持有数据库 `is_admin=true` 的管理员登录时展示“会员管理”，包含每位注册会员的论坛 ID、等级、最近一次发言时间（发表话题或回复的时间，**非登录时间**）、总发言数和等级调整下拉框；尚无发言显示“尚未发言”。成员列表只通过受管理员授权检查的 `public.forum_admin_members()` RPC 读取，不暴露给普通会员或游客。
- 管理员可通过既有 `public.forum_manage_profile` RPC 调整其他非管理员账号等级为 Lv.1/2/3，数据库验证身份并在 `forum_moderation_log` 中保留调整操作。管理员自身等级不可通过此面板修改。
- 话题隐藏/恢复、锁定/解锁、置顶/取消置顶和回复隐藏/恢复均仅在管理员 UI 中显示，数据库管理 RPC 仍严格校验管理员身份，普通用户无法调用。
- 后端和前端均不使用 TinyFish 或额外付费服务。

- 会员资料进一步分级：常规账号对 `forum_profiles` 的 RLS SELECT 只能查看自身等级；管理员可读全部。论坛内其他人的公开昵称由 `forum_display_names()` 返回 `user_id` 和 `username`，不返回其他会员的等级或最近发言信息；被封禁及非会员没有访问权限。管理员的完整会员等级/最近发言时间仍只通过管理员 RPC 获取。
