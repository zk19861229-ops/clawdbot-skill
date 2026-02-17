#!/usr/bin/env python3
"""
Excel 文件处理脚本
支持：读取、创建、编辑、分析、清洗 Excel 文件
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


def read_excel(filepath: str, sheet_name: Optional[str] = None) -> Dict[str, Any]:
    """读取 Excel 文件内容"""
    try:
        if sheet_name:
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            return {"status": "success", "data": df.to_dict(orient="records"), "sheet": sheet_name}
        else:
            sheets = pd.read_excel(filepath, sheet_name=None)
            result = {}
            for name, df in sheets.items():
                result[name] = df.to_dict(orient="records")
            return {"status": "success", "sheets": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def list_sheets(filepath: str) -> Dict[str, Any]:
    """列出所有工作表"""
    try:
        wb = load_workbook(filepath, read_only=True)
        sheets = wb.sheetnames
        wb.close()
        return {"status": "success", "sheets": sheets}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def analyze_data(filepath: str) -> Dict[str, Any]:
    """分析 Excel 数据"""
    try:
        df = pd.read_excel(filepath)
        analysis = {
            "status": "success",
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "null_counts": df.isnull().sum().to_dict(),
            "numeric_stats": {},
        }

        numeric_cols = df.select_dtypes(include=["number"]).columns
        for col in numeric_cols:
            analysis["numeric_stats"][col] = {
                "min": float(df[col].min()) if not pd.isna(df[col].min()) else None,
                "max": float(df[col].max()) if not pd.isna(df[col].max()) else None,
                "mean": float(df[col].mean()) if not pd.isna(df[col].mean()) else None,
                "sum": float(df[col].sum()) if not pd.isna(df[col].sum()) else None,
            }

        analysis["preview"] = df.head(5).to_dict(orient="records")
        return analysis
    except Exception as e:
        return {"status": "error", "message": str(e)}


def create_excel(
    filepath: str,
    headers: Optional[List[str]] = None,
    rows: Optional[List[List[str]]] = None,
    data: Optional[str] = None,
) -> Dict[str, Any]:
    """创建新的 Excel 文件"""
    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Sheet1"

        if headers:
            for col_idx, header in enumerate(headers, start=1):
                cell = ws.cell(row=1, column=col_idx)
                cell.value = header
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

        if rows:
            for row_idx, row_data in enumerate(rows, start=2):
                for col_idx, value in enumerate(row_data, start=1):
                    ws.cell(row=row_idx, column=col_idx).value = value

        if data:
            lines = data.split(";")
            for row_idx, line in enumerate(lines, start=1 if not headers else 2):
                values = line.split(",")
                for col_idx, value in enumerate(values, start=1):
                    ws.cell(row=row_idx, column=col_idx).value = value.strip()

        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
            ws.column_dimensions[column_letter].width = max_length + 2

        wb.save(filepath)
        return {"status": "success", "message": f"文件已创建: {filepath}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def add_data(filepath: str, sheet_name: str, data: str) -> Dict[str, Any]:
    """向现有文件添加数据"""
    try:
        wb = load_workbook(filepath)
        ws = wb[sheet_name] if sheet_name in wb.sheetnames else wb.active
        last_row = ws.max_row + 1

        values = data.split(",")
        for col_idx, value in enumerate(values, start=1):
            ws.cell(row=last_row, column=col_idx).value = value.strip()

        wb.save(filepath)
        return {"status": "success", "message": f"已添加数据到第 {last_row} 行"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def set_cell(filepath: str, cell_ref: str, value: str) -> Dict[str, Any]:
    """设置单元格值"""
    try:
        wb = load_workbook(filepath)
        ws = wb.active
        ws[cell_ref] = value
        wb.save(filepath)
        return {"status": "success", "message": f"已设置 {cell_ref} = {value}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def add_formula(filepath: str, cell_ref: str, formula: str) -> Dict[str, Any]:
    """添加公式"""
    try:
        wb = load_workbook(filepath)
        ws = wb.active
        ws[cell_ref] = formula
        wb.save(filepath)
        return {"status": "success", "message": f"已在 {cell_ref} 添加公式: {formula}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def convert_csv_to_excel(input_file: str, output_file: str) -> Dict[str, Any]:
    """CSV 转换为 Excel"""
    try:
        df = pd.read_csv(input_file)
        df.to_excel(output_file, index=False)
        return {"status": "success", "message": f"已转换: {output_file}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def convert_excel_to_csv(input_file: str, output_file: str, sheet_name: Optional[str] = None) -> Dict[str, Any]:
    """Excel 转换为 CSV"""
    try:
        df = pd.read_excel(input_file, sheet_name=sheet_name)
        df.to_csv(output_file, index=False, encoding="utf-8-sig")
        return {"status": "success", "message": f"已转换: {output_file}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def clean_data(input_file: str, output_file: str) -> Dict[str, Any]:
    """清洗数据"""
    try:
        df = pd.read_excel(input_file)
        original_rows = len(df)
        df = df.dropna(how="all")
        df = df.drop_duplicates()
        df.to_excel(output_file, index=False)

        return {
            "status": "success",
            "message": f"数据已清洗并保存到: {output_file}",
            "stats": {
                "original_rows": original_rows,
                "cleaned_rows": len(df),
                "removed_rows": original_rows - len(df),
            },
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


def filter_data(filepath: str, output_file: str, column: str, operator: str, value: str) -> Dict[str, Any]:
    """筛选数据"""
    try:
        df = pd.read_excel(filepath)

        if column not in df.columns:
            return {"status": "error", "message": f"列 '{column}' 不存在"}

        try:
            filter_value = float(value)
        except:
            filter_value = value

        if operator == "==":
            df_filtered = df[df[column] == filter_value]
        elif operator == "!=":
            df_filtered = df[df[column] != filter_value]
        elif operator == ">":
            df_filtered = df[df[column] > filter_value]
        elif operator == "<":
            df_filtered = df[df[column] < filter_value]
        elif operator == ">=":
            df_filtered = df[df[column] >= filter_value]
        elif operator == "<=":
            df_filtered = df[df[column] <= filter_value]
        elif operator == "contains":
            df_filtered = df[df[column].astype(str).str.contains(filter_value)]
        else:
            return {"status": "error", "message": f"不支持的操作符: {operator}"}

        df_filtered.to_excel(output_file, index=False)
        return {"status": "success", "message": f"筛选结果已保存到: {output_file}", "filtered_count": len(df_filtered)}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def sort_data(filepath: str, output_file: str, column: str, order: str = "asc") -> Dict[str, Any]:
    """排序数据"""
    try:
        df = pd.read_excel(filepath)

        if column not in df.columns:
            return {"status": "error", "message": f"列 '{column}' 不存在"}

        ascending = True if order == "asc" else False
        df_sorted = df.sort_values(by=column, ascending=ascending)
        df_sorted.to_excel(output_file, index=False)

        return {"status": "success", "message": f"排序结果已保存到: {output_file}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Excel 文件处理工具")
    parser.add_argument("command", choices=["read", "sheets", "analyze", "stats", "create", "add", "set", "formula", "convert", "clean", "filter", "sort"], help="命令")
    parser.add_argument("file", nargs="?", help="文件路径")
    parser.add_argument("--sheet", type=str, help="工作表名称")
    parser.add_argument("--headers", type=str, help="表头，逗号分隔")
    parser.add_argument("--rows", type=str, help="数据行，分号分隔")
    parser.add_argument("--data", type=str, help="CSV 格式数据")
    parser.add_argument("--cell", type=str, help="单元格位置")
    parser.add_argument("--value", type=str, help="值")
    parser.add_argument("--formula", type=str, help="公式")
    parser.add_argument("--column", type=str, help="列名")
    parser.add_argument("--operator", type=str, help="操作符")
    parser.add_argument("--order", type=str, choices=["asc", "desc"], default="asc", help="排序方向")
    parser.add_argument("--input", type=str, help="输入文件（convert/clean/filter/sort用）")
    parser.add_argument("--output", type=str, help="输出文件")

    args = parser.parse_args()

    # 执行命令
    if args.command == "read":
        result = read_excel(args.file, args.sheet)
    elif args.command == "sheets":
        result = list_sheets(args.file)
    elif args.command == "analyze" or args.command == "stats":
        result = analyze_data(args.file)
    elif args.command == "create":
        headers = args.headers.split(",") if args.headers else None
        rows = [row.split(",") for row in args.rows.split(";")] if args.rows else None
        result = create_excel(args.file, headers, rows, args.data)
    elif args.command == "add":
        result = add_data(args.file, args.sheet or "Sheet1", args.data)
    elif args.command == "set":
        result = set_cell(args.file, args.cell, args.value)
    elif args.command == "formula":
        result = add_formula(args.file, args.cell, args.formula)
    elif args.command == "convert":
        if args.input.endswith(".csv"):
            result = convert_csv_to_excel(args.input, args.output)
        else:
            result = convert_excel_to_csv(args.input, args.output, args.sheet)
    elif args.command == "clean":
        result = clean_data(args.input, args.output)
    elif args.command == "filter":
        result = filter_data(args.input, args.output, args.column, args.operator, args.value)
    elif args.command == "sort":
        result = sort_data(args.input, args.output, args.column, args.order)
    else:
        result = {"status": "error", "message": "未知命令"}

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
