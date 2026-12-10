## 严格覆盖顺序

| 顺序 | 成员与轮次 | 整合内容                                   | 前置                    |
| ---: | ---------- | ------------------------------------------ | ----------------------- |
|   00 | A 初始化   | 来源、协作说明、基础 Docker 环境和阶段检查 | 空仓库，仅允许已有 .git |
|   01 | A1         | 正规式解析与 Thompson NFA                  | 00                      |
|   02 | B1         | 文法、产生式与 AST 构造动作                | 01                      |
|   03 | C1         | 变量作用域与语义检查                       | 02                      |
|   04 | D1         | AST 文本、DOT、SVG/HTML                    | 03                      |
|   05 | A2         | 子集法、DFA 最小化、词法规则表             | 04                      |
|   06 | B2         | FIRST、规范 LR(1)、ACTION/GOTO             | 05                      |
|   07 | C2         | LLVM IR 翻译                               | 06                      |
|   08 | D2         | 容器测试与编译运行入口                     | 07                      |
|   09 | A3         | 独立词法分析器与写入路径保护               | 08                      |
|   10 | B3         | 独立语法分析器、完整生成器和构造报告       | 09                      |
|   11 | C3         | 编译器驱动、诊断、clang 后端与 demo        | 10                      |
|   12 | D3         | 全量集成测试、正式设计文档                 | 11                      |
|   13 | A 结题     | 最终入口和交付核对                         | 12                      |

三轮按 A/B/C/D 交替；同轮不是四人并行覆盖。可以提前阅读和在自己的分支练习，但应用到共享主线时必须等待上一阶段已提交且拉取成功。B3 后才能使用完整生成器，C3 后才能编译完整 mini-C 程序，D3 才运行全部测试。

## Windows 从干净仓库开始

先把总包解压到一个交付目录，例如 `F:\minic-delivery`。新仓库例如 `F:\minic-team`，两者必须不同。以下路径是使用示例，需替换为本人实际目录。

```powershell
git init F:\minic-team
powershell -NoProfile -File F:\minic-delivery\Apply-Stage.ps1 -Package F:\minic-delivery\stages\00_A_init.zip -Target F:\minic-team
Set-Location F:\minic-team
docker compose build
docker compose run --rm -T compiler stage 0
git add .
git commit -m "init: 登记来源并建立四人整合环境"
```

后续成员先 `git pull`，再将 `-Package` 指向清单中的下一个包。可先加 `-CheckOnly` 只预检。应用工具检查阶段顺序、包内 SHA-256、目标旧文件摘要；一项不匹配会在写入前停止。`.git` 和无关文件保持原状；重复应用同包只校验，不重写。



## Docker 使用

宿主只需 Docker Desktop，切换 Linux containers 并确认 Engine running；不用在宿主安装 Python、clang 或 pip 依赖。第一次构建需要联网，镜像完成后运行不需要联网。

```powershell
docker compose build
docker compose run --rm -T compiler test
'5' | docker compose run --rm -T compiler demo
```

前两条完整测试/demo 应在阶段 12 及以后执行。较早阶段使用 `stage 序号`。初始镜像已包含 Python 3.13.7 和 clang-16；平时源码只读挂载，因此新增阶段不需要重建依赖镜像。修改 Dockerfile 时再构建。

产物在仓库的 `out/frontend/`、`out/demo/`。双击 out/demo/ast.html 看树，文本产物可直接打开；容器生成的是 Linux 可执行文件，应在容器内运行，不能把它当 Windows .exe 双击。

Linux/macOS 用户可用 Python 标准库理解阶段格式，或手动解压；Windows 的安全应用器不依赖宿主 Python。Linux 上先 `mkdir -p out`，再使用 `MINIC_UID=$(id -u) MINIC_GID=$(id -g) docker compose run --rm -T compiler demo`，使产物归当前用户所有；不要为绕过权限随意改成 root。macOS Docker Desktop 通常可使用默认用户映射。


