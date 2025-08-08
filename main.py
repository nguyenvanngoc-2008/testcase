

import os
import subprocess
import platform
import sys

THU_MUC_CODE = 'code'
THU_MUC_TEST = 'test'

def duong_dan_thuc_thien(problem_name, thu_muc_co_fd):
    if platform.system() == "Windows":
        return os.path.join(thu_muc_co_fd, f"{problem_name}.exe")
    else:
        return os.path.join(thu_muc_co_fd, problem_name)

def bien_dich_cpp(duong_dan_nguon, duong_dan_dau_ra):
    lenh_bien_dich = ['g++', duong_dan_nguon, '-o', duong_dan_dau_ra, '-std=c++11']
    print(f"Biên dịch: {' '.join(lenh_bien_dich)}")
    try:
        ket_qua = subprocess.run(
            lenh_bien_dich,
            check=True,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        if ket_qua.stderr:
            print(f"  -> Cảnh báo: {ket_qua.stderr.strip()}")
        print("  -> Thành công.")
        return True
    except FileNotFoundError:
        print("  -> LỖI: Không tìm thấy lệnh 'g++'. Vui lòng cài đặt và thêm vào PATH.")
        return False
    except subprocess.CalledProcessError as e:
        print(f"  -> LỖI BIÊN DỊCH: {e.stderr.strip()}")
        return False

def chay_test_case(duong_dan_chay, duong_dan_input, duong_dan_kiem_tra):
    try:
        with open(duong_dan_input, 'r', encoding='utf-8') as f_in:
            input_data = f_in.read()
        with open(duong_dan_kiem_tra, 'r', encoding='utf-8') as f_out:
            expected_output = f_out.read().strip()

        ket_qua_chay = subprocess.run(
            [duong_dan_chay],
            input=input_data,
            capture_output=True,
            text=True,
            check=True,
            encoding='utf-8',
            timeout=1
        )
        
        dung_ke = ket_qua_chay.stdout.strip()
        dung_ke = dung_ke.replace('\r\n', '\n')
        dinh_dang_ke = expected_output.replace('\r\n', '\n')

        if dung_ke == dinh_dang_ke:
            return "DUNG"
        else:
            return "SAI"

    except FileNotFoundError:
        return "LỖI FILE"
    except subprocess.TimeoutExpired:
        return "QUÁ GIỜ"
    except subprocess.CalledProcessError:
        return "LỖI CHẠY"
    except Exception:
        return "LỖI KHÁC"

def chinh_duong_dan_chinh():
    sys.stdout.reconfigure(encoding='utf-8')

    if not os.path.isdir(THU_MUC_CODE) or not os.path.isdir(THU_MUC_TEST):
        print(f"Lỗi: Không tìm thấy thư mục '{THU_MUC_CODE}' hoặc '{THU_MUC_TEST}'.")
        return

    try:
        tep_tin = [f for f in os.listdir(THU_MUC_CODE) if f.endswith('.cpp')]
    except FileNotFoundError:
        print(f"Lỗi: Không thể truy cập thư mục '{THU_MUC_CODE}'.")
        return

    if not tep_tin:
        print(f"Không tìm thấy file .cpp nào trong thư mục '{THU_MUC_CODE}'.")
        return

    tat_ca_dap_an = []
    tong_ket_qua = []

    for ten_nguon in sorted(tep_tin):
        ten_bai_toan = os.path.splitext(ten_nguon)[0]
        print(f"\n--- Đang xử lý bài toán: {ten_bai_toan} ---")

        duong_dan_nguon = os.path.join(THU_MUC_CODE, ten_nguon)
        duong_dan_da_tao = duong_dan_thuc_thien(ten_bai_toan, THU_MUC_CODE)
        tat_ca_dap_an.append(duong_dan_da_tao)

        thu_muc_bai_test = os.path.join(THU_MUC_TEST, ten_bai_toan)

        # 1. Biên dịch
        if not bien_dich_cpp(duong_dan_nguon, duong_dan_da_tao):
            tong_ket_qua.append((ten_nguon, "LỖI BIÊN DỊCH", 0, 0))
            continue

        if not os.path.isdir(thu_muc_bai_test):
            print(f"  -> Không tìm thấy thư mục test: {thu_muc_bai_test}")
            tong_ket_qua.append((ten_nguon, "KHÔNG CÓ TEST", 0, 0))
            continue
        try:
            thu_muc_tien_trinh = [d for d in os.listdir(thu_muc_bai_test)
                                  if os.path.isdir(os.path.join(thu_muc_bai_test, d))]
        except FileNotFoundError:
            print(f"  -> Lỗi: Không thể truy cập thư mục test '{thu_muc_bai_test}'.")
            continue

        if not thu_muc_tien_trinh:
            print("  -> Không tìm thấy test case nào.")
            tong_ket_qua.append((ten_nguon, "KHÔNG CÓ TEST", 0, 0))
            continue

        so_dung = 0
        tong_so = len(thu_muc_tien_trinh)

        for ten_test in sorted(thu_muc_tien_trinh):
            duong_dan_tien_trinh = os.path.join(thu_muc_bai_test, ten_test)
            tep_input = os.path.join(duong_dan_tien_trinh, f'{ten_bai_toan}.inp')
            tep_output = os.path.join(duong_dan_tien_trinh, f'{ten_bai_toan}.out')

            print(f"  - Chạy test '{ten_test}'... ", end="")

            if not os.path.exists(tep_input) or not os.path.exists(tep_output):
                status = "LỖI FILE .inp/.out"
            else:
                status = chay_test_case(duong_dan_da_tao, tep_input, tep_output)

            print(status)

            if status == "DUNG":
                so_dung += 1

        tong_ket_qua.append((ten_nguon, f"{so_dung}/{tong_so}", so_dung, tong_so))

    print("\n--- Đang dọn dẹp file tạm ---")
    for tep in tat_ca_dap_an:
        if os.path.exists(tep):
            try:
                os.remove(tep)
                print(f"  - Đã xóa: {tep}")
            except OSError as e:
                print(f"  - Lỗi khi xóa file {tep}: {e}")

    print("\n===============================================")
    print("|                BẢNG TỔNG KẾT                |")
    print("===============================================")
    if tong_ket_qua:
        do_dai_ten = max(len(r[0]) for r in tong_ket_qua)
        for name, kq, _, _ in tong_ket_qua:
            print(f"| - {name.ljust(do_dai_ten)} : {kq.rjust(18)} |")
    else:
        print("| Không có bài nào được xử lý.               |")
    print("===============================================")

if __name__ == "__main__":
    chinh_duong_dan_chinh()
