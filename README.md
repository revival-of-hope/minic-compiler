# mini-C 编译器生成器与编译器

生成器使用 Thompson、子集法、DFA 最小化和规范 LR(1)；编译器保存 Token、AST、LLVM IR，再调用 clang 生成机器程序。

## 使用 Docker

宿主只需 Docker Desktop / Linux Docker Engine，无需宿主 Python、clang、pip 或 Graphviz。先启动 Docker 的 Linux 引擎，在仓库根目录执行：

```powershell
docker compose build
docker compose run --rm -T compiler test
'5' | docker compose run --rm -T compiler demo
```

最后三行是 `15`、`120`、`1`。第一次构建需要联网；后续运行禁用容器网络。镜像包含 Python 3.13.7 和 clang-16，使用非 root 用户，源码只读挂载，产物保存到宿主 `out/`。普通源码变化不用重建镜像。

Linux 宿主先创建输出目录并映射当前用户：

```bash
mkdir -p out
MINIC_UID=$(id -u) MINIC_GID=$(id -g) docker compose run --rm -T compiler test
printf '5\n' | MINIC_UID=$(id -u) MINIC_GID=$(id -g) docker compose run --rm -T compiler demo
```

Docker 生成的是 Linux 可执行文件，应在容器中运行。

## 查看产物和分阶段运行

- `out/frontend/report.html`：正规式、自动机状态数、FIRST、LR(1) 项目与 ACTION/GOTO、冲突报告。
- `out/demo/tokens.txt` / `tokens.json`：记号、属性、行列。
- `out/demo/ast.txt` / `ast.json` / `ast.html` / `ast.dot`：AST；HTML 自包含，可离线双击打开。
- `out/demo/demo.ll` / `demo.opt.ll` / `demo.s` / `demo`：IR、优化 IR、汇编、Linux 程序。

```powershell
docker compose run --rm -T compiler generate
docker compose run --rm -T compiler compile examples/demo.mc --stop-after ast
docker compose run --rm -T compiler compile examples/demo.mc --stop-after ir
'5' | docker compose run --rm -T compiler compile examples/demo.mc --run
```

源代码位于只读 `/workspace`，生成物写到 `/artifacts`。`compile` 使用 `generate` 生成的前端，`demo` 自动完成全流程。退出码 0 成功，1 源程序错误，2 用法/规则/路径错误，3 后端错误。默认 `docker compose run --rm -T compiler` 检查当前交付阶段。

## 四人交替提交

A 为创始人，负责初始化和结题；A/B/C/D 各有三轮功能整合，共 14 个阶段。顺序为 `00 A初始化 → A1 → B1 → C1 → D1 → A2 → B2 → C2 → D2 → A3 → B3 → C3 → D3 → 13 A结题`。

[总操作指南](doc/team/README.md)、[A](doc/team/A.md)、[B](doc/team/B.md)、[C](doc/team/C.md)、[D](doc/team/D.md) 包含前置、文件、手工追踪、验证和问答。每个阶段包附 STAGE.md。完整前端在 B3 后可用，完整编译器在 C3 后可用，全量测试在 D3 验证。

阶段包用于新的干净仓库；推荐用随总包提供的 Apply-Stage.ps1 预检并应用，它拒绝错序、本地不同修改、链接和目录冲突，保留 .git。不要先解压最终项目再叠加早期阶段包。

## 正式文档与验证

- [程序设计文档 Word](doc/Program_Design.docx) 和 [PDF](doc/Program_Design.pdf)。
- [本轮验证摘要](doc/verification.json)。
- [来源与 AI 使用说明](SOURCE_BASELINE.md)。

各人姓名/学号、小组编号和真实协作截图由团队补充。阶段包是基于现有实现的整合材料，提交使用本人实际身份和时间，不能把分包计划当成已发生的原创开发历史。

## 语言范围

仅支持课程 mini-C 文法与 // 注释；没有函数、数组、逻辑运算或一元负号。变量先声明后使用，整数为 i32，未初始化变量置零，加减乘按 32 位回绕。语法错误只报告第一个；不检查除零、INT_MIN/-1 或非法 read 输入等运行时错误。

生成器在写入前检查输入/输出重名、符号链接、硬链接及目录冲突，冲突退出 2 并保留输入。mini-C 驱动同样保护源程序和所选分析器。Python 标准库是业务代码的全部 Python 依赖；系统编译依赖由 Docker 隔离。
