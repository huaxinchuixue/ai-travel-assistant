# 智能旅游助手提示词复核日志

项目入口：`07.AI_travel_7.py`。工具：PyCharm / Qoder CN。

| 编号 | 实际日期 | 功能与轮次 | 类型 | 截图文件 |
|---|---|---|---|---|
| P01 |  | 偏好与缺参校验 | 补充复核 |  |
| P02 |  | 一键生成攻略 | 补充复核 |  |
| P03 |  | 流式问答与多轮记忆 | 补充复核 |  |
| P04 |  | 会话删除，第 1 轮 | 补充复核 |  |
| P05 |  | 会话删除，第 2 轮 | 补充复核 |  |
| P06 |  | 会话删除，第 3 轮 | 补充复核 |  |

每条对话按下列格式保留完整提示词与回复，或附上原始导出文件。确认属于原开发过程的对话，可另补“历史记录”并填写实际日期。

## P01 偏好与缺参校验
- **提示词原文**
- 请检查 07.AI_travel_7.py 的一键生成攻略入口。城市或天数留空时，页面会怎样提示，还会不会发起模型请求？预算和兴趣留空时，默认值会写到哪里？请指出相关判断，先不要修改文件。
- **AI 回复全文或导出路径**
- 判定位置
- city = st.session_state["city_"].strip()
- day  = st.session_state["day_"].strip()
...
if not city or not day:
    st.sidebar.warning("请先填写城市和游玩天数。")
else:
    prompt = (...)
- 页面提示：只在侧边栏弹出一条 warning 请先填写城市和游玩天数。（L196），主区域没有任何提示；且提示语不区分到底缺了哪个字段。因为先 .strip()，所以纯空格也算“空”。
会不会发起请求：不会。 点击按钮触发的是按钮 rerun，此时 L187 的 st.chat_input 返回 None；走 if 分支时 prompt 没有被重新赋值，仍是 None，于是 L208 的 if prompt: 为假，整个对话块（展示用户消息、append、create 请求、save_session）全部跳过。请求不会发出，也不会崩溃。
但有一个隐性陷阱：判断读的是 st.session_state，不是输入框当前内容。而侧边栏写回 session_state 时都有非空保护（L163-L176 的 if city: / if day: 等）。所以如果用户先填过再手动清空输入框，session_state["city_"] 里残留旧值，L190-L191 读到的仍是旧城市/旧天数：warning 不出现，会直接按旧值发起请求。只有从未填过（或新建会话清空过）时才真正是“空”
- **效果评价**。
- Qoder CN 的回复区分了必填项缺失和可选项留空两种情况，说明了城市、游玩天数缺失时的处理方式，以及预算、兴趣偏好留空时默认说明的用途。回答覆盖了本轮提示词的主要问题，便于定位源码中的校验分支和攻略请求构造位置。
- **人工处理与验证**。
- 在 07.AI_travel_7.py 中检查「一键生成游玩攻略」按钮对应的代码，核对城市或游玩天数缺失时的提示及模型调用条件，并查看预算和兴趣偏好留空时使用的默认说明是否被写入攻略请求。本轮完成源码核对，未修改代码。
- **截图与提交**。
![P01 对话截图 1](evidence/P01-preference-check-1.png)

![P01 对话截图 2](evidence/P01-preference-check-2.png)

![P01 对话截图 3](evidence/P01-preference-check-3.png)
- 截图内容：P01 的提示词与 Qoder CN 回复，按对话顺序分为三张。
- 仓库位置：日志位于 `docs/prompt-log.md`，截图位于 `docs/evidence/`。
- 提交状态：已推送至 `main` 分支。

## P02 一键生成攻略
- **提示词原文**
- 以「北京、2 天、预算 600 元、喜欢逛古巷和吃美食」为例，请根据 07.AI_travel_7.py 追踪点击「一键生成游玩攻略」后的流程。说明这四项输入如何写入攻略提示词，并指出代码在哪里要求按天安排行程、说明交通和费用，以及提醒用户核实预约与开放时间。请标出对应代码位置，先不修改文件
- **AI 回复全文或导出路径**
已按示例逐一走流程，文件共 237 行，未做任何修改。
侧边栏输入框在每次 rerun 都会执行，非空才回写（[L162-L176](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L162-L176)）：
| 输入 | 控件 | 回写位置 | 写入结果 |
|---|---|---|---|
| 北京 | `city`（L162） | L163-L164 `if city:` | `session_state["city_"] = "北京"` |
| 2 | `day`（L166） | L167-L168 `if day:` | `session_state["day_"] = "2"` |
| 600元 | `money`（L170） | L171-L172 `if money:` | `session_state["money_"] = "600元"` |
| 喜欢逛古巷和吃美食 | `hobby`（L174） | L175-L176 `if hobby:` | `session_state["hobby_"] = "喜欢逛古巷和吃美食"` |
1. **按钮**（[L178](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L178)）触发 rerun，`generate_plan = True`；同时 [L187](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L187) 的 `chat_input` 返回 `None`。
2. **读取，并为默认值提供回退**（[L189-L193](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L189-L193)）：
   - `city = "北京"`、`day = "2"`
   - `money = "600元"`、`hobby = "喜欢逛古巷和吃美食"`（四项都非空，`or` 后面的默认文案**不会**生效）
3. **校验**（[L195](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L195)）：`not city or not day` 为假，进入 else 分支。
4. **生成攻略提示词**（[L198-L206](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L198-L206)），f-string 把四个局部变量按位置插入。本示例实际拼出的 `prompt` 文本是：
```
请为我制定一份北京的旅行行程。
- 游玩天数：2
- 预算：600元
- 兴趣偏好：喜欢逛古巷和吃美食

请按天安排上午、下午和晚上的活动，说明景点之间的交通方式，并估算门票和市内交通费用。遇到需要预约或开放时间可能变化的景点，请提醒我出发前核实。
```
5. **后面 `if prompt:` 成立**（[L208](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L208)）：这条攻略提示词被当作一条普通用户消息渲染（[L209](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L209)）并追加进历史（[L210](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L210)）。
6. **组装请求**（[L213-L223](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L213-L223)）：四项输入会以**第二种方式**再次写入，也就是通过系统提示词的占位符：

   `system_prompt` 定义在 [L27-L39](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L27-L39)，其中占位符是：城市 L30 `%s`、天数 L31 `%s`、预算 L32 `%s`、兴趣 L33 `%s`；[L217](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L217) 用 `system_prompt % (city_, day_, money_, hobby_)` 替换后得到 `用户游玩的城市:北京 / 用户游玩的天数:2 / 用户预算:600元 / 用户游玩的兴趣偏好:喜欢逛古巷和吃美食`；随后 L218 用 `*messages` 解包历史（含刚追加的那条攻略提示词）。

   注意：L217 取的是 `st.session_state` 原始值，不是 L190-L193 剪切空白后的局部变量，本例两者一致。
7. **流式输出并保存到磁盘**：逐块拼接并展示（[L226-L232](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L226-L232)）→ 追加 assistant 消息并调用 `save_session()`（[L233-L234](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L233-L234)），四项输入作为“城市/游玩天数/预算/游玩兴趣”字段落盘（[L66-L73](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L66-L73)）。
这三条要求**全部写在用户提示词模板里**，不在 `system_prompt` 中：
| 要求 | 代码位置 | 原文 |
|---|---|---|
| 按天安排行程 | [L203](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L203) | `请按天安排上午、下午和晚上的活动` |
| 说明景点间交通方式 | [L203](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L203) | `说明景点之间的交通方式` |
| 估算门票和市内交通费用 | [L204](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L204) | `并估算门票和市内交通费用` |
| 提醒核实预约与开放时间 | [L205](file:///E:/PythonProject/PythonProject/AI_Travel_Assistant/07.AI_travel_7.py#L205) | `遇到需要预约或开放时间可能变化的景点，请提醒我出发前核实。` |
L203-L205 是三个相邻的字符串字面量，Python 会自动拼接成一句连续指令。
- 三项要求只存在于**这一条用户消息**里，`system_prompt`（L27-L39）只承载四项输入和风格规则（L34-L38）。后续用 `chat_input` 追问时，它们仅作为历史消息被 `*messages`（L218）带进上下文，不会作为固定规则重复下发。
- `day` 原样按字符串插入（L200），`"2"`、`"两天"`、`"2天"` 都能通过 L195 的非空校验，没有做数字格式转换，“北京 2 天”的单位约束完全依赖模型自行理解。
- 预算 `600元` 只出现在文本里（L201 与 L217），代码中没有任何结构化字段或费用校验逻辑。
- **效果评价**。
- Qoder CN 梳理了「一键生成攻略」的处理流程，说明了旅行城市、游玩天数、预算及兴趣偏好如何写入攻略提示词。
- **人工处理与验证**。
- 人工对照 07.AI_travel_7.py 中的 if generate_plan: 分支，核对了提示词中关于每日活动、交通方式、费用估算和预约提醒的要求，本次复核保留原有代码。结合图 5-12 至图 5-15 的运行结果，系统能够根据「北京、2 天、预算 600 元、喜欢逛古巷和吃美食」生成分日攻略，并支持用户围绕该攻略继续追问。
- **截图与提交**。
P02 的 Qoder CN 复核过程分为 4 张截图，按对话顺序保存在
`docs/evidence/`。运行效果参见报告图 5-12 至图 5-15。

![P02 一键生成攻略复核 1](evidence/P02-plan-review-1.png)

![P02 一键生成攻略复核 2](evidence/P02-plan-review-2.png)

![P02 一键生成攻略复核 3](evidence/P02-plan-review-3.png)

![P02 一键生成攻略复核 4](evidence/P02-plan-review-4.png)
- 仓库位置：日志位于 `docs/prompt-log.md`，截图位于 `docs/evidence/`。
- 提交状态：已推送至 `main` 分支。
## P03 流式问答与记忆
- **提示词原文**
- 请根据 07.AI_travel_7.py，按执行顺序说明同一会话中的一次追问如何处理：本轮问题何时写入消息列表，模型请求怎样带上历史问答，流式文本怎样拼接并显示，完整回复何时写回会话并保存。请标出关键变量和代码位置，先不修改文件
- **AI回复全文或导出路径**
- 第 1 步：提交触发 rerun
用户在 st.chat_input 提交后，Streamlit 会从头重新执行整个脚本。同一浏览器会话内 st.session_state 会跨 rerun 保留，因此 messages、city_、day_、money_、hobby_、file_name 仍然是上一轮的值
- 第 2 步：历史问答先被重放出来（L46-L59）
- if "messages" not in st.session_state:
    st.session_state["messages"] = []          # L46-L47：已存在则不初始化
for message in st.session_state["messages"]:   # L48
    st.chat_message(message["role"]).write(message["content"])  # L49
- 第 3 步：侧边栏执行，「攻略分支」不进入（L135-L206）
历史会话列表渲染（L145、L91-L98）。
四个偏好输入框用 session_state 做默认值渲染（L162-L176）。
L178 generate_plan = st.button(...) 本次为 False（用户没点按钮），所以 L189-L206 整块跳过。这一点很关键：追问不会重新拼装攻略提示词，也不会重新触发“请按天安排……”那段文本。
客户端对象 L181-L184 每次 rerun 都会重建，但这只是对象构造，不产生请求。
- full_response = ""                      # L226：累计缓冲，初始为空串
response_message = st.empty()           # L227：占位组件，固定显示位置
for chunk in response:                  # L228：逐块迭代流式响应
    if chunk.choices[0].delta.content is not None:   # L229：过滤空块/思考块/收尾块
        content = chunk.choices[0].delta.content     # L230：本块增量文本
        full_response += content                     # L231：前缀累加
        response_message.chat_message("assistant").write(full_response)  # L232
- 写回时刻：流全部迭代结束之后一次性追加整条 assistant 消息（不是流式过程中逐块写）。
L233 之后内存里形成完整的一问一答结尾。
L234 调用 save_session()（L62-L76）：以 "w" 模式全量重写 session_space/{file_name}.json，写入四个偏好 + 完整 messages（含本轮 user 与 assistant）+ 文件名，ensure_ascii=False 保证中文可读。由于文件名不变，同一会话的所有问答都累积进同一个 json。
时序边界：若流式迭代中途抛异常，L233 与 L234 都不会执行。本轮 user 消息只存在于内存 messages，未落盘，且下次写入时也会随之被全量覆盖（追加成“悬空的 user”）。
- **效果评价**。
- Qoder CN 按执行顺序说明了本轮问题写入、历史消息传递、流式回复拼接和会话保存过程
- **人工处理与验证**。
- 人工对照源码核对了消息追加位置、回复显示方式及 save_session() 的调用时机，本次复核保留原实现。结合浏览器中的多轮问答结果，可以观察到系统能够承接前一轮话题继续回答。流式片段的拼接和历史消息的传递分别参见第六章 T04 和 T05 测试记录。
- **截图与提交**。
- ### 截图与提交
P03 的 Qoder CN 复核记录共 5 张截图，按对话顺序保存在 `docs/evidence/`，用于佐证对历史消息传递、流式回复拼接和会话保存过程的分析。

![P03 流式问答与多轮记忆复核 1](evidence/P03-stream-memory-1.png)

![P03 流式问答与多轮记忆复核 2](evidence/P03-stream-memory-2.png)

![P03 流式问答与多轮记忆复核 3](evidence/P03-stream-memory-3.png)

![P03 流式问答与多轮记忆复核 4](evidence/P03-stream-memory-4.png)

![P03 流式问答与多轮记忆复核 5](evidence/P03-stream-memory-5.png)

提交状态：已推送至 `main` 分支。
- ## P04 会话删除·第一轮
- **提示词原文**
- 请分析 07.AI_travel_7.py 中删除历史会话后，JSON 文件已移除但页面可能仍显示旧记录的原因。请按实际执行顺序说明侧栏列表和聊天区何时渲染、delete_one_session() 何时删除文件，以及删除当前会话和删除其他会话时是否都会执行 st.rerun()。请指出对应代码位置，先不修改文件
- **AI回复全文或导出路径**
- 已重新核对文件（237 行，未改动）。核心结论：删除别的会话时 st.rerun() 不会执行，侧栏列表又用的是删除前算好的快照，所以本次运行画出来的旧行会一直留在页面上，直到下一次交互触发 rerun。
一、一次脚本运行的渲染顺序（自上而下）
顺序
代码位置
做什么
1
L46-L49
聊天区先渲染：遍历 messages，用 st.chat_message(role).write(content) 把历史问答画出来
2
L50-L59
补齐 day_/money_/hobby_/city_/file_name 默认值
3
L62-L132
只定义函数，不执行
4
L145
侧栏列表在这里取快照：session_list = load_session_list() 扫描 session_space 目录并按文件名降序排序（L91-L98）
5
L147-L156
按快照逐行渲染“会话名按钮 + 删除按钮”，st.button("删除", key=session) 在 L155
6
L157-L210
分隔线、出游偏好、一键生成按钮、chat_input 及后续对话逻辑
注意顺序要点：聊天区（第 1 步）先于侧栏（第 4、5 步）渲染，侧栏列表是“本次运行开始时”的目录快照。
二、点击「删除」那一次运行的实际时序
点删除 → 触发 rerun → 上面 6 步重跑一遍。当循环走到被删会话 X 时：
L155 的 st.button("删除", key=session) 返回 True——此时 X 这一行的按钮已经画到页面上了；
L156 同步调用 delete_one_session(X)；
函数内部 L121 执行 os.remove(...)，json 文件在这一刻就被删掉了——发生在侧栏渲染阶段中途、聊天区已经渲染完之后，而不是“下一次页面加载时”；
接着 L123 判断 session == st.session_state["file_name"]，进入两个不同分支（见下表）；
若没有触发 rerun，脚本继续执行 L157 之后的代码正常收尾，本次运行生成的页面输出就定格了：X 行是删除前画的、session_list 是 L145 取的老快照，两者都不会再更新。
三、两个分支的对比：是不是都会 st.rerun()？
函数结构（L118-L132）：
- def delete_one_session(session):
    try:
        if os.path.exists(...):
            os.remove(...)                      # L121 删文件：两个分支都会执行
            if session == st.session_state["file_name"]:   # L123
                st.session_state["messages"] = []          # L124
                ... 清空 city_/day_/money_/hobby_ ...       # L125-L128
                st.session_state["file_name"] = 新时间戳    # L129
                st.rerun()                      # L130 ★ 只在 if 内部
    except Exception as e:
        st.error(f"删除会话失败:{e}")           # L131-L132 不 rerun
四、“文件已删但页面仍显示旧记录”的根因
两个原因叠加，缺一不可：
快照滞后：L145 的 session_list 在删除之前就已生成，循环（L147-L156）消费的是内存里的这份旧列表，本次运行绝不会回头重扫 session_space 目录。
缺少 rerun：删除非当前会话时 L130 不执行，Streamlit 不会重建页面；而被删会话的按钮在 L155 判断返回 True 的同一语句里就已经渲染出去了，于是旧行原样留在界面上。
这种“残留”是暂时性的：下一次任何交互触发 rerun（点任意按钮、在输入框敲字、提交问题、刷新浏览器）时，L145 重新 load_session_list()，磁盘上已没有 X 的 json，X 行自然消失。删除当前会话之所以没有这个现象，正是因为它走了 L130 的 st.rerun()。
- **效果评价**。
- 本轮使用 Qoder CN 分析了历史会话删除后的页面刷新问题。
- **人工处理与验证**。
- 人工对照源码核查了历史列表的读取位置、JSON 文件的删除顺序以及 st.rerun() 的作用范围，确认文件删除与页面更新涉及不同的执行步骤。本轮仅完成问题定位和源码复核，后续将在 P05 中确定最小修改方案。
- **截图与提交**。
- ### 截图与提交
P04 共保留 4 张 Qoder CN 对话截图，按对话顺序存放在 `docs/evidence/`。本轮截图记录了历史会话删除后的页面刷新问题，以及对 JSON 文件删除、页面渲染顺序和 `st.rerun()` 作用范围的分析。

![P04 历史会话删除问题定位 1](evidence/P04-session-delete-1.png)

![P04 历史会话删除问题定位 2](evidence/P04-session-delete-2.png)

![P04 历史会话删除问题定位 3](evidence/P04-session-delete-3.png)

![P04 历史会话删除问题定位 4](evidence/P04-session-delete-4.png)

提交状态：已推送至 `main` 分支。
- ## P05 会话删除·第二轮
- **提示词原文**
- 接着上一轮分析，请针对 delete_one_session() 给出最小修改方案。文件删除成功后，如果删的是当前会话，就清理当前聊天与偏好再刷新。如果删的是其他会话，就保留当前内容，只刷新历史列表。请给出修改前后的相关代码片段，明确 st.rerun() 放在哪一行之后、与哪一行对齐。先给建议，暂时不要修改文件
- **AI回复全文或导出路径**
- 已确认当前实现（L117-L132）。最小方案只有一处动作：把 st.rerun() 从“当前会话”分支里提出来，文件删除成功后无条件执行。状态清理逻辑原样保留，调用方和列表函数都不动。
问题：L130 的 st.rerun() 属于 L123 的 if 块（16 空格缩进），删除其他会话时整块跳过 → 删了文件但页面不重画，侧栏残留旧行。
- #定义函数，删除单个会话信息
def delete_one_session(session):
    try:
        if os.path.exists(f"session_space/{session}.json"):
            os.remove(f"session_space/{session}.json")              # L121
            #如果删除的是当前会话,把页面恢复初始状态（类似新建会话,但不产生新文件）
            if session == st.session_state["file_name"]:           # L123
                st.session_state["messages"] = []                  # L124
                st.session_state["city_"] = ""                     # L125
                st.session_state["day_"] = ""                      # L126
                st.session_state["money_"] = ""                    # L127
                st.session_state["hobby_"] = ""                    # L128
                st.session_state["file_name"] = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")  # L129
            #文件删除成功后统一刷新:当前会话→聊天区/偏好已清空;其他会话→内容保留,委托 L145 重扫目录
            st.rerun()                                             # ← 新位置
    except Exception as e:
        st.error(f"删除会话失败:{e}")
- 改动本质上只是“一行去缩进”：
删除原 L130 的 st.rerun()；
新增的 st.rerun() 放在原 L129（st.session_state["file_name"] = ...）那一行之后，缩进由 16 个空格改为 12 个空格，即：
与 L121 的 os.remove(...) 左对齐；
与 L123 的 if session == st.session_state["file_name"]: 左对齐；
位置在 if 块结束之后、except Exception as e: 之前，成为函数成功路径的最后一条语句。
- 几个需要注意的点
失败路径不刷新：os.remove 抛异常时进入 L131-L132，只弹 st.error，不 rerun。这是对的，文件没变，页面无需重建。
放在 try 内是安全的：st.rerun() 抛出的控制流异常继承自 BaseException 而非 Exception，不会被 except Exception 捕获；现行代码里 L130 本来就在 try 内，运行正常也印证了这一点。因此不必把它挪到 try 外面。
调用处无需改动：L156 delete_one_session(session) 保持原样；load_session_list()（L91-L98）也无需改，它每次运行都会重新扫盘，这正是“其他会话删除后只刷新列表”的实现基础。
可选的边界补充（非必需）：若文件已不存在（os.path.exists 为假，如被外部删除），列表仍会残留该行；如要一并处理，可在 L120 的 if 增加 else: st.rerun()。不属于最小方案，按需取舍。
与现状一致的部分不变：file_name 的匹配仍以内层 if 为准，当前会话的 5 项状态清理不动一行。
按你的要求，以上仅为建议，文件尚未做任何修改。
- **效果评价**。
- 本轮要求 Qoder CN 在保留现有删除逻辑的基础上，明确页面刷新语句的插入位置。
- **人工处理与验证**。
- 人工对照源码确认，刷新语句应位于文件删除成功的分支内，并置于判断是否为当前会话的分支之外，才能覆盖两种删除场景。本轮完成修改方案的核对，实际页面表现留待 P06 分别验证。
- **截图与提交**。
- ### 截图与提交

P05 共保留 4 张 Qoder CN 对话截图，按对话顺序存放在 `docs/evidence/`。截图记录了本轮对最小修改方案的追问，以及 Qoder CN 对 `st.rerun()` 插入位置、缩进层级和两种会话删除场景的说明。

![P05 会话删除修改方案 1](evidence/P05-session-delete-1.png)

![P05 会话删除修改方案 2](evidence/P05-session-delete-2.png)

![P05 会话删除修改方案 3](evidence/P05-session-delete-3.png)

![P05 会话删除修改方案 4](evidence/P05-session-delete-4.png)

提交状态：已推送至 `main` 分支。