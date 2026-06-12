import csv
from io import StringIO

from openpyxl import Workbook

from . import crud


def history_csv(db, **filters):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Thời gian", "Nhiệm vụ", "Loại", "Họ tên", "Lớp", "Tick trước", "Tick sau", "Người tạo"])
    for r in crud.history_query(db, **filters).all():
        writer.writerow(list(r))
    return output.getvalue()


def history_xlsx(path, db, **filters):
    wb = Workbook()
    ws = wb.active
    ws.title = "Lịch sử"
    ws.append(["Thời gian", "Nhiệm vụ", "Loại", "Họ tên", "Lớp", "Tick trước", "Tick sau", "Người tạo"])
    for r in crud.history_query(db, **filters).all():
        ws.append(list(r))
    wb.save(path)
    return path
