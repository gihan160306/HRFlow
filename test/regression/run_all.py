"""Chạy toàn bộ bộ kiểm thử hồi quy API và in tổng kết.

    HRFLOW_API=http://localhost:8000/api/v1 HRFLOW_WEB=http://localhost:3000 python test/regression/run_all.py

CẢNH BÁO: các kịch bản ghi dữ liệu thật (nhân viên, hợp đồng, đơn nghỉ, OT, kỳ lương thử 07/2026...).
Chỉ chạy trên CSDL thử nghiệm; sao lưu trước và khôi phục sau (xem README, mục sao lưu/khôi phục).
Kịch bản t4, t6, t7 cần quyền chạy psql vào container DB (biến HRFLOW_PSQL).
Các nhóm dùng chung dữ liệu nên nên chạy trên CSDL sạch: đặt HRFLOW_RESTORE_CMD (lệnh khôi phục bản sao lưu) để chạy trước mỗi nhóm.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITES = ['t1_auth', 't2_hr', 't3_ops', 't4_payroll', 't5_income', 't6_integrity_security', 't7_flows', 't8_email_crypto']
TAGS = {'t1_auth': 'auth', 't2_hr': 'hr', 't3_ops': 'ops', 't4_payroll': 'payroll', 't5_income': 'income', 't6_integrity_security': 'integrity', 't7_flows': 'flows', 't8_email_crypto': 'email_crypto'}


def main():
    total = passed = 0
    failures = []
    for suite in sys.argv[1:] or SUITES:
        print(f'\n===== {suite} =====', flush=True)
        r = subprocess.run([sys.executable, os.path.join(HERE, suite + '.py')], cwd=HERE)
        res_file = os.path.join(os.environ.get('HRFLOW_RESULT_DIR', HERE), f'res_{TAGS[suite]}.json')
        if r.returncode != 0 or not os.path.exists(res_file):
            failures.append((suite, 'SCRIPT_ERROR', f'exit={r.returncode}'))
            continue
        for tid, name, ok, info in json.load(open(res_file, encoding='utf-8')):
            total += 1
            passed += ok
            if not ok:
                failures.append((tid, name, info))
    print(f'\n===== TỔNG: {passed}/{total} đạt =====')
    for f in failures:
        print('  ✗', *f)
    sys.exit(0 if not failures else 1)


if __name__ == '__main__':
    main()
