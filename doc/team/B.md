# B 的分工与代码学习指南

B 负责语法分析器生成：读取上下文无关文法，构造规范 LR(1) 表，再生成独立 parser 和构造报告。提交 B1、B2、B3 各一次；这些是基于现有实现的整合职责，不是既往贡献证明。

## B1：文法与构造动作，等待 A1

代码：ccgen/grammar.py 的 action_parse、read_grammar。输入是产生式文本与词法 Token 元数据；输出 productions、nonterminals、terminals、symbols、prefer。产生式有 id、lhs、rhs、action，空串用空列表表示。

`S -> X` 左边是非终结符，右边 X 可以是终结符；增广产生式另加一条新开始符号。动作 `$1` 表示传递第一个右部值，`Node(value=$1)` 表示构造结点；动作被解析为数据，不作为 Python 任意代码执行。引用越界必须在生成时失败。

验证 stage 2。自己比较 `S -> X => $1` 和 `S -> X => Node(value=$1)` 的输出结构差别，并试 `$2` 越界。此时还没有分析表，只完成文法读入，不能声称已经能解析源程序。

## B2：规范 LR(1)，等待 A2

代码：ccgen/lr1.py 的 build_tables，以及内部 first_sequence、closure、状态拓展和冲突收集。

FIRST 表示一个符号串可能开头的终结符；nullable 单独记录可推导空串。LR(1) 项目是 `(产生式编号, 点位置, 向前看符号)`。点左边已经匹配，右边还待匹配；向前看符号是归约决策的一部分，不是已经读入的字符。

闭包中，若点后是非终结符 B，就加入 B 的产生式项目，向前看取 FIRST(点后余串 + 原向前看)。goto 则把点越过某个文法符号，再求闭包。必须保留每个项目的向前看，不能只按 LR(0) 核合并成 LALR。

ACTION 对终结符给出 shift/reduce/accept，GOTO 对非终结符给出状态。未显式声明的冲突报错；mini-C 只声明 else 取移进，从而把 else 交给最近未配对的 if。不是“所有冲突都默认移进”。

验证 stage 6。手工画 `S -> X` 的三个状态，说明 shift X、reduce S->X、accept 的过程。解释 37 条原始产生式与 38 条含增广记录为何不矛盾。

## B3：独立 parser 与报告，等待 A3

代码：ccgen/templates/parser_template.py、codegen.py 的 parser_source、ccgen/__main__.py、report.py、rules/minic.grammar；测试为 test_parsegen、test_ccgen_cli、test_report。

生成器完成后输出 lexer.py、parser.py、两份 JSON 表、report.html。独立 parser 只用标准库，不导入 ccgen 或 minic。状态栈、值栈和位置栈同步变化；移进压入 Token，归约取出右部对应的值并执行构造动作，再按 GOTO 压入左部状态。

AST 不需要逐个保留分号、括号等语法标点。对 `1+2*3`，根表达式是 +，右子树是 *；对 `8/4/2`，左结合得到 `(8/4)/2`。关系链 `a<b<c` 按课程文法拒绝。语法错误报告实际记号、期望集合与位置，停止后不输出 AST。

验证 stage 10，此时完整前端已经可用。手工用计算器规则生成另一种语言的分析器，说明生成器未写死 mini-C。构造报告用于答辩展示正规式、状态数、FIRST、项目集、ACTION/GOTO 及冲突，不要把状态数量当作算法正确性的唯一证明。

与其他成员交接：A 提供词法 Token 定义和独立 lexer；B 提供 Token 到 AST 的转换；C 使用约定的 Program、VarDecl、BinaryOp 等结点；D 把树可视化。修改结点字段前必须同步 C/D，不能只在自己的规则文件里改名。
