# 01 A1：正规式解析与 Thompson NFA

负责人：A；必须先完成阶段 00。

这是基于已有代码的阶段整合与学习材料，请如实登记来源，不补造历史作者或日期。

## 本包文件

- `ccgen/__init__.py`
- `ccgen/errors.py`
- `ccgen/regex.py`
- `ccgen/nfa.py`

## 本人验证

在目标仓库根目录执行：

```powershell
docker compose run --rm -T compiler stage 1
```

预期末尾为 `STAGE 01: PASS`。Docker 镜像初次由 A 构建；依赖未变无需每包重建。

本轮职责、接口、追踪样例和问答见 `doc/team/A.md`。

## 提交建议

先拉取上一位成员的提交，确认工作区干净；应用本包、理解并验证后再由 A 本人提交。
建议说明：`A1: 正规式解析与 Thompson NFA（基于既有实现整合）`。不自动设置 Git 身份、不自动提交。

B3 后前端完整可用，C3 后编译器完整可用，D3 做全量测试；早期阶段只验证自己的能力。
