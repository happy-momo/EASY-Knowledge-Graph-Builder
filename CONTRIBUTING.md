# 贡献指南 / Contributing

感谢你对 KG AI Builder 的关注！无论是新功能、bug 修复还是文档改进，都欢迎贡献。

Thank you for your interest in contributing to KG AI Builder! New features, bug fixes, and documentation improvements are all welcome.

---

## 中文

### 环境搭建

```bash
# 1. Fork 并克隆仓库
git clone https://github.com/<your-username>/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt
pip install pytest pytest-cov  # 测试依赖

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 填入至少一个 LLM API Key

# 5. 启动开发服务器
streamlit run app.py
```

### 开发流程

1. **分支规范**：从 `dev` 分支切出功能分支

   ```bash
   git checkout dev
   git checkout -b feature/your-feature
   ```

2. **Commit 规范**：使用类型前缀，中文或英文描述均可

   - `feat:` 新功能
   - `fix:` bug 修复
   - `docs:` 文档变更
   - `refactor:` 重构（不改行为）
   - `test:` 测试相关
   - `chore:` 构建/工具/依赖

3. **测试要求**：提交前确保全量测试通过

   ```bash
   pytest tests/ -v
   ```

   新功能必须附带单元测试；修改核心逻辑（`utils/`）时优先 TDD。

4. **代码规范**：
   - 遵循 PEP 8，导入顺序：标准库 → 第三方 → 本地模块
   - 公开函数使用类型注解与 Google 风格 docstring
   - 用户可见文案使用简体中文
   - 动态 HTML 内容必须 `html_escape` 转义

### 提交 PR

1. Push 到你的 fork 并打开 Pull Request（目标分支 `dev`）
2. 填写 PR 模板中的变更说明与测试情况
3. 等待 Review，通过后合并

---

## English

### Setup

```bash
git clone https://github.com/<your-username>/EASY-Knowledge-Graph-Builder.git
cd EASY-Knowledge-Graph-Builder

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
pip install pytest pytest-cov

cp .env.example .env
# Edit .env — fill in at least one LLM API Key

streamlit run app.py
```

### Workflow

1. **Branching**: branch off `dev`

   ```bash
   git checkout dev
   git checkout -b feature/your-feature
   ```

2. **Commit messages**: use type prefixes (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`)

3. **Testing**: `pytest tests/ -v` must pass before submitting. New features require unit tests; TDD is preferred for changes to `utils/`.

4. **Code style**: PEP 8; import order stdlib → third-party → local; type hints and Google-style docstrings on public functions; all dynamic HTML content escaped with `html_escape`.

### Submitting a PR

1. Push your fork and open a Pull Request targeting `dev`
2. Fill in the change description and testing section of the PR template
3. Wait for review

---

## 提问 / Questions

- Bug 报告：[Issue 模板](.github/ISSUE_TEMPLATE/bug_report.md)
- 功能建议：[Issue 模板](.github/ISSUE_TEMPLATE/feature_request.md)
