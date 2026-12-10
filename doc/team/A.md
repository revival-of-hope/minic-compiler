# A 的分工与代码学习指南

A 是创始人，承担初始化、A1、A2、A3、结题 5 个提交。核心职责是把词法规则变成能独立运行的扫描器；还负责来源登记和最终整合。以下是计划职责，实际提交时应记录本人真实修改与验证。

## 00 初始化

登记 SOURCE_BASELINE.md，建立仓库、基础 Docker 环境与团队约定。确认其他三人能拉取，避免把最终成品一次性提交后再补造阶段记录。验证 stage 0。此时只有环境和说明，不应演示完整编译。

## A1：正规式与 NFA，等待 00

代码：ccgen/regex.py 的 RegexParser、parse、singleton；ccgen/nfa.py 的 NFA.fragment、add、closure、move、accepts；公共错误在 errors.py。

输入是类似 `(a|b)*abb` 的正规式文本，先得到描述连接、选择、重复和字符集合的结构，再构造 NFA 的状态与边。边的字符集合为 None 表示 ε 边，不消耗输入。`fragment()` 为每个子表达式生成入口和出口；连接把前一段出口接到后一段入口，选择创建分叉，星号允许零次及回环。

手工追踪：对 `ab`，字符 a 和 b 各是一段，中间用 ε 接起来；对 `a|b`，入口经 ε 选择两条路径。`closure({入口})` 不读字符就沿 ε 到达更多状态，`move` 先吃一个字符再做闭包。

验证 `docker compose run --rm -T compiler stage 1`，接受 aabb、拒绝 abba。自己再试 abb、babb、空串。尚未有完整 DFA 或独立 lexer，不能要求整个项目测试通过。

需要能解释：为什么 NFA 可以有多条路径？ε 是否会吃掉源文件字符？为什么不能把所有正则识别直接交给 Python re？项目核心算法使用自己的 NFA，测试里的 re 对照不能代替实现。

## A2：DFA 与最小化，等待 D1

代码：ccgen/dfa.py 的 determinize、minimize；ccgen/lexspec.py 的规则读取与 build_tables；rules/minic.lex。接口输出词法表字典，包含 tokens、start、accept、trans 和统计信息。

子集法把一个 NFA 状态集合视为一个 DFA 状态。初态是 NFA 初态的 ε 闭包；遇到字符 c，把集合中每个状态读 c 可到达的状态合起来，再做 ε 闭包。用集合到编号的字典去重，直到无新集合。

最小化先按接受记号区分状态，再按“每个字符跳到哪个分组”反复细分。不能把接受不同 Token 的状态合并，否则关键字和标识符会混淆。最终 BFS 编号保证结果确定。

验证 stage 5；还可执行 `docker compose run --rm -T --entrypoint python compiler -m unittest discover -s tests -p test_lexgen.py -v`。这里明确覆盖容器入口，因为完整 test 子命令要等 D2 才提供。`(a|b)*abb` 最小 DFA 应为 4 状态。mini-C 的 177/48/44 是当前规则的测量值，不是所有语言固定的数字。

## A3：扫描器与输入保护，等待 D2

代码：ccgen/templates/lexer_template.py、codegen.py 的 lexer_source/render、lexcli.py、paths.py。`python -m ccgen.lexcli --lex rules/minic.lex --out /tmp/lexer` 可独立生成词法部分；完整 ccgen 命令要等 B3。

扫描器从当前位置不断转移，记录最近一次到达的接受状态；走不动时回退到最近接受位置。这是最长匹配。长度相同按规则顺序优先，因此 int 放在 IDENT 前，integer 仍必须整体是 IDENT。空白和注释被标记 skip，不输出记号。

错误字符要记录行列、跳过后继续，不能遇到第一个非法字符就丢失后续错误。文件开头的一个 BOM 可忽略，中间 BOM 仍非法；词素保留原文，显示文本会转义控制字符。

paths.py 在任何 mkdir/write 前规划全部输出，既比较 resolve 后路径，又用 samefile 识别硬链接。输入叫 lexer.py 时不能默默覆盖；输出之间的别名也不能互相覆盖。它不依赖 minic，保持生成器与语言无关。

验证 stage 9；D3 全量时还要关注 test_generator_paths.py。手工解释 `>=` 为什么不拆成两个记号、输入含 @/$ 如何报两条错误，以及保护检查为什么必须早于第一次写入。

## 13 结题，等待 D3

拉取 D3，核对完整测试、demo、文档、阶段摘要和四位成员实际过程材料；使用最终 README 统一入口。确认每人已经解释自己算法和交接接口，再由 A 以实际身份提交结题。不把别人的代码改名算作个人新增算法。
