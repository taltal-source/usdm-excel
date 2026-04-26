from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .model import Document

_HEADERS = ['大要求ID', '大要求', '背景', 'ユーザーストーリー', '小要求ID', '小要求', '理由', '説明', '仕様ID', '仕様', '確認方法']
_COL_WIDTHS = [12, 28, 25, 30, 12, 28, 25, 25, 14, 40, 20]

_HEADER_FONT = Font(bold=True)
_REQ_FILL = PatternFill(fill_type='solid', fgColor='D9E1F2')    # 薄青
_SUBREQ_FILL = PatternFill(fill_type='solid', fgColor='FFF2CC')  # 薄黄
_WRAP = Alignment(wrap_text=True, vertical='top')
_META_FONT = Font(italic=True, color='808080')
_N = len(_HEADERS)


def write(doc: Document, path: str | Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = doc.title[:31]

    # タイトル行
    ws.append([f'タイトル: {doc.title}'])
    ws.merge_cells(f'A1:{get_column_letter(_N)}1')
    ws['A1'].font = Font(bold=True, size=13)
    ws['A1'].alignment = Alignment(horizontal='left', vertical='center')
    ws.row_dimensions[1].height = 22

    # メタデータ行
    for key, value in doc.meta.items():
        ws.append([f'meta: {key}: {value}'])
        mrow = ws.max_row
        ws.merge_cells(f'A{mrow}:{get_column_letter(_N)}{mrow}')
        ws[f'A{mrow}'].font = _META_FONT
        ws[f'A{mrow}'].alignment = Alignment(horizontal='left', vertical='center')
        ws.row_dimensions[mrow].height = 15

    # ヘッダ行
    ws.append(_HEADERS)
    hrow = ws.max_row
    for col_idx in range(1, _N + 1):
        cell = ws.cell(row=hrow, column=col_idx)
        cell.font = _HEADER_FONT
        cell.alignment = _WRAP
    ws.row_dimensions[hrow].height = 18

    # データ行
    for req in doc.requirements:
        story_text = '\n'.join(f'{i}. {s}' for i, s in enumerate(req.user_story, 1))
        req_row = [req.id, req.text, req.background or '', story_text] + [''] * 7
        ws.append(req_row)
        drow = ws.max_row
        for col_idx in range(1, _N + 1):
            cell = ws.cell(row=drow, column=col_idx)
            cell.fill = _REQ_FILL
            cell.alignment = _WRAP

        for subreq in req.sub_requirements:
            sr_row = ['', '', '', '', subreq.id, subreq.text, subreq.reason or '', subreq.description or '', '', '', '']
            ws.append(sr_row)
            srow = ws.max_row
            for col_idx in range(1, _N + 1):
                cell = ws.cell(row=srow, column=col_idx)
                cell.fill = _SUBREQ_FILL
                cell.alignment = _WRAP

            for spec in subreq.specs:
                sp_row = [''] * 8 + [spec.id, spec.text, spec.confirm or '']
                ws.append(sp_row)
                sprow = ws.max_row
                for col_idx in range(1, _N + 1):
                    ws.cell(row=sprow, column=col_idx).alignment = _WRAP

    # 列幅
    for col_idx, width in enumerate(_COL_WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    wb.save(str(path))
