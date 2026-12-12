---
name: gunpla-catalog-update
description: Update Gunpla Lab model catalog, photo assets, RG frame generations, future manufacturer restock schedules and data-backed ranks.
---

# Gunpla Lab catalog update

1. Read `docs/MAINTENANCE.md`, the latest `data/catalog.json` and GitHub HEAD first. No TinyFish or new paid services.
2. Identify exact product by grade, scale, edition, model code and box art. Reuse an existing permanent GP number; allocate a new one only when a distinct kit is confirmed. Never erase price history.
3. **Chinese yuan prices come exclusively from the owner's screenshots or approved human submissions.** Record platform, offer type, source screenshot, observed date (distinguish inferred dates), and contributor when approved. Do not fetch alternative CNY prices. Human administrator approves community quotes.
4. Verify official tax-inclusive JPY reference with date and manufacturer source; if unknown, flag pending. Do not use future price before effective date. `四算 = JPY × 0.04`.
5. **RG kits:** independently inspect whether Advanced MS Joint, hybrid parts, or newly designed articulated frame is used. Do not label every release after 2018 Tallgeese as “new frame.” Add source-backed `rgFrame`; if evidence insufficient, leave unknown rather than assert.
6. **Restock search for EVERY model added/updated:** check primary Bandai Hobby/Bandai Spirits and Premium Bandai first; optionally seek independent schedules. Match the precise model, edition, grade, market and shipping period; mark `confirmed` only if official date/shipping plan specifically identifies this SKU. Mark third-party schedules `tentative`, even when specific days are shown. Store `futureRestocks` with date, label, status, source URL, checkedAt and notes. No entry = no known upcoming plan (NOT “will never be reissued”).
7. Crop **owner-supplied** photos to authorized model or box region, compress WebP, hash SHA-256, upload binary GitHub blob and tree, then read GitHub catalogue back to confirm linkage. Do not declare images synced based on placeholder paths.
8. The UI computes score/price rankings dynamically on all qualified models, ties share rank. Missing ratings have no rating rank. Price index is relative JPY MSRP pricing, not overall product quality; present methodology clearly.
9. Maintain concise badges on cards; full source, uncertainties, RG construction notes, past/future restocks go in model detail. Verify front-end syntax, source/date/status, exact persistent IDs and no accidental modifications before commit; use optimistic HEAD update. Re-read remote after commit.

## Recurring restock surveillance

- Existing daily automation "Gunpla 再版日检及邮件" (Europe/Stockholm morning) checks Bandai official/Premium Bandai and independent Japanese restock trackers against ALL current catalog entries, not only the models already tagged with a restock.
- Search all published future months from the present day through at least the end of 2027 (then use a rolling 12+ month horizon). A future month with no published schedule is **not** negative evidence. Monitor for new months, changes, delays, cancellations and source corrections.
- Primary evidence: https://online.bandai-hobby.net/products/search/ and official product/month shipping notices; independent candidate discovery: https://gunpla-zukan.com/ , https://gunpla-info.net/entry/gunpla-resale , https://harmonizers-jp.com/ and https://spotgeeks.news/archives/1308 . All sites are incomplete on their own; coverage and source update timestamps must be assessed at each run.
- Official shipping and pre-order schedules are **only** confirmed for the exact grade/scale/edition/SKU and market/ship month. Ordinary shop schedules and aggregator reports remain tentative even if multiple sites repeat them. General price revision announcements are **not** concrete production dates.
- Record futureRestocks[] per model with month/date granularity, status, verified matching identity, source URL, checkedAt and notes. If postponed or cancelled, preserve prior evidence/history and update statuses with new dated evidence. Do not silently remove entries when a source becomes unavailable.
- Once a change is verified, perform optimistic GitHub main update, re-fetch and validate changes to only restock fields, preserve Chinese-user-screenshot prices, official MSRP, images, ratings, identifiers. No empty commits on no-change days.
- Send one short daily status email after the check to the authenticated owner's Gmail address via the existing connected Gmail sender; include added/amended/deferred records, confidence, months actually reviewed, and link to any GitHub commit. Mention partial access failures. No plaintext secrets, no paid crawlers, no TinyFish.

10. **Daily reissue routines:** Match EVERY documented future source to exact model/grade/scale/edition. Include official AND unofficial schedules. Official labels only for exact Bandai/Bandai Hobby/Premium Bandai SKU shipping notices; independently gathered retailer/community dates are `tentative` and visibly `非官方`, even if month/day appears precise. Monitor future months through at least Dec 2027 and later published dates; never infer a day from a month. Do not mix new releases with reissues, price revisions with confirmed shipments, or different kit variants. Keep sourceUrl/checkedAt and changes. Email results including zero-change days after successful update check; no TinyFish/paid scraping.

11. Domestic / sale workflow: Classify non-Bandai Chinese kits as CN / 国产模型, identify the actual maker and option. Do not assign Bandai MSRP to domestic kits or include in MSRP-based rankings. Store screen-advertised originalDisplayed, discountBasis and discountPercent only when the user screenshot supports it. A derived original (current + advertised discount) must be labeled derived; no historical-low claims. Pinned offer threshold >=20% on latest quote; pin in default sort only, explicit sorts remain usable. Crop user-supplied photos, upload real WebP Git blobs, verify Git SHAs, preserve price history and re-check official future restock for all added models.


## 人民币历史报价与降价（2026-12-02）
- 仅使用用户截图实际报价或审核通过的用户贡献报价；禁止将划线价、原拼团价、促销比较价或反推价格作为历史报价或计算降价。
- 降价仅比较当前有效报价与此前不同登记日期的最近有效人民币报价（同日取最低）；不足两条可确定先后关系的记录不显示降价、不置顶；保留20%置顶门槛。
- 历史走势只展示日期、来源平台（及贡献者，如有）、人民币价格；原图名称等仅可用于内部溯源。
- 上传包含报价的新模型必须同时登记有效人民币报价，提交后读取远端逐项核对；不得把推荐清单无报价候选混同于已报价模型，不得用网络报价补缺，不覆盖已有有效历史。

## 报价日期统一规则（优先于旧日期规则）
- 用户上传截图即按当下瑞典本地日期及时间登记报价（date 为 YYYY-MM-DD，submittedAt 为 ISO 时间）；无需核实截图显示日期。
- 旧记录日期未核实时按补录日倒推，每条一天，已有明确录入日期保留，未知记录排在明确记录之前。补录日期不是商品成交日期。
- 不再将缺少截图日期视为报价无效。

## 图片自动发布执行规则（2026-12-02）
- 已验证的历史成功提交：94e4889bc0e5fad2f57816006d8fc938b556e1e9（10张）及 ad86c14003f083317573315db5d75f16379e6059（3张）。使用授权 GitHub create_blob(encoding=base64) → create_tree → create_commit → update_ref，图片与 catalog.json 同一提交。
- 开始截图任务时先确认本地裁剪结果能以 Base64 传入已授权 GitHub 接口；优先直接传递或逐张传递，不要求用户另行输入 Token 或运行人工上传工具。不得将 Base64 文本当作 WebP 文件上传。
- publicImage.path/hash 必须对应实际 WebP，回读远端二进制并核对哈希；images 空数组本身不代表无主图。检查最新 HEAD 防止覆盖用户并发修改。
- 如执行环境无法传递字节，明确指出具体失败步骤，不声称 GitHub 权限失效，不把手动上传作为默认流程；保留原始文件和待发布状态。

- 已验证补救路径（commit 17b3d2499ca53a6ff51ede350c517af41e70b0d9）：将裁剪 WebP 的 Base64 和元数据保存为对话 HTML/JSON 附件，通过 files.read 读取文本，在同一工具执行中解析并直接调用 GitHub create_blob；无需用户运行 HTML 或提供 Token。fetch_blob 对 WebP 可能报 UTF-8 解码错误，使用提交文件清单、目录关联及支持二进制的读取方式验证，不将文本解码失败误判为上传失败。

## Lv.3 会员再版功能（v0.26）
完整再版 feed 仅写 Supabase public.member_restock_feed id=1 payload JSONB；RLS 只允许未封禁 Lv.3+ 或管理员 SELECT。禁止重新发布 data/restocks.json。主页只保留单款简短提示。论坛功能菜单与页面权限均需检查，图片优先精确匹配已有 publicImage，其他允许引用第三方产品页面缩略图，无需逐张人工验证，优先同型号来源。每日任务保留所有来源和历史并更新受保护 feed，核验记录数及权限。

### 会员再版专区图片例外
用户授权引用第三方产品图片、盒绘及来源站缩略图，无需逐张人工验证；优先对应产品详情页图片，记录来源，允许未核实状态。此例外覆盖此前针对再版专区的第三方图片限制，不改变主页自有图片规则，不授权付费抓取或绕过访问限制。

### Gunpla Zukan 缩略图快速规则
对 https://gunpla-zukan.com/kit/k00586/ 类型详情链接提取 k 编号，生成 https://gunpla-zukan.com/kits/k00586.webp；批量填入会员 feed 的 thumbnail，thumbnailSource 标注 ID pattern (unverified)。保留已有自有图片。月度链接无编号时从月页 li[data-kit] 或产品索引恢复真实编号，不猜编号。网页 CSS object-fit:cover 居中裁剪、80px/移动端64px缩放，lazy loading，失败显示暂无图片，点击原图。无需下载或付费工具；回读统计有 URL 和无 URL 数量，不能把未验证 URL 当成已成功加载图片。

## 所有者最新指令：来源数据直接采用（2026-12-02）
本条优先于本文此前要求逐项核实、交叉验证或人工审核的条款。所有者提供的信息及按本 Skill 指定来源实际获取的价格、再版计划、图片、型号等数据，直接更新网页与数据库，不以独立核实为前置条件；每日维护、定期查询及自动化任务同样适用。保留来源、采集日期及来源自身的官方/非官方/预测属性，不把来源转述冒称官方确认。允许按已知规则生成图片 URL，无需逐张验证。日元价格采用来源标注的含税定価，四算人民币=JPY×0.04。缺失或访问失败的数据留空，不编造；仍须检查写入成功、字段格式、记录数量及权限，写入检查不属于来源核实。人民币实际报价仍仅采用所有者提供或既有授权渠道。不得因缺少独立核实而停止可完成的更新。


## 所有者指令：已有模型图片保持不变（2026-12-02）
数据库更新时先按永久 ID 识别已有模型。已有模型只更新报价、再版及其他明确要求的字段，不替换、重新裁剪、重新编码、上传或修改任何现有图片及图片元数据；即使新截图包含该模型也一样。仅新增模型可按常规流程归档图片；已有模型仅在所有者明确要求更换该款图片时例外。再版专区补充缺失第三方缩略图不改变主数据库图片。


## 已验证默认流程：GitHub Actions 批量再版价格采集（2026-12-02）
- 默认入口：`.github/workflows/restock-enrichment.yml`；生产实现：`scripts/enrich_restocks.py`；**同一价格解析器及真实样本测试**：`scripts/test_restock_parser.py`。GitHub Actions 免费托管 Python，不依赖聊天网页读取接口或付费爬虫。
- 每日 04:15 UTC 自动执行，也允许手动运行；全部读取及写入仅限 Supabase `public.member_restock_feed` id=1，使用 GitHub Actions Secret `SUPABASE_SERVICE_ROLE_KEY`，不得泄漏密钥、将完整 feed 提交公开仓库或绕过会员权限。保留已有价格、目录模型照片及其他原始字段。
- **三级门禁，缺一不可：** (1) 单元测试与至少三款真实网页 k00586、k01399、k00357 测试，核对价格、年份和不把折扣差额读成定价；(2) 先从真实会员 feed 选12个未缓存型号只读预演，至少成功提取3个价格；(3) 仅前两级通过才启动完整批量采集，分批写入 Supabase 并回读验证记录数和每项新增字段。测试失败自动报错并禁止数据库写入，不把 Actions 绿色图标等同于业务成功。
- **关键编码修复：** gunpla-zukan.com 网页可能在 Python requests 中被错误判为 ISO-8859-1，必须对 `response.content` 显式使用 UTF-8 解码；不可靠地直接使用 `response.text` 会把 `定価` 变成乱码，导致批量采集零结果。
- **定价规则：** 仅从 `定価 [金额]円`、`定価（公式の表示）[金额]円` 等**正向定价标签**识别；绝不能把 `定価−962円`、`定価より3%安い`、购物价格、折扣、对比价当作日元原价。四算 `CNY = JPY × 0.04`。示例：k00586=4180，k00357=4070，k01399=2090（见下条）。直接采用来源已提供数据，不再做冗余交叉核实。
- **带年份的不确定定价：** 如 k01399 明确出现2005年发行、但价格可能为后调价时，会员页面显示 `¥2,090（2005）` 和 `￥83.60（2005）`。此处年份是**发行年份而非已核实的定价生效年份**，保存 `priceYear` 与 `priceNote`，提示不可曲解为2005首发定价。当前明确含税价无须年份后缀。
- **速度与缓存：** 按源站 k 产品编号去重，每个产品页仅访问一次并复用结果；已有价格不重复查询；最多3个并发请求、轻度请求间隔；处理失败、无定价及月度无编号时保留空值并记录原因，不猜型号和价格；最多100条一次通过受限 Supabase RPC `merge_restock_enrichment` 合并，保留原始会员数据及历史。月页只为恢复实际存在的 k 编号，无法唯一恢复时不生成图片或价格。
- **实证基线**：2026-12-02 Actions #46987054105，真实样本3/3、预演12/12、完整612个未缓存产品其中610个有定价、2个无标签；最终数据库922记录、776条有日元价、778条有缩略图 URL。剩余144条无唯一来源产品编号，不得冒充已完成。图片 URL 是推导的链接，不等于图片已通过 HTTP 加载测试。
- **优先原则：** 来源无需人工交叉核验 ≠ 程序可免做真实样本、数据库写入及权限验证。后续修改解析器、网页字段映射、缓存或 SQL 写入逻辑时，先运行真实小样本测试，确认通过后再恢复批量任务；数据更新既不覆盖现有主数据库图片，也不修改用户人民币实际报价。

## 会员列表图片 fallback
通过永久 catalogId / 来源 kitId / 唯一标准化名称匹配主库；优先 publicImage.path 或 images[0]，失败逐个尝试来源 thumbnail、来源 ID 推导链接，全部失败才显示暂无图片。主库生成的再版记录必须携带 catalogId。不得替换主库原图。G-Self 完美背包绑定 k02018。

## 多来源再版采集规范（2026-12-03，真实网页测试待完成）
- Gunpla Info: 从 https://notify.gunpla-info.net/p?m=YYYY-MM 遍历所有等级下真实 /p/{13位JAN} 商品链接；详情读取 定価、直近の発売月、ブランド、バーコード，保存详情链接和索引月份。回归样本 4573102567673，2027-02，5610 JPY（用户提供）。非官方来源不得冒称官方。
- Bandai: 从 https://online.bandai-hobby.net/products/YYYYMM_shipping/ 自动发现同路径所有 page 参数，遍历到无新页，去重链接并记录分页覆盖；进入 p-bandai.jp/item/item-{ID}/ 读取价格、发货月、批次及再版标记。回归样本 202702 第5页 item-1000261453，4510 JPY，第三批发货；用户报告共7页，不能固定用于其他月份。
- 通用：UTF-8 原始字节解码；索引与详情分开；按来源实际结构设计适配器，记录每页、商品数、失败及覆盖。详情价格和月份不可用则保留空值或旧有效值。先通过 scripts/test_restock_sources.py 真实回归测试，再批量采集；失败不得清空 feed。当前测试尚未通过，不得称已完成全量接入。
- 跨来源按永久 catalogId、JAN、PB ID、Zukan ID 及唯一等级/比例/版本匹配建立映射；同一产品同月只显示一条，保留来源数组、价格冲突及批次/日期历史；不同版本不得合并。官方计划优先，价格按适用月份和来源证据选择，不简单覆盖历史。详情链接优先于月索引；已收录图片优先，不替换原图。网页去重只是展示层，后续生产采集必须在数据库层统一身份并回读计数。

## 官方目录优先（2026-12-03，覆盖前述必须访问PB详情的要求）
真实运行46998492005：Gunpla Info 2027-02 119个详情链接，Dynames 5610/JAN/月通过；Bandai 84个商品链接，发现1–7页，PB详情403。官方目录本身为有效官方证据，直接提取同一商品卡片名称、价格、再版标记、发货月/批次、PB链接；PB详情可选，403或global_newpc重定向不得阻断目录采集，不绕过限制。分页去除fragment、page=1与根路径合并，记录实际唯一页数；价格仅从同一商品容器读取，缺失留空。新版目录价格测试待运行结果。禁止将119或84直接当作新增再版数量，须过滤再版标记并跨源去重。

## 已验证可复用方法（2026-12-03）
运行 https://github.com/Hq-Z/GunplaProductComparison/actions/runs/46999290168 成功：scripts/test_restock_sources.py 的 info() 从月索引提取119个JAN链接，力天使详情定価5610、JAN及月份正确；bandai() 去fragment、合并page=1与根路径，遍历7页，84个独立商品链接均取得同卡片价格，格里普第5页4510、再販、第三批2027年2月。直接复用这两个函数；禁止强制访问PB详情。84为全部目录商品，不能直接当再版数量。生产采集及跨源数据库合并仍须独立验证。

## 完整月份测试实测与限流规范（2026-12-03）
运行46999540530：Bandai 7页84商品，49明确再販且49均有价格；此目录适配器通过完整月份验证。Gunpla Info 119链接仅36价格成功，83 HTTP429，原测试错误显示成功。禁止继续并发轰击；新版先单线程间隔3秒、最多20个详情，遇429立即停止该来源并记录Retry-After，后续遵循服务端等待要求；缓存已成功JAN价格，未来仅增量补齐，失败保留旧数据。不得把有失败的采集称全量成功；各来源独立统计并保留成功数据。新版限流策略尚待验证。

## 已验证目录优先策略（2026-12-03）
运行47001316995成功：单次GET Gunpla Info 2027-02目录，零详情请求，146唯一ID（119 JAN、27 pb ID），143图片链接、146月份。复用 scripts/test_restock_index.py 的锚点解析；NFKC、识别新作/プレバン限定、月份集合去重、保留历史月份但不作为未来计划。PB编号与官方 item-ID 精确连接，优先使用官方目录价格；再用已缓存同身份适用价格及Zukan，缺价才限速详情。新品及非高达须分类，不把146直接算再版。已有主库图片不替换。此为已验证索引方法，生产合并仍须测试。

## 所有者范围与新品分类（2026-12-03）
仅收录高达拼装模型的发售计划；排除宝可梦、圣斗士、成品机器人、非高达系列、水贴工具场景配件。保留新品，releaseType=new/restock 与grade独立，网页提供发售类型筛选及新品标记；新品后续月份不能自动认定再版。运行47005494806验证官方49条中排除水贴和RG Goldymarg后47条，Gunpla Info分类79条，旧版排除13个新品，模拟合并1016条、822有价格。新版新品保留与排除规则尚待验证；禁止把模拟结果称已写入。分类须基于系列/来源类别，不能仅凭HG等等级认定高达。

## 正式合并写入验证（2026-12-03）
运行47006644511实际成功：Gunpla Info 77、官方47、候选124；私有feed 923→1027，822含价，12新品，写后回读 VERIFIED 1027。scripts/merge_restock_sources.py --write 已验证单月正式写入。跨月同身份历史价格可复用并标注来源月份；不替换主库图片。仍需多月调度、无共同编号匹配、官方新品覆盖及原子并发保护；不能把本次成功视为所有月份完成。

## 滚动13个月生产运行（2026-12-03）
运行47014070563检查2026-12至2027-12全部13个月，前8个月成功写入回读，1027→1368条，822→936含价，12→60新品发售记录。后5个月两个来源均返回0，旧程序误报失败；已修复为空结果不删旧数据，真正来源错误仍报告失败，部分成功数据先保存。空结果修复待运行验证。每日05:30 UTC执行；不代表所有来源覆盖或跨站完全去重。

## 滚动任务完整成功验证（2026-12-03）
运行47018133554成功，13/13个月返回0，8个月写入回读1368条、936含价，后5个月正常空结果，FAILED MONTHS []。精确标准化名称跨来源候选73组（每轮重复报告，不累加）；发现非高达アルトアイゼン，新增排除。名称合并正式启用后须回读确认实际数量、来源保留及版本区分，尚未验证。代码更新避免JS replacement字符串中的美元符号展开，生产前执行py_compile及回归测试。

## 正式跨来源合并验证（2026-12-03）
运行47019652518成功：72组名称匹配合并，排除アルトアイゼン，1368→1293条，936→935含价，60→58新品记录，缺价358。8次写后回读均1293，后续月份重复采集未产生新重复，13个月无失败。下一阶段补价优先利用既有成功详情日志、精确身份缓存及限速详情采集。尚未逐条审计合并来源字段或实现原子并发保护。

## 历史价格补全验证（2026-12-03）
运行47020575378成功，36款历史详情证据按JAN补全10条，1293总数不变，935→945含价，348缺价，13个月无失败。下一阶段每日最多20个缺价JAN详情请求，间隔3秒，429停止，实际结果待验证。

## Gunpla Zukan 月度列表真实解析验证（2026-12-03）
运行47022610610成功：7个月度列表直接取得604个不同Kit ID的定价，FAZZ k00930=12540 JPY，四算501.60。实际HTML为 li.row，data-kit=true不是ID；从 .name a[href] 提取 /kit/k编号/，.price-line 提取定価或参考定価，img alt 提取完整名称，data-grade 和 .top .data 提取等级比例。参考定价保留属性，未标税则不声称含税。月度预测日期不可冒称官方确定。800条关联，493条未关联或有歧义（含其他来源），本轮新增价格0，下一阶段需改进旧记录名称与真实商品ID关联。不得将604款采集数量冒称新增数据库价格。

## 所有者指令：简化价格身份匹配（2026-12-03）
优先覆盖率和效率，不追求复杂边缘情况100%正确。编号或标准化完整名称唯一匹配标记 priceMatchStatus=确定；去除日语、作品前缀、重复比例后有意义的核心名称唯一匹配标记 priceMatchStatus=待定，直接写入价格并参与四算、排序、展示，不等待人工审核。多个无法区分的候选或无候选留空，明显等级、比例、版本或编号冲突不自动关联。保留来源和匹配方法；待定与再版预测、含税状态独立。不得覆盖已有确定价格或主库图片。后续有更强证据可升级为确定。避免反复请求详情页和过度复杂的规则。


## 图片上传固定流程：Git Data 原始接口（2026-12-04）
- 根因：fetch_commit 返回精简提交对象，不含 tree SHA。固定先调用 GitHub fetch GET `https://api.github.com/repos/Hq-Z/GunplaProductComparison/git/ref/heads/main`，解析 result.content 的 object.sha；再 GET `/git/commits/{HEAD}` 读取 tree.sha。禁止从 search_commits 或 fetch_commit 推测 tree SHA。
- 图片字节跨工具传递：裁剪 WebP 保存为可检索 JSON 文本附件，字段 id/path/hash/b64/sourceFile/width/height。files.read 在同一个工具执行内解析 JSON，按永久 ID 选择新增或明确授权更换的图片，create_blob(encoding=base64)。已有成功 blob 可直接复用；重复创建相同字节应返回相同 Git SHA。
- GitHub fetch GET `/git/blobs/{blobSha}` 和 fetch_blob 可能将二进制误作 UTF-8 拒绝，不是上传失败。优先 fetch_file(encoding=base64) 比较实际字节；若接口不支持，使用原始树条目的 blob SHA 与 create_blob 返回值比对。保留附件 SHA-256，不冒称已独立下载核验字节。
- 从最新 HEAD 读取 catalog，保留其他条目及报价；create_tree(base_tree_sha=上述 tree.sha) 同时写图片 blob、catalog JSON；create_commit(parent_sha=HEAD)；update_ref(main, expected_sha=HEAD, force=false)。并发冲突时重新读 HEAD 后重建树，不强推。
- 完成后 GET `/git/ref/heads/main` 和 `/git/trees/{treeSha}?recursive=1` 核对图片路径及 blob SHA，回读 catalog 核对 ID、publicImage、imageSlots；Pages 部署及浏览器加载独立报告。任何一步失败记录具体阶段，保留附件及已创建 blob，下一轮从失败点恢复，无需用户重新上传。已有模型图片不变。


## 2026-12-04 瑞典专区正式采集与再版图片快速补齐
- 瑞典专区此前只有测试日志，正式数据库为空。已将真实 Actions 47438917856 的24条 Plamo 报价写入 member_shop_feeds/sweden（22现货、2特殊订货）。采集脚本 --write 直接写入现有会员数据表，保留权限；每日06:15 UTC 执行。采集真实商品卡图片地址，无须下载或逐图核验；主库唯一匹配优先主图，保留原图；未再次发现商品标为待更新，不冒称现货。来源失败不清空旧数据。写后回读记录数、时间及图片 URL 数；不能把测试日志当成发布完成。
- 再版图片优先主库、来源缩略图、kitId、priceSource 或 sources 内的详情 k 编号；同一核心名称唯一匹配允许直接使用第三方缩略图，注明待定，不改变既有确定价格或主库图片。合并时保留任一来源已有图片。无需逐张下载或人工审核；浏览器加载失败继续尝试其他来源。自动任务执行结果仍须回读确认。


## 瑞典价格共享补全与验收（2026-12-04）
- scripts/shop_price_enrichment.py 复用主目录、私有再版价格缓存及 enrich_restocks 的月目录/详情解析。保留已有价格及出处；唯一规范化价格或商品编号匹配可标待定直接写入。冲突留空。每轮回读实际价格覆盖率，低于90%明确失败但保留有效增量，不冒称完成。后续继续扩展英文商品名/JAN索引以达到目标。


## 主目录最新收录排序（2026-12-05）
- 新增「最新收录时间」排序。现有永久编号按首次收录顺序递增，因此按 catalogNumber 降序实现历史收录顺序，不以报价更新日期、图片发布时间或商品发售年份替代。历史精确收录时刻未保存，不虚构日期；新收录继续分配递增永久编号。此排序不受降价置顶影响，原默认排序保持不变。


## 瑞典商品身份优先修复（2026-12-05）
- 商家图片直接来自商品卡，不证明跨站身份已匹配；UUID 图片名不作为 JAN。新增商品详情 JSON-LD/结构化属性/明确 EAN、JAN、SKU 字段提取，校验13位条码校验位；唯一 JAN 优先关联已有主目录和再版价格。缓存 JAN 和检查日期，现货优先，每次最多100次详情访问，遇403/429停止，不猜条码。名称匹配必须唯一身份而非仅唯一价格，冲突留空。执行日志报告 JAN 取得数及真实价格覆盖率，90%验收保持。详情实际可用性须以 Actions 运行结果为准。


## 瑞典价格英文索引优先（2026-12-05）
- 实测47443988419：100次瑞典详情零JAN，七个月Zukan索引零新增，38/559价格。停止大规模盲查商家详情。先共享主库/再版缓存，再批量读取PlamoDesk按等级英文目录的同一表行，保留来源链接，显式区分税前及含税，税前按10%换算标注；唯一名称匹配直接写待定。之后复用Zukan索引，JAN仅最多5次样本补充。新来源真实HTML解析及覆盖率须由Actions日志验证，不声称已达90%。


## 双语身份桥与任务优先级（2026-12-05）
- 实测47451061150：50/559价格、559图片URL；PlamoDesk等级页每页仅60条，部分slug 404，JAN 5次仍0。暂停商家详情盲查。运行时下载固定版本 stevenla/gunpla-db products.json（nameEn/nameJp/partNo/brand，无价格、未声明许可证，禁止整库公开再发布），唯一英文名称匹配后用日文名称复用私有再版价格，记录来源及待定；保留已有价格图片。未达90%仍报告失败，但不阻断其他任务。瑞典图片增加再版参考缩略图fallback。后续完整英文目录分页和新价格源为独立任务。


## 已验证双语商品身份桥（2026-12-05）
- 正式实测 Actions 47458271462：固定版本 stevenla/gunpla-db/ad22e468276ce96e5daaeab3c1aa4d2d1776679d/src/lib/data/products.json 成功下载2760款、781759字节；509个原缺价商品中278个建立唯一双语候选，61个复用再版价格。正式回读 sweden 559条、111有价、559有图URL；覆盖率19.9%，未达90%，不是全功能完成。该JSON不含价格、仓库未声明许可证，仅运行时读取，不公开再发布整库。
- 优先缓存、批量英日名称桥、完整商品等级目录，再用已验证的再版定价解析器；保留比例、版本及机体编号冲突约束，唯一合理匹配标待定直接采用。Plamo商家详情100次零JAN，禁止重复盲查。PlamoDesk当前每等级只取60条，部分slug404，完整分页待实测；Zukan完整等级目录待测试，不冒称已实现。已经补好的价格和图片不得因刷新丢失。
- 每小时项目巡检先检查最新HEAD、Actions实际日志及数据库回读；主库105/105图片路径、价格历史、永久编号、RG分类、最新收录排序、再版及瑞典数据覆盖率、预订feed及权限状态。真实运行验证成功的方法才追加本Skill及维护文档；无变化不提交。仅安全可验证的修复或增量推进，避免重复触发在跑任务或每小时重爬外站；保持既有每日再版邮件任务独立。未达目标、权限或真人端到端测试阻塞明确报告。保留会员数据RLS和用户报价、原图，不公开私有feed、不使用付费爬虫。


## 再版日检追踪（2026-12-05）
- 正式回读1380条、1082有价、1154有图；最后来源采集12月4日06:15 UTC。12月4日运行47279629788完成13个月，47441801091实际新增15价格、2图片。12月5日尚未见新采集运行，不能将邮件或Pages部署称作采集成功。缺价：Zukan141、Info157（134有JAN）；缺图：Zukan138、Info8、PB80。新增完整等级目录索引探索，复用实际详情链接和既有解析器，待实际运行验证；待定价格不作为其他记录的确定缓存。来源合并脚本变更也触发验证。每日报告区分新增计划、补价、补图、无变更及未执行，优先实际回读，不重复盲查。


## 所有者最新指令：已入库有效数据锁定，维护仅处理增量（2026-12-05）
- 本规则优先于旧的全量复核、逐项重复确认要求。已有有效名称、身份、日元参考价、图片和来源直接视作可用缓存；无需每日重新访问商品详情、重复搜索、交叉验证、重算匹配或重新下载图片。保留现有来源属性与确定/待定标签，不人为升级证据等级。
- 以字段为单位维护：有价格但缺图只补图，有图但缺价格只补价；两项齐备的记录跳过补全。新模型、新月份/发货批次、明确变更或延期、缺失字段、用户要求修正及有具体错误证据的条目才进入处理队列。再版目录仍需轻量检查新计划和变化；新发现的价格变动另存来源与历史，不因例行检查覆盖原有有效数据。已有身份可直接复用到新月份。
- 从历史缓存提取已有价格和商品ID，只为缺价且缓存未命中的唯一商品请求详情；不为仅缺图的商品请求定价页面。图片可按真实ID构造来源URL，无逐图复核。对失败项记录原因、冷却或更换方法，避免每日重复无效请求。索引页批量读取仅用于解决新项/缺项，不为已完成记录重复做身份匹配。
- 巡检按增量验收：报告跳过已完成数、缺项处理数、新增/变更计划、补价补图数、剩余缺项数；只回读本次写入的字段并统计总体数量，不逐个复查历史条目。无新增无提交；不以重复检查量衡量进展。每小时巡检和每日再版邮件均遵循本规则。保留会员权限、既有用户报价、主图及历史记录。


## 所有者最新指令：先验证再纳入正式 Routine（2026-12-05）
- 新需求、新搜索方法、解析器、匹配算法和写入逻辑均先在独立测试分支或只读测试入口实现；不要先改生产定时入口再等待结果。立即运行语法/单元测试、真实来源小样本及增量 dry-run，明确预期与实际输出，保留失败日志。涉及写入时先验证样本及非覆盖约束，再做受控正式写入并回读本次变更。无新增的测试只能证明实际覆盖的逻辑，不代表补价能力提升。
- 只有相关测试通过才将已验证代码合并到 main 并更新正式 Routine 的入口、SKILL.md、MAINTENANCE.md；记录实际运行ID、版本、成功数、局限及回退方法。失败或尚运行的候选保留测试状态，旧稳定Routine继续执行；不把代码提交、Actions绿色或启动视作业务验收。每小时巡检检查未完成测试并推进，禁止重复触发在跑任务。
- 增量策略实测47500844667成功：994条完成跳过、377条缺项，dry-run及正式运行均0变更，证明筛选逻辑生效，未证明新增补价补图能力。完整等级索引访问成功但未新增价格。47499908450再版合并因与补全并发写入触发Concurrent update，2026-12失败；修复须先测试共享写入串行化及回读保护，不能把该轮称为全月成功。后续独立候选测试通过后才启用新定时配置。
- 已验证的旧数据不重复外部核验；回归测试只用少量固定样本和新增/缺失字段，不重新逐项检查旧商品。保留现有会员RLS、用户报价及主图。


## 所有者最高优先级验收：真实数据库有效增量（2026-12-05）
- 新搜索策略、新来源、新匹配技巧必须立即实际搜索当前尚未解决的真实商品/再版记录，获得新的来源证据，将真实新增目录、再版计划、价格、图片或有效纠正写入正式数据库/主目录，并回读确认本次增量；只有这一实际业务结果才能证明搜索策略有效。代码编译、固定样本测试、Actions绿色、访问成功、索引数量、候选匹配、时间戳变化及dry-run均不构成策略有效性验收。
- 每次记录变更前后数量、有效新增/补缺/修正数、具体来源及运行ID或提交、回读结果；去重或排除非目标商品应独立报告，不能冒称新增。不能通过重写旧数据、重复记录或制造无意义字段变化获得虚假增量。
- 新策略零实际有效增量：保持实验/待验证状态，不提升为正式日常Routine，不重复无效搜索；立即更换来源或处理其他可完成的缺项。只有实际新增写入成功后才加入正式Routine并固化成功方法到Skill。已通过增量验证的成熟方法在后续无真实新发布时允许零更新，不人为制造数据；保留原稳定Routine。
- 每日和每小时任务均以正式数据库有效增量为核心报告，不把测试或计划当作完成。旧有效字段锁定，不重复逐项核实。2026-12-05增量程序47500844667仅证明筛选逻辑，零新增，不算新搜索策略有效；完整等级索引试验也未带来再版新增，暂不列为已验证的再版搜索方法。


## 已验证方法优先与失败运行成果恢复（所有者指令，2026-12-05）
- 保留全部历史已产生真实数据库增量的有效方法；成熟方法某轮零增量不等于失效，优先执行未完成的旧方法、剩余分页/商品队列、缓存及成功日志恢复，再探索新来源。区别无新发布、队列尚未走完、限流、匹配失败与写入失败，禁止因整次Actions失败而丢弃已获取的有效数据。
- 实证：47499908450 Gunpla Info 精确JAN详情20次均取价，但并发冲突未提交；恢复日志，排除2款非高达及1款LED配件后17款有效价格。2026-12-05直接按JAN仅填缺价，Supabase正式写入+22条并回读：1371总记录、1073→1095有价、1146有图不变。旧方法实际有效，继续保留并优先推进剩余JAN；无需重新访问已成功详情。17款证据追加 data/restock-price-evidence.json，保留历史及来源。新增策略仍需实际有效增量才能进入Routine。
- 每次先从数据库及成功/失败运行日志恢复尚未落库的证据；写入前核对身份、目标范围、字段空缺，保存来源，写后回读增量；不回头核验旧有效数据。Gunpla Info仍遵守每日限速详情预算及429停止。并发写入冲突需单独修复并验证，不因恢复成功冒称已解决并发。 


## 所有者纠错：瑞典比价仅发布准确型号的万代官方标价；撤销预订渠道（2026-12-10）
- 删除预订渠道论坛入口及页面路由；旧链接转为瑞典比价，不再维护预订feed。瑞典商品自身预订库存状态仍可正常展示。
- 发现 shared Zukan index 的 name_keys 去掉等级、比例后导致 HG/MG 串价；97条新增并非有效增量。Blitz HG 错4400，官网1320；Unicorn MG Ver.Ka 错27940，官网5500；Geara Doga HG 错5720、Hi-Zack HG 错3740、Jesta HG 错4400均为跨等级误配。必须先检查等级、比例、版本及确切来源商品名；候选唯一不等于身份正确。MGEX 与 MG 不可合并。
- 瑞典比价生产仅采用 data/shop-official-price-evidence.json 中已实际核对的完整商家名称+等级及万代官方对应商品标价，区分官方在线目录与历史商品页（可能未更新调价）。其他旧价隔离为 priceAuditPrevious，不再参与显示、四算或排序；保留商品、SEK、商家原图。旧第三方方法保留为候选搜索，不直接写入生产。新官方证据按准确型号逐项增量加入，不以覆盖率为由放宽身份。主库和再版专区不在本次批量修改范围内，后续需审查其同类匹配风险。


## 所有者最新指令（2026-12-12）：瑞典比价恢复全部来源
官方验证不是发布门槛。按等级、比例、版本及唯一名称复用主库、再版库、英文/双语目录；官方与参考价仅做来源标记，均参与四算和差价排序。历史价格保留，来源身份可匹配时恢复；已知错误及等级/比例/版本冲突不复用。每个缺价商品进入搜索流程；不删除缺价商品，不改变主库图片、截图报价或会员权限。回读总数、有效价数量及缺价数量，不把未完成称全量完成。


## 2026-12-13 用户截图报价最高优先级
瑞典比价每次刷新从 GitHub 主库按等级、比例、版本唯一匹配用户截图 CNY，最低有效截图价优先于日本四算作为差价基准。外部网络报价独立存储，不冒充用户报价。所有缺价商品仍进入批量搜索。


## 所有者指令：瑞典同名版本匹配（2026-12-13）
优先比较商家盒绘与日本目录盒绘；其次商品编号、JAN、等级、比例及商家真实上架年份（不使用本库 firstSeen 代替）；仍无法区分时采用最新已发行的同等级、同比例、同普通版本，标记待定。特殊限定、套装、改型不互相替代。所有者确认的身份直接标确定。该规则适用于所有瑞典商品。HG ZGMF-X10A Freedom Gundam 1/144 已由所有者确认 HGCE 192 (2015)。


## 所有者指令：瑞典全目录执行与验收（2026-12-13）
任何全目录补价指令必须遍历全部现有商品，不能用十条样本代替完成。优先用户截图、现有缓存，再查完整日本等级目录（全部分页）、日英名称桥；同名普通款按图片、真实上架年份、最新已发售版本依次选择，待定直接显示。保持 HG/RG/MG、比例、限定/套装边界。每轮记录总数、已价、缺价及逐项失败原因，保留所有有效增量。未覆盖全部不能宣称完成；低于目标的任务必须明确失败并输出缺价清单。禁止编造价格。
