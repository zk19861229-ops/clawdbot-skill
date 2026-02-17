# Excel 文件处理 Skill

## 技能概述

用于处理电子表格文件的技能。当用户想要以下操作时触发此技能：

- 📂 **打开/读取** 现有的 .xlsx, .xlsm, .csv, .tsv 文件
- ✏️ **编辑/修改** 现有文件（添加列、计算公式、格式化、图表、清洗数据）
- 🆕 **创建** 新的电子表格文件
- 🔄 **格式转换**（CSV ↔ Excel 等）
- 🧹 **清洗** 混乱的表格数据

## 触发条件

- 用户提及电子表格文件（"Excel"、"xlsx"、"表格"等）
- 用户要求处理数据并生成表格文件
- 用户要求分析数据并输出结果

---

## 功能列表

### 1. 读取和分析数据

```python
# 读取 Excel 文件
python scripts/excel_handler.py read data.xlsx

# 查看所有工作表
python scripts/excel_handler.py sheets data.xlsx

# 分析数据（统计、预览等）
python scripts/excel_handler.py analyze data.xlsx
```

### 2. 创建新文件

```python
# 创建新的 Excel 文件
python scripts/excel_handler.py create output.xlsx --data "姓名,年龄,城市" --rows "张三,25,北京"

# 从 CSV 转换
python scripts/excel_handler.py convert input.csv output.xlsx

# 创建带公式的文件
python scripts/excel_handler.py create formula.xlsx --formula "B1=C1+D1"
```

### 3. 编辑现有文件

```python
# 添加数据
python scripts/excel_handler.py add data.xlsx --sheet Sheet1 --data "新行,数据"

# 修改单元格
python scripts/excel_handler.py set data.xlsx --cell A1 --value "新值"

# 添加公式
python scripts/excel_handler.py formula data.xlsx --cell B10 --formula "=SUM(A1:A9)"
```

### 4. 数据清洗

```python
# 清洗数据（去除空行、修复格式等）
python scripts/excel_handler.py clean messy.xlsx output.xlsx

# 删除重复行
python scripts/excel_handler.py dedup data.xlsx output.xlsx
```

### 5. 数据分析

```python
# 统计摘要
python scripts/excel_handler.py stats data.xlsx

# 筛选数据
python scripts/excel_handler.py filter data.xlsx --column 年龄 --operator ">" --value 20

# 排序
python scripts/excel_handler.py sort data.xlsx --column 销售额 --order desc
```

---

## 使用示例

### 场景 1：创建销售报表

```
用户：帮我创建一个销售报表，包含产品名称、销售额、数量三列
→ 自动创建 Excel 文件并添加表头
```

### 场景 2：数据分析

```
用户：分析一下这个 Excel 文件中的数据
→ 自动读取并生成数据统计摘要
```

### 场景 3：清洗数据

```
用户：帮我清洗这个乱糟糟的表格
→ 自动识别并修复格式问题、删除空行等
```

---

## 注意事项

### ✅ 推荐做法

- 使用 **Excel 公式** 而非 Python 计算硬编码值
- 保持文件格式专业整洁
- 确保公式无错误（#REF!、#DIV/0! 等）

### ❌ 避免事项

- 不要交付有公式错误的文件
- 不要硬编码计算结果，应使用公式
- 不要忽略现有文件的格式规范

---

## 环境要求

| 依赖 | 说明 |
|------|------|
| Python 3.8+ | 运行环境 |
| openpyxl | Excel 文件读写 |
| pandas | 数据分析 |
| LibreOffice (可选) | 公式重算（Linux/macOS） |

## 安装依赖

```bash
pip install openpyxl pandas
```
