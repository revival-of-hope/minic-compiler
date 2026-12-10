# C 的分工与代码学习指南

C 负责把 AST 变成能执行的程序：语义检查、LLVM IR、驱动与 clang 后端，提交 C1/C2/C3。使用既有算法实现整合时应如实说明来源，能够解释每个关键分支和接口。

## C1：语义检查，等待 B1

代码：minic/semantic.py 的 check。输入为约定的 AST 字典，输出诊断列表；合法结点同时绑定内部 `_slot` 存储名，供 IR 生成使用。

作用域用一组字典表示，查找从最内层向外层进行。声明重复检查当前层，使用变量检查所有可见层。大括号块以及 if/else/while 的单语句体创建嵌套作用域；离开时弹出。初始化表达式先检查，再登记新声明，因此内层 `int x=x+1;` 可以读取外层 x。

整数字面量限制在 0 到 2147483647。先去前导零再用长度和字典序比较，避免超长数字触发 Python 整数转换限制。这里的规则是本项目约定，不要把所有 C 语言行为自动套进 mini-C。

验证 stage 3。用 AST 小样例观察 S001 未声明、S002 重复声明、S003 越界。这个阶段使用合成 AST，不依赖尚未完成的完整 parser。

## C2：生成 LLVM IR，等待 B2

代码：minic/irgen.py 的 Generator.expression、statement、condition、generate。输入是经过语义绑定的树，输出文本 IR；必须先调用 semantic.check，不能把没有 `_slot` 的树直接交给 IR 生成器。

每个临时结果用 `%t1` 等名字。数字是常量，变量读用 load，赋值用 store，加减乘除对应 add/sub/mul/sdiv；比较产生 i1，再 zext 成 i32 的 0 或 1。条件把 i32 与 0 比较，非零为真。

声明的 alloca 统一收集到 main 的 entry，初始化/赋值仍按源代码顺序发生。if 用 then/else/end 标签和条件跳转；while 用 cond/body/end，循环体结尾跳回 cond。read/write 调用 scanf/printf，不代表程序有任意函数定义能力。

验证 stage 7。手工翻译 `int x=7; write(x);`，指出 store、load、printf；再画 while 的三块跳转。说明加减乘没有 nsw/nuw 标志以保留 32 位回绕；除法为有符号、向零截断，除零及 INT_MIN/-1 是明确限制。

## C3：驱动和后端，等待 B3

代码：minic/__main__.py、frontend.py、diagnostics.py、backend.py；examples/demo.mc 和 scripts/demo.sh；语义、IR、前端和后端测试。

驱动先保护输入及输出路径，再加载生成器生成的源码，依次保存 Token、AST、IR；出错阶段后立即停止。`--stop-after tokens/ast/ir` 用于观察单个阶段，不应偷偷调用 clang。前端加载当前源码而不是信任可能过期的 pyc。

退出码 0 表示成功，1 表示源程序错误，2 表示用法/规则/路径错误，3 表示后端错误。clang 缺失或失败时保留已生成的前端和 IR 产物。后端依次生成优化 IR、汇编和可执行程序；`--run` 将标准输入输出交给程序，编译信息放 stderr。

验证 stage 11 先确认到 IR 的完整链路。到 D3 后使用容器 demo，输入 5 应输出和 15、阶乘 120、奇偶 1；输入 10 应输出 55、3628800、0。解释 n 大时阶乘会按 32 位回绕，不能拿数学无限精度预期判断。

与 A/B 交接：不在生成器中写 mini-C 专用语义；C 依赖 B 的 AST 字段与 A 的行列信息。与 D 交接：容器产物写 /artifacts，对应宿主 out；不要尝试在只读源码目录写 build/out，也不要在 Windows 双击 Linux 编译产物。
