# mini-C 编译器生成器与编译器

编译原理期末项目，基于已有实现整理为四人协作版本。生成器使用 Thompson、子集法、DFA 最小化和规范 LR(1)；编译器保存 Token、AST、LLVM IR，再调用 clang 生成机器程序。

## 网页演示

启动 Docker 的 Linux 引擎，在仓库根目录执行：

```powershell
docker compose up -d --build web
```

打开 [http://127.0.0.1:8080](http://127.0.0.1:8080)。点击「运行词法分析」，先看 Token，再点击继续，依次生成 AST、LLVM IR，最后编译运行。每次点击只执行一个阶段，流程图标随进度更新，已完成阶段可以回看，当前产物可以导出 ZIP。切换「分析器生成」可查看规则、生成分析器、下载 lexer.py / parser.py 或打开报告。

推荐先选「表达式」逐步查看产物，再选「完整演示」，输入 `5`，连续点击四次完成词法、语法、IR、编译运行，输出为 `15`、`120`、`1`。修改源码、输入或优化级别后从词法阶段重新开始。停止网页：`docker compose stop web`。有 Python 的环境也可运行 `python -B -m minic.web`；运行机器程序还需 clang 与链接环境。



## 使用 Docker

宿主只需 Docker Desktop / Linux Docker Engine，无需宿主 Python、clang、pip 或 Graphviz。先启动 Docker 的 Linux 引擎，在仓库根目录执行：

```powershell
docker compose build
docker compose run --rm -T compiler test
'5' | docker compose run --rm -T compiler demo
```

最后三行是 `15`、`120`、`1`。第一次构建需要联网；命令行 compiler 容器禁用网络，web 服务向宿主回环地址发布端口。镜像包含 Python 3.13.7 和 clang-16，使用非 root 用户，源码只读挂载；命令行产物保存到宿主 `out/`，网页产物通过「导出结果」保存。普通源码变化不用重建镜像，Python 服务代码变化需重启 web。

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