# Vehicle 3D Modeling Rendering · 车辆 3D 建模渲染

[English](README.md) · **简体中文**

作者 **weymy**

把下面这句话复制到支持访问 GitHub 和安装技能的 Agent 即可开始。

> 帮我安装这个 Skill：https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering

希望先检查文件、再安装到本机时，可以这样说。

> 请检查 https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering 的 SKILL.md 和脚本，确认适合当前平台后安装到我的个人技能目录。保留 scripts、assets 和 references，遇到同名版本先告诉我。安装后检查能否识别并告诉我怎么调用。如果平台无法直接安装，请告诉我如何导入本地包。

安装和建模是两步。安装后，在新会话中发送「使用 Vehicle 3D Modeling Rendering 帮我制作一辆车的 3D 交互网页」。如果还没提供素材，第一条回复应该只要求拍摄 15 秒环车视频。只有能够读取仓库并安装技能的 Agent 才能直接执行上面的请求。其他情况请按下方指南手动导入。

## 能做什么

用一段环车视频、四张照片和车辆信息制作**一个可离线打开的交互式 HTML**。文件内含三维几何、交互逻辑、零件来源和资料缺口。浏览器直接渲染，无需额外的桌面建模软件、服务器或在线渲染服务。

- **外观与行驶**　拖动空白处旋转，滚轮缩放。车轮随道路移动而转动，点击车身减速，点击路面重新起步。设置了对应部件的模型还能开关车门和尾门、点亮日行灯、闪烁灯光。
- **座舱、白车身和机械部件**　分层查看结构。车架颜色用于区分结构组，不能据此判断实际钢材强度。没有可靠资料建立的图层会停用。
- **组装与拆解**　双击外观，车辆消失后在移动的公路上从车尾向车头组装，再展开到 180%，背景柔化。再次双击平滑回装。合成机械音效默认关闭。
- **零件查看**　按住展开后的零件，彩色卡片显示名称、编号、来源等级和可核实的人民币价格。拖动时卡片消失，有短暂彩色残影。松手后零件静止。可重置位置。
- **迭代对比**　每次渲染后都要与原始素材比对。下一轮细化必须先征得同意。首次也计入总数，最多 5 次。

脚本负责输入校验、证据记录检查、打包和轮次控制。实际的画面判断、查阅资料、建模和真实度评估由具备相应能力的 Agent 或操作者完成。仅将五个媒体文件交给脚本，无法自动推算全部隐藏零件。成品用于展示，不能作为订购零件、维修施工、材料强度或碰撞安全的依据。

## 安装指南

### 准备文件

点击 GitHub 页面中的 **Code → Download ZIP**，或[下载仓库源码](https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering/archive/refs/heads/main.zip)。解压后把文件夹改名为 `vehicle-3d-modeling-rendering`，去掉分支后缀。检查打开该目录就能看到 SKILL.md、scripts、assets 和 references。

也可以用 Git 获取项目。

~~~sh
git clone https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering.git
cd vehicle-3d-modeling-rendering
~~~

**需要上传 ZIP 或单个文本附件时**，在项目根目录运行 `python3 scripts/package_skill.py`。Windows 可使用 `py -3 scripts/package_skill.py`。dist 文件夹里会出现两份文件。

| 文件 | 用途 |
| --- | --- |
| vehicle-3d-modeling-rendering.zip | 技能上传包，打开压缩包第一层就能看到 SKILL.md |
| vehicle-3d-modeling-rendering.md | 单文件通用版，含英文指令、资料规范、脚本和网页模板 |

不使用 Python 也能手动打包。进入解压后的目录，选中 SKILL.md、scripts、assets、references，直接压缩这四项。GitHub 下载的源码包多了一层父目录，不能直接用于要求根目录有 SKILL.md 的平台。

### Codex

1. 可以先发「帮我安装这个 Skill：https://github.com/fanghuaimingrex-hub/vehicle-3d-modeling-rendering」。
2. 手动安装时，把完整文件夹放在个人目录 `~/.agents/skills/` 或项目目录 `.agents/skills/` 中。最终路径示例为 `~/.agents/skills/vehicle-3d-modeling-rendering/SKILL.md`。Windows 从用户主目录开始查找。已有可识别版本时请避免重复安装。
3. 打开新会话，在 CLI 或 IDE 中输入 `/skills` 或输入 `$` 选择。发送 `$vehicle-3d-modeling-rendering 帮我制作车辆 3D 交互网页`。
4. 检查它是否先询问环车视频。[Codex 官方说明](https://developers.openai.com/codex/skills/)

### WorkBuddy

1. 准备前面生成的技能上传 ZIP。
2. 左侧打开「专家·技能·连接器」，进入「技能」，点击「添加技能 → 上传技能」，选择 ZIP。
3. 到「已安装」确认技能已启用。在新对话里选择它，或按名称发起建模任务。自行上传的技能优先用这个入口。
4. 若导入失败，先检查 ZIP 首层目录；若无法完整执行，核对当前工作区的媒体读取、联网和脚本执行能力。[WorkBuddy 官方说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)

### 豆包

**普通对话用法**　支持文件附件时，上传生成的通用版 Markdown，再发送下方「通用启动指令」。也可以先粘贴 SKILL.md 正文，再按需补充参考文件。这种方式只为当前会话提供操作说明，不代表已经永久安装。纯聊天环境无法独立完成的环节要转到有相应能力的本地工作区。

**豆包开放平台**　有开发者权限时，登录控制台创建技能，按实际需要选择发布范围，上传根目录有 SKILL.md 的 ZIP，按提示完成校验、配置和审核。发布到平台需要单独决定。GitHub 仓库公开不会自动上架豆包。[豆包开放平台接入指南](https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide)

### Claude Code 和 Gemini

- **Claude Code**　把文件夹放在 `~/.claude/skills/` 或项目的 `.claude/skills/` 内，重新打开会话，输入 `/vehicle-3d-modeling-rendering`。[官方说明](https://code.claude.com/docs/en/skills)
- **Gemini CLI**　把文件夹放在 `~/.gemini/skills/` 或项目的 `.gemini/skills/` 中。重启后按名称调用。如果已经通过共享的 `~/.agents/skills/` 发现了技能，就无需再次安装。[官方说明](https://geminicli.com/docs/cli/skills/)
- **Gemini 普通聊天及其他 Agent**　优先使用通用版 Markdown 和以下指令。各端是否支持视频、联网、命令行和文件交付，取决于版本与账号权限。[能力不足时如何交接](references/hosts.md)

### 通用启动指令

> 请按附件中的 SKILL.md 和参考资料执行，用中文回复。先只要求我提供一段 15 秒连续绕车一圈的视频。检查后再收集四向照片，最后确认品牌、车型和年款。请按车型查找零部件，有参考替代时标出来源，无法核实的保留缺口。输出一个离线交互式 HTML。每轮渲染后都和原素材比对，告诉我差异。每次细化前先征得我同意，含首次最多五次。缺少工具时说明需要在哪里接着完成。

## 拍摄与资料要求

| 顺序 | 必须提供 | 如何拍摄或填写 |
| --- | --- | --- |
| 1 | 一段 15 秒的 360° 环车视频 | 车辆停稳，选择安全、空旷、光线均匀的地点。从正前方开始，保持稳定高度绕一整圈回到车头。保持全车入镜，不剪辑、变焦、加滤镜或补帧凑时长。优先 MP4、MOV。 |
| 2 | 正前、正后、正左、正右各一张独立照片 | 以坐在车内朝前的方向判断左右。相机正对车身，保持水平，拍全车轮。不要用斜角、拼图、镜像或视频截帧代替。推荐 JPEG、PNG、WebP。 |
| 3 | 品牌、车型、四位年款 | 例如「沃尔沃S90智雅豪华2025款」。知道配置、销售市场、发动机和驱动形式也可提供。有歧义时先核对。 |

时长允许半帧以内的计时误差，最多 50 毫秒。重复图片会被拦截。是否绕满一圈、角度是否正确、车辆是否一致，仍需看画面确认。若一起提供，依然按顺序检查，只补缺失或不合格的内容。避免拍入路人、车牌、私人地址等信息，仅使用获准处理的素材。

## 零部件与价格

Agent 按品牌、车型、年款、市场和配置检索厂商目录、经销商原厂件分图或供应商技术资料，打开实际页面核对适配条件、生产时间、图号和左右位置。只使用公开车型信息搜索。

| 等级 | 处理方法 |
| --- | --- |
| 精确适配 exact | 有适配证据。只有能追溯到目录条目时才显示原厂件号。 |
| 相关车型 related | 同代或可证实共平台，说明参考车型、差异和借用理由。 |
| 通用结构 generic | 结构原理已证实相符，按可靠资料示意，注明来源。 |
| 无法核实 | 记录缺口，不编造零件、数量、材质、件号或价格。 |

有同一零件的报价和汇率来源时才换算成人民币，保留日期与出处。模型内部编号不等于原厂件号。只有存在匹配车型的完整清单并逐项核对后，才能声称完整覆盖。[查证规则](references/research.md)

## 本地执行与验收

本机需要 Python 3.8 或更高版本、能从命令行运行的 FFmpeg 和 ffprobe，以及支持 WebGL 2 与 gzip DecompressionStream 的浏览器。Python 脚本只用标准库。最终 HTML 可直接从磁盘打开。

在仓库外创建独立工作目录。以下命令把 JOB 换成它的路径。一般由 Agent 根据[文件规范](references/contract.md)填写 intake.json、review.json、evidence.json 和 geometry.json。车主只需按要求提供素材与车辆信息。

~~~sh
python3 scripts/vehicle.py video JOB
python3 scripts/vehicle.py photos JOB
python3 scripts/vehicle.py check JOB
python3 scripts/vehicle.py build JOB JOB/vehicle-01.html
python3 scripts/vehicle.py report JOB
~~~

最后一条在看完实物对比并写好 rounds/01/comparison.json 后运行。外观视图按 1 至 4 分别查看前、后、左、右，按 5 和 6 对照视频里的两个斜角。检查轮距、轮心、轮廓、玻璃、车灯、内饰结构和交互，列出改善、退步与剩余差异。不能编造真实度百分比。

- 达标就交付。资料不足时说明缺什么，不能跳过比对。
- 需要细化时先展示差异、修正办法和当前轮次。明确询问后等待。一次同意只授权下一次，未回复或拒绝都停止。
- 例如第 1 轮明确同意后，才可执行 `python3 scripts/vehicle.py build JOB JOB/vehicle-02.html --approved-after 1`。之后仍要重新比对。
- 保留相同的 JOB 和 rounds 目录，跨会话或切换 Agent 不清零。脚本会拒绝缺失比对、轮次不符及第 6 次导出。命令行参数由执行者在获准后填写，脚本无法验证聊天授权本身。
- 第 5 轮仍要完成对比，选择其中最好的版本交付并告知剩余问题。[复核与确认规则](references/review.md)

## 常见问题

| 现象 | 建议 |
| --- | --- |
| 安装后找不到 | 检查是否有多余的目录层级、SKILL.md 的大小写和技能启用状态，重开会话。 |
| 视频时长不合格或视角错误 | 检查视频轨时长，按提示重新拍摄有问题的素材。 |
| 素材指纹不一致 | 重新检查新素材，复查几何与证据，保留已有轮次。 |
| 查询不到图纸 | 查其他可访问的可靠来源，标注替代和未覆盖的系统。 |
| 网页空白或交互缺失 | 检查浏览器图形支持、部件编号、几何数据、图层和动作标记。 |

维护者可运行 `python3 -m unittest discover -s tests -v` 和 `python3 tests/test_vehicle.py --demo`。演示文件仅用合成样车检查程序流程，不能用于判断真实车辆的还原精度。分享前检查 HTML 中的来源、备注、隐私和授权范围。技能不会自动把车辆网页发布到外网。
