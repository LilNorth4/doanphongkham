"""Đọc cấu trúc cơ sở dữ liệu thật từ các tệp Flyway (db/migration/V*.sql): bảng, cột, khóa chính, khóa ngoại.

Dùng để sinh ERD và kiểm tra số liệu trong báo cáo khớp với mã nguồn.
    python -I docs/bao-cao/nguon/csdl.py            -> in tóm tắt: số bảng, trigger, view, danh sách bảng
"""
import glob
import os
import re
import sys

DU_AN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
THU_MUC_SQL = os.path.join(DU_AN, 'backend', 'src', 'main', 'resources', 'db', 'migration')

TU_KHOA_RANG_BUOC = ('PRIMARY', 'UNIQUE', 'KEY', 'INDEX', 'CONSTRAINT', 'CHECK', 'FOREIGN', 'FULLTEXT')


def _bo_chu_thich(sql):
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.S)
    sql = re.sub(r"COMMENT\s*=?\s*'(?:[^']|'')*'", '', sql, flags=re.I)   # chú thích có dấu phẩy, ngoặc
    return '\n'.join(re.sub(r'--.*$', '', d) for d in sql.split('\n'))


def _tach_dong(than):
    """Tách phần thân CREATE TABLE theo dấu phẩy ở mức ngoặc 0."""
    dong, muc, cur, nhay = [], 0, '', None
    for ch in than:
        if nhay:
            if ch == nhay:
                nhay = None
            cur += ch
            continue
        if ch in "'\"":
            nhay = ch
        elif ch == '(':
            muc += 1
        elif ch == ')':
            muc -= 1
        if ch == ',' and muc == 0:
            dong.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        dong.append(cur.strip())
    return dong


def _cac_tep():
    def so(f):
        return int(re.match(r'V(\d+)__', os.path.basename(f)).group(1))
    return sorted(glob.glob(os.path.join(THU_MUC_SQL, 'V*.sql')), key=so)


def doc_csdl():
    """Trả về (bang, so_trigger, so_view): bang[ten] = {'cot': [(ten, kieu, la_pk)], 'fk': [(cot, bang_dich)]}."""
    bang, trigger, view = {}, set(), set()
    for tep in _cac_tep():
        sql = _bo_chu_thich(open(tep, encoding='utf-8').read())
        for m in re.finditer(r'CREATE TABLE (?:IF NOT EXISTS )?`?(\w+)`?\s*\(', sql, re.I):
            bat_dau, muc, i, nhay = m.end(), 1, m.end(), None
            while muc:
                ch = sql[i]
                if nhay:
                    nhay = None if ch == nhay else nhay
                elif ch in "'\"":
                    nhay = ch
                else:
                    muc += {'(': 1, ')': -1}.get(ch, 0)
                i += 1
            ten = m.group(1)
            cot, fk, pk, uq, nul = [], [], set(), set(), set()
            for d in _tach_dong(sql[bat_dau:i - 1]):
                tu = d.split()
                if not tu:
                    continue
                dau = tu[0].upper()
                if dau in TU_KHOA_RANG_BUOC:
                    k = re.search(r'PRIMARY KEY\s*\(([^)]*)\)', d, re.I)
                    if k:
                        pk |= {c.strip(' `') for c in k.group(1).split(',')}
                    k = re.match(r'(?:CONSTRAINT\s+`?\w+`?\s+)?UNIQUE(?:\s+(?:KEY|INDEX))?(?:\s+`?\w+`?)?\s*\(([^)]*)\)',
                                 d, re.I)
                    if k and ',' not in k.group(1):
                        uq.add(k.group(1).strip(' `'))
                    for f in re.finditer(r'FOREIGN KEY\s*\(`?(\w+)`?\)\s*REFERENCES\s*`?(\w+)`?', d, re.I):
                        fk.append((f.group(1), f.group(2)))
                    continue
                ten_cot = tu[0].strip('`')
                kieu = re.sub(r'\(.*', '', tu[1]).upper() if len(tu) > 1 else ''
                if re.search(r'PRIMARY KEY', d, re.I):
                    pk.add(ten_cot)
                if re.search(r'\bUNIQUE\b', d, re.I):
                    uq.add(ten_cot)
                r = re.search(r'REFERENCES\s*`?(\w+)`?', d, re.I)
                if r:
                    fk.append((ten_cot, r.group(1)))
                if not re.search(r'NOT NULL|PRIMARY KEY', d, re.I):
                    nul.add(ten_cot)
                cot.append([ten_cot, kieu])
            bang[ten] = {'cot': [(c, k, c in pk) for c, k in cot], 'fk': fk, 'duy_nhat': uq | (pk if len(pk) == 1 else set()),
                         'co_the_null': nul - pk}
        for m in re.finditer(r'ALTER TABLE\s+`?(\w+)`?\s+ADD\s+(?:CONSTRAINT\s+`?\w+`?\s+)?UNIQUE(?:\s+(?:KEY|INDEX))?'
                             r'(?:\s+`?\w+`?)?\s*\(([^),]*)\)', sql, re.I):
            if m.group(1) in bang:
                bang[m.group(1)]['duy_nhat'].add(m.group(2).strip(' `'))
        for m in re.finditer(r'DROP TABLE (?:IF EXISTS )?`?(\w+)`?', sql, re.I):
            bang.pop(m.group(1), None)
        for m in re.finditer(r'CREATE TRIGGER\s+`?(\w+)', sql, re.I):
            trigger.add(m.group(1))
        for m in re.finditer(r'DROP TRIGGER (?:IF EXISTS )?`?(\w+)', sql, re.I):
            trigger.discard(m.group(1))
        for m in re.finditer(r'CREATE (?:OR REPLACE )?(?:ALGORITHM=\w+ )?VIEW\s+`?(\w+)', sql, re.I):
            view.add(m.group(1))
    return bang, len(trigger), len(view)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    b, t, v = doc_csdl()
    print('bảng', len(b), '| trigger', t, '| view', v)
    for ten, x in b.items():
        print(ten, '|', ', '.join(c + ('*' if p else '') for c, _, p in x['cot']), '| FK', x['fk'])
